#!/usr/bin/env python3
"""Offline tests for rfwrite.py: no root, no USB, no files. Run: python3 -I tools/test_rfwrite.py"""
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rfread                       # noqa: E402
import rfwrite as W                 # noqa: E402


class FakeDev:
    """A stick whose RF registers are a dict; every MAC write is recorded."""

    def __init__(self, regs):
        self.fd = 7
        self.rf = dict(regs)
        self.writes = []                 # (address, data bytes)
        self.values = None              # if set: values returned by successive reads
        self.fail = False
        self.closed = False

    def close(self):
        self.closed = True

    def read(self, addr, width):
        return self.rf.get(('mac', addr), 0).to_bytes(width, 'little')

    def write(self, addr, data):
        if self.fail:
            raise OSError('fake transfer failure')
        self.writes.append((addr, bytes(data)))
        w = int.from_bytes(data, 'little')
        if addr == W.LSSI_PARM:         # what the hardware would do with the LSSI word
            self.rf[w >> W.ADDR_SHIFT] = w & W.RF_DATA_MASK


def fake_reads(dev):
    """rf_read reads the fake RF dict, or the scripted values; returns a mock."""
    seq = list(dev.values) if dev.values else None

    def rf_read(fd, reg):
        if seq:
            return seq.pop(0), True
        return dev.rf.get(reg, 0), True
    return mock.patch('rfread.rf_read', rf_read)


class FakeIO:
    def __init__(self):
        self.lines = []

    def __call__(self, text):
        self.lines.append(text)


class Spec(unittest.TestCase):

    def test_reg_and_value(self):
        self.assertEqual(W.parse_spec('18'), (0x18, None))
        self.assertEqual(W.parse_spec('18=0740B'), (0x18, 0x0740B))
        self.assertEqual(W.parse_spec(' 0=fffff '), (0, 0xFFFFF))

    def test_out_of_range_is_refused_before_any_transfer(self):
        for bad in ('40', '18=100000', 'zz', '18=', ''):
            with self.assertRaises(W.BadSpec, msg=bad):
                W.parse_spec(bad)

    def test_lssi_word_is_the_drivers(self):
        self.assertEqual(W.rf_word(0x18, 0x0740B), 0x0180740B)      # (reg << 20) | data
        self.assertEqual(W.rf_word(0x3f, 0xFFFFF), 0x03FFFFFF)


class Write(unittest.TestCase):

    def setUp(self):
        self.log = FakeIO()

    def test_only_lssi_parm_is_written_with_the_driver_word(self):
        dev = FakeDev({0x18: 0xF440B})
        with fake_reads(dev), mock.patch('rfread.read32', return_value=0x04003980), \
                mock.patch('rfread.write32') as w32:
            old, back = W.write_rf(dev, 0x18, 0x0740B, 0xF440B, self.log)
        self.assertEqual((old, back), (0xF440B, (0x0740B, 0x0740B)))
        self.assertEqual(dev.writes, [(W.LSSI_PARM, bytes.fromhex('0b748001'))])
        w32.assert_not_called()                      # this test patched the reads' 0x0824 writes

    def test_expect_mismatch_writes_nothing(self):
        dev = FakeDev({0x18: 0x0740B})
        with fake_reads(dev), mock.patch('rfread.write32'):
            with self.assertRaises(ValueError):
                W.write_rf(dev, 0x18, 0x0740B, 0xF440B, self.log)
        self.assertEqual(dev.writes, [])
        self.assertIn('REFUSED', self.log.lines[-1])

    def test_two_reads_that_differ_write_nothing(self):
        dev = FakeDev({0x18: 0xF440B})
        dev.values = [0xF440B, 0x0740B]
        with fake_reads(dev), mock.patch('rfread.write32'):
            with self.assertRaises(ValueError):
                W.write_rf(dev, 0x18, 0x0740B, 0xF440B, self.log)
        self.assertEqual(dev.writes, [])

    def test_refusal_of_forbidden_mac_registers_is_applied(self):
        dev = FakeDev({0x18: 0xF440B})
        with fake_reads(dev), mock.patch('rfread.write32'), \
                mock.patch('regwrite.check_writable', side_effect=PermissionError('no')) as chk:
            with self.assertRaises(PermissionError):
                W.write_rf(dev, 0x18, 0x0740B, 0xF440B, self.log)
        chk.assert_called_once_with(W.LSSI_PARM, 4)
        self.assertEqual(dev.writes, [])

    def test_efuse_refusal_of_rfread_still_holds(self):
        for addr in list(range(0x30, 0x38)) + [0xcf]:
            with self.assertRaises(PermissionError):
                rfread.write32(0, addr, 0)

    def test_failed_transfer_is_logged_and_raised(self):
        dev = FakeDev({0x18: 0xF440B})
        dev.fail = True
        with fake_reads(dev), mock.patch('rfread.write32'):
            with self.assertRaises(OSError):
                W.write_rf(dev, 0x18, 0x0740B, 0xF440B, self.log)
        self.assertTrue(any('FAILED' in l for l in self.log.lines))
        self.assertFalse(any('DONE' in l for l in self.log.lines))

    def test_log_lines_have_old_new_and_readback(self):
        dev = FakeDev({0x18: 0xF440B})
        with fake_reads(dev), mock.patch('rfread.write32'):
            W.write_rf(dev, 0x18, 0x0740B, 0xF440B, self.log)
        self.assertEqual(len(self.log.lines), 2)
        self.assertIn('old=0xF440B new=0x0740B', self.log.lines[0])
        self.assertIn('readback=0x0740B, 0x0740B', self.log.lines[1])

    def test_the_tool_only_ever_writes_the_lssi_parm_register(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rfwrite.py')).read()
        calls = [l for l in src.splitlines() if '.write(' in l and 'def ' not in l and '#' not in l.split('.write(')[0]]
        self.assertEqual(len(calls), 1, calls)
        self.assertIn('LSSI_PARM', calls[0])


class CommandLine(unittest.TestCase):

    def run_main(self, argv, dev, log_text):
        path = ['/dev/bus/usb/001/013', '7392', '7811']

        class F:
            def __enter__(s):
                return s

            def __exit__(s, *a):
                return False

            def write(s, t):
                log_text.append(t)

            def flush(s):
                pass

            def close(s):
                pass
        out = io.StringIO()
        with mock.patch('sys.stdout', out), fake_reads(dev), \
                mock.patch('rfread.read32', return_value=0x04003980), mock.patch('rfread.write32') as w32:
            rc = W.main(argv, open_device=lambda p: dev, find_device=lambda v, pr: path, open_log_file=lambda p: F())
        return rc, dev, w32, out.getvalue()

    def test_write_through_the_command_line(self):
        dev = FakeDev({0x18: 0xF440B})
        lines = []
        rc, dev, w32, out = self.run_main(['--write', '18=0740B', '--expect', 'F440B', '18'], dev, lines)
        self.assertEqual(rc, 0)
        self.assertEqual(dev.writes, [(W.LSSI_PARM, bytes.fromhex('0b748001'))])
        self.assertEqual(w32.call_count, 1)             # HSSI_PARM2 restored at the end
        self.assertEqual(w32.call_args[0][1], rfread.HSSI_PARM2)
        self.assertTrue(any('DONE' in l for l in lines))

    def test_read_only_writes_nothing(self):
        dev = FakeDev({0x18: 0xF440B, 0x07: 0x4A400})
        lines = []
        rc, dev, w32, out = self.run_main(['18', '07'], dev, lines)
        self.assertEqual(rc, 0)
        self.assertEqual(dev.writes, [])
        self.assertIn('RF 0x18 = 0xF440B 0xF440B', out)
        self.assertIn('RF 0x07 = 0x4A400 0x4A400', out)

    def test_bad_expect_count_or_range_writes_nothing(self):
        for argv in (['--write', '18=0740B', '--expect', 'F440B', '--expect', '0'],
                     ['--write', '40=1'], ['--write', '18=100000'], ['--write', '18'], ['--write', '18=']):
            dev = FakeDev({0x18: 0xF440B})
            rc, dev, w32, out = self.run_main(argv, dev, [])
            self.assertEqual((rc, dev.writes, w32.call_count), (2, [], 0), argv)


if __name__ == '__main__':
    unittest.main()
