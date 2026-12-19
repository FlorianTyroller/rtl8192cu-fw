#!/usr/bin/env python3
"""Offline tests for the write refusal and the scan guard in rfread.py (no root, no USB).
Run: python3 -I tools/test_rfread.py"""
import contextlib
import errno
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                      # noqa: E402
import rfread                       # noqa: E402


class Refusal(unittest.TestCase):

    def test_efuse_and_eeprom_registers_are_refused(self):
        for addr in list(range(0x30, 0x38)) + [0xcf, 0x2e, 0xcc]:
            with self.assertRaises(PermissionError, msg='0x%02x' % addr):
                rfread.write32(0, addr, 0)

    def test_refusal_happens_before_any_transfer(self):
        with mock.patch('fcntl.ioctl') as io:
            with self.assertRaises(PermissionError):
                rfread.write32(0, 0x34, 0x69)
        io.assert_not_called()

    def test_hssi_parm2_is_written_as_before(self):
        seen = []

        def ioctl_ok(fd, req, ct):
            seen.append((req, ct.bRequestType, ct.bRequest, ct.wValue, ct.wLength))
            return 4
        regread.REQ = None
        with mock.patch('fcntl.ioctl', ioctl_ok):
            rfread.write32(0, rfread.HSSI_PARM2, 0x04003900)
        self.assertEqual(seen, [(regread.REQ_NEW, 0x40, 0x05, 0x0824, 4)])

    def test_the_tool_only_ever_writes_hssi_parm2(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rfread.py')).read()
        for line in src.splitlines():
            if line.strip().startswith('write32(') and not line.strip().startswith('def '):
                self.assertIn('HSSI_PARM2', line, line)


DEVICE = ('/dev/bus/usb/001/013', 0x7392, 0x7811)
SCANNING, IDLE = 0x7000600E, 0x700060CE      # the two values of REG_RCR in every capture


class ScanGuard(unittest.TestCase):
    """More than one RF register is read only when REG_RCR shows bits 6-7 in two readings a
    second apart (2026-12-19; the slip of the wedge run of Dec 18)."""

    def run_main(self, argv, rcr_values):
        """rfread.main() with a fake device; RCR answers from rcr_values in order, every other
        register 0x80390004. Returns what was asked, written, slept and printed."""
        asked, written, slept = [], [], []
        left = list(rcr_values)

        def read32(fd, reg):
            asked.append(reg)
            if reg == rfread.REG_RCR:
                return left.pop(0)
            return 0x80390004

        def write32(fd, reg, val):
            written.append((reg, val))

        out = io.StringIO()
        with mock.patch('sys.argv', ['rfread.py'] + argv), \
                mock.patch('regread.find_device', return_value=DEVICE), \
                mock.patch('os.open', return_value=5), mock.patch('os.close'), \
                mock.patch('rfread.read32', read32), mock.patch('rfread.write32', write32), \
                mock.patch('rfread.rf_read', return_value=(0x00401, True)) as rf, \
                mock.patch('rfread.time.sleep', side_effect=slept.append), \
                contextlib.redirect_stdout(out):
            try:
                rfread.main()
                exit_code = None
            except SystemExit as e:
                exit_code = e.code
        return exit_code, asked, written, slept, rf.call_count, out.getvalue()

    def refused(self, argv, rcr_values):
        exit_code, asked, written, slept, calls, out = self.run_main(argv, rcr_values)
        self.assertTrue(isinstance(exit_code, str) and exit_code.startswith('refused:'), exit_code)
        self.assertEqual(written, [])
        self.assertEqual(calls, 0)
        return exit_code, asked, slept

    def test_whole_range_is_refused_while_the_filter_bits_are_clear(self):
        code, asked, slept = self.refused(['--passes', '1'], [SCANNING])
        self.assertIn('may be scanning', code)
        self.assertEqual(asked, [rfread.REG_RCR])
        self.assertEqual(slept, [])

    def test_second_reading_without_the_bits_refuses_too(self):
        code, asked, slept = self.refused(['--passes', '1'], [IDLE, SCANNING])
        self.assertEqual(asked, [rfread.REG_RCR] * 2)
        self.assertEqual(slept, [1.0])

    def test_whole_range_is_read_when_both_readings_show_the_filter(self):
        exit_code, asked, written, slept, calls, out = self.run_main(
            ['--passes', '1', '--regs', '18:1A'], [IDLE, IDLE])
        self.assertIsNone(exit_code, out)
        self.assertEqual(calls, 2)
        self.assertEqual(asked[:3], [rfread.REG_RCR, rfread.REG_RCR, rfread.HSSI_PARM2])
        self.assertEqual(slept, [1.0])
        self.assertTrue(all(reg == rfread.HSSI_PARM2 for reg, _ in written))

    def test_one_register_is_read_without_the_check(self):
        exit_code, asked, written, slept, calls, out = self.run_main(
            ['--passes', '1', '--regs', '18:19'], [SCANNING])
        self.assertIsNone(exit_code, out)
        self.assertEqual(calls, 1)
        self.assertNotIn(rfread.REG_RCR, asked)
        self.assertEqual(slept, [])

    def test_the_check_as_specified(self):
        self.assertEqual((rfread.IDLE_READS, rfread.IDLE_GAP), (2, 1.0))
        self.assertEqual(rfread.RCR_BSSID_FILTER, 0xC0)
        self.assertEqual(rfread.REG_RCR, 0x0608)


if __name__ == '__main__':
    unittest.main()
