#!/usr/bin/env python3
"""Offline tests for regwrite.py: no root, no USB, no files. Run: python3 -I tools/test_regwrite.py"""
import ctypes
import errno
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                      # noqa: E402
import regwrite as R                # noqa: E402


class FakeDev:
    """A stick as a byte array; every bus write is recorded."""

    def __init__(self, fill=0xff):
        self.mem = bytearray([fill] * 0x1000)
        self.writes = []
        self.fail_write = False
        self.short_read = False

    def read(self, addr, width):
        if self.short_read:
            return bytes(self.mem[addr:addr + 1])
        return bytes(self.mem[addr:addr + width])

    def write(self, addr, data):
        if self.fail_write:
            raise OSError('fake transfer failed')
        self.writes.append((addr, bytes(data)))
        self.mem[addr:addr + len(data)] = data

    def close(self):
        pass


class MemLog:
    def __init__(self):
        self.text = ''

    def write(self, s):
        self.text += s

    def flush(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def run(args, dev, fail_log=False):
    out = []
    log = MemLog()

    def open_log_file(path):
        if fail_log:
            raise OSError(errno.EACCES, 'Permission denied')
        return log
    with mock.patch('sys.stdout') as so:
        so.write = lambda s: out.append(s)
        rc = R.main(args, open_device=lambda path: dev, find_device=lambda v, p: ('fake', '7392', '7811'),
                    open_log_file=open_log_file)
    return rc, ''.join(out), log.text


class Guard(unittest.TestCase):

    def test_every_forbidden_byte_every_width(self):
        for addr in list(range(0x30, 0x38)) + [0xcf] + list(range(0x0a, 0x10)):
            for width in (1, 2, 4):
                with self.assertRaises(R.Refused, msg='0x%02x w%d' % (addr, width)):
                    R.check_writable(addr, width)

    def test_ranges_that_only_overlap(self):
        for addr, width in ((0x2e, 4), (0x2f, 2), (0x33, 2), (0x36, 2),
                            (0xcc, 4), (0xce, 2), (0x08, 4), (0x0d, 2), (0x0e, 2), (0x36, 1), (0x0f, 1)):
            with self.assertRaises(R.Refused, msg='0x%02x w%d' % (addr, width)):
                R.check_writable(addr, width)

    def test_neighbours_are_allowed(self):
        for addr, width in ((0x2c, 4), (0x2c, 2), (0x2e, 2), (0x2f, 1), (0x38, 4), (0x38, 1),
                            (0xce, 1), (0xd0, 1), (0x09, 1), (0x10, 1), (0x00, 4), (0xffc, 4)):
            self.assertEqual(R.forbidden(addr, width), [], '0x%02x w%d' % (addr, width))

    def test_refusal_message_names_the_register(self):
        with self.assertRaises(R.Refused) as cm:
            R.check_writable(0x34, 1)
        self.assertIn('REG_EFUSE_CTRL 0x0030 / REG_EFUSE_TEST 0x0034', str(cm.exception))
        with self.assertRaises(R.Refused) as cm:
            R.check_writable(0xcc, 4)
        self.assertIn('REG_EFUSE_ACCESS 0x00cf', str(cm.exception))
        with self.assertRaises(R.Refused) as cm:
            R.check_writable(0x0a, 1)
        self.assertIn('REG_9346CR 0x000a', str(cm.exception))

    def test_cli_refuses_before_touching_the_device(self):
        dev = FakeDev()
        for spec in ('0030=00', '0030:4=0', '0035=1', '00CF=69', '00CC:4=0', '0034:2=0', '0036:2=0', '000A=30', '0008:4=0',
                     '000C:2=0', '00CE:2=0', '0037=ff'):
            rc, text, logged = run(['--write', spec], dev)
            self.assertEqual(rc, 2, spec)
            self.assertIn('refused', text, spec)
            self.assertEqual(dev.writes, [], spec)
            self.assertEqual(bytes(dev.mem[0x30:0x38]), bytes([0xff] * 8))
            self.assertEqual(bytes(dev.mem[0x0a:0x10]), bytes([0xff] * 6))
            self.assertEqual(logged, '', 'a refused write must not even open the log')

    def test_write_register_itself_refuses(self):
        dev = FakeDev()
        with self.assertRaises(R.Refused):
            R.write_register(dev, 0x00cf, 1, 0x69, None, lambda t: None)
        self.assertEqual(dev.writes, [])


class Spec(unittest.TestCase):

    def test_parse(self):
        self.assertEqual(R.parse_spec('001D'), R.Spec(0x1d, 1, None))
        self.assertEqual(R.parse_spec('0608:4'), R.Spec(0x608, 4, None))
        self.assertEqual(R.parse_spec('001d=31'), R.Spec(0x1d, 1, 0x31))
        self.assertEqual(R.parse_spec('0608:4=7000600F'), R.Spec(0x608, 4, 0x7000600f))
        self.assertEqual(R.parse_spec('001D=31:1'), R.Spec(0x1d, 1, 0x31))
        self.assertEqual(R.parse_spec('0522:2=0'), R.Spec(0x522, 2, 0))
        self.assertEqual(R.parse_spec('0ffc=1'), R.Spec(0xffc, 1, 1))

    def test_bad(self):
        for text in ('', '1G', '1000', '1000:4=0', 'FFFF=0', '0609:2=0', '0606:4=0', '001D=100',
                     '0608:2=10000', '0608:2=1:4', '001D:3=1', '001D=0x31', '0ffd:4=0',
                     '12345', '001D=123456789', '-1'):
            with self.assertRaises(ValueError, msg=text):
                R.parse_spec(text)


class Writes(unittest.TestCase):

    def make(self):
        dev = FakeDev()
        dev.mem[0x1d] = 0x21
        dev.mem[0x70:0x76] = bytes.fromhex('112233445566')
        return dev

    def test_byte_write_old_new_readback_logged(self):
        dev = self.make()
        rc, text, logged = run(['--write', '001D=31', '--expect', '21'], dev)
        self.assertEqual(rc, 0, text)
        self.assertEqual(dev.mem[0x1d], 0x31)
        self.assertEqual(dev.writes, [(0x1d, b'\x31')])
        self.assertIn('0x001d w1 WRITE   old=0x21 new=0x31', logged)
        self.assertIn('0x001d w1 DONE    readback=0x31', logged)
        self.assertLess(logged.index('WRITE'), logged.index('DONE'))
        self.assertIn('session', logged)

    def test_odd_address_is_a_one_byte_transfer_like_the_driver(self):
        dev = self.make()
        rc, text, _ = run(['--write', '0075=aa'], dev)
        self.assertEqual(rc, 0, text)
        self.assertEqual(dev.writes, [(0x75, b'\xaa')])
        self.assertEqual(bytes(dev.mem[0x70:0x76]), bytes.fromhex('1122334455aa'))

    def test_word_and_dword_are_little_endian(self):
        dev = self.make()
        rc, text, _ = run(['--write', '0070:2=beef'], dev)
        self.assertEqual(rc, 0, text)
        self.assertEqual(bytes(dev.mem[0x70:0x72]), bytes.fromhex('efbe'))
        rc, text, logged = run(['--write', '0608:4=7000600f'], dev)
        self.assertEqual(rc, 0, text)
        self.assertEqual(bytes(dev.mem[0x608:0x60c]), bytes.fromhex('0f600070'))
        self.assertIn('0x0608 w4 WRITE   old=0xffffffff new=0x7000600f', logged)
        self.assertIn('readback=0x7000600f', logged)

    def test_expect_mismatch_writes_nothing(self):
        dev = self.make()
        rc, text, logged = run(['--write', '001D=31', '--expect', '41'], dev)
        self.assertEqual(rc, 2)
        self.assertEqual(dev.writes, [])
        self.assertEqual(dev.mem[0x1d], 0x21)
        self.assertIn('REFUSED', logged)
        self.assertIn('nothing written', text)

    def test_writes_after_a_refusal_are_not_done(self):
        dev = self.make()
        rc, text, _ = run(['--write', '001D=31', '--expect', '41', '--write', '0522=ff'], dev)
        self.assertEqual(rc, 2)
        self.assertEqual(dev.writes, [])

    def test_two_writes_in_order(self):
        dev = self.make()
        rc, text, _ = run(['--write', '001D=31', '--write', '0522=ff', '--expect', '21', '--expect', 'ff'], dev)
        self.assertEqual(rc, 0, text)
        self.assertEqual(dev.writes, [(0x1d, b'\x31'), (0x522, b'\xff')])

    def test_expect_count_must_match(self):
        dev = self.make()
        rc, text, _ = run(['--write', '001D=31', '--write', '0522=ff', '--expect', '21'], dev)
        self.assertEqual(rc, 2)
        self.assertEqual(dev.writes, [])

    def test_failed_transfer_is_logged_and_stops(self):
        dev = self.make()
        dev.fail_write = True
        rc, text, logged = run(['--write', '001D=31'], dev)
        self.assertEqual(rc, 2)
        self.assertIn('FAILED', logged)
        self.assertIn('fake transfer failed', text)

    def test_unreadable_register_writes_nothing(self):
        dev = self.make()
        dev.short_read = True
        rc, text, logged = run(['--write', '0070:2=31'], dev)
        self.assertEqual(rc, 2)
        self.assertEqual(dev.writes, [])
        self.assertIn('nothing written', logged)

    def test_no_log_no_write(self):
        dev = self.make()
        rc, text, _ = run(['--write', '001D=31'], dev, fail_log=True)
        self.assertEqual(rc, 2)
        self.assertEqual(dev.writes, [])
        self.assertEqual(dev.mem[0x1d], 0x21)
        self.assertIn('nothing is written', text)

    def test_unaligned_or_oversized_is_refused_before_the_device(self):
        dev = self.make()
        for spec in ('0031:4=0', '0609:2=0', '001D=100', '1000=0'):
            rc, text, logged = run(['--write', spec], dev)
            self.assertEqual(rc, 2, spec)
            self.assertIn('error:', text, spec)
            self.assertEqual(dev.writes, [], spec)
            self.assertEqual(logged, '', spec)

    def test_write_without_value_is_an_error(self):
        dev = self.make()
        rc, text, _ = run(['--write', '001D'], dev)
        self.assertEqual(rc, 2)
        self.assertEqual(dev.writes, [])

    def test_read_only_mode_does_not_write(self):
        dev = self.make()
        rc, text, logged = run(['001D', '0070:6'], dev)
        self.assertEqual(rc, 0, text)
        self.assertEqual(dev.writes, [])
        self.assertIn('reg 0x001D = 21', text)
        self.assertIn('reg 0x0070 = 11 22 33 44 55 66', text)


    def test_log_file_is_opened_for_appending(self):
        with mock.patch('builtins.open', mock.mock_open()) as op:
            R.open_log('/var/log/regwrite.log')
        op.assert_called_once_with('/var/log/regwrite.log', 'a')


class Usb(unittest.TestCase):
    """The usbfs control OUT: fields of the transfer, and the old-kernel fallback."""

    def setUp(self):
        regread.REQ = None

    def test_new_layout_struct(self):
        seen = []

        def ioctl_ok(fd, req, ct):
            seen.append((req, ct.bRequestType, ct.bRequest, ct.wValue, ct.wIndex, ct.wLength, bool(ct.data)))
            return 3
        with mock.patch('fcntl.ioctl', ioctl_ok):
            R.ctrl_write(7, 0x1d, b'\x31\x32\x33')
        self.assertEqual(regread.REQ, regread.REQ_NEW)
        self.assertEqual(seen, [(regread.REQ_NEW, 0x40, 0x05, 0x1d, 0, 3, True)])

    def test_old_layout_on_enotty(self):
        seen = []

        def ioctl_fail_then_ok(fd, req, arg, mutate=False):
            if req == regread.REQ_NEW:
                raise OSError(errno.ENOTTY, 'not a tty')
            seen.append((bytes(arg[:16]), mutate))
            return len(arg) - 12
        with mock.patch('fcntl.ioctl', ioctl_fail_then_ok):
            R.ctrl_write(7, 0x608, bytes.fromhex('0f600070'))
        self.assertEqual(regread.REQ, regread.REQ_OLD)
        self.assertEqual(seen, [(struct.pack('<BBHHHI', 0x40, 0x05, 0x608, 0, 4, 3000)
                                 + bytes.fromhex('0f600070'), True)])

    def test_known_layout_is_reused(self):
        seen = []

        def ioctl_ok(fd, req, arg, mutate=False):
            seen.append(req)
            return 0
        regread.REQ = regread.REQ_OLD
        with mock.patch('fcntl.ioctl', ioctl_ok):
            R.ctrl_write(7, 0x1d, b'\x31')
        self.assertEqual(seen, [regread.REQ_OLD])

    def test_a_read_before_the_write_keeps_the_new_layout(self):
        """2026-12-01: the first write on hardware failed with EFAULT. A read had set
        REQ_NEW, and the write then sent the old-layout buffer with the new request
        number, so the kernel took the data bytes for a pointer."""
        seen = []

        def ioctl_new_kernel(fd, req, arg, mutate=False):
            seen.append((req, hasattr(arg, 'data')))
            if req == regread.REQ_NEW:
                return 4 if arg.bRequestType == 0xC0 else 0
            raise OSError(errno.ENOTTY, 'not a tty')
        with mock.patch('fcntl.ioctl', ioctl_new_kernel):
            regread.ctrl_read(7, 0x0884, 4)            # what every write is preceded by
            self.assertIs(regread.REQ, regread.REQ_NEW)
            R.ctrl_write(7, 0x0884, bytes.fromhex('00040000'))
        self.assertEqual(seen, [(regread.REQ_NEW, True), (regread.REQ_NEW, True)])

    def test_write_register_through_the_real_transfer_on_a_new_kernel(self):
        reg = bytearray.fromhex('00040000')             # 0x00000400, little-endian
        types = []

        def ioctl_new_kernel(fd, req, arg, mutate=False):
            self.assertIs(req, regread.REQ_NEW)
            types.append(arg.bRequestType)
            if arg.bRequestType == 0xC0:               # IN: the register's bytes
                ctypes.memmove(arg.data, bytes(reg), arg.wLength)
                return arg.wLength
            reg[:] = ctypes.string_at(arg.data, arg.wLength)   # OUT: what the tool sends
            return 0

        with mock.patch('os.open', return_value=7), mock.patch('os.close'), \
                mock.patch('fcntl.ioctl', ioctl_new_kernel):
            dev = R.UsbDev('/dev/bus/usb/001/013')
            old, back = R.write_register(dev, 0x0884, 4, 0x4D5, 0x400, lambda t: None)
        self.assertEqual((old, back), (0x400, 0x4D5))
        self.assertEqual(types, [0xC0, 0x40, 0xC0])
        self.assertEqual(reg, bytes.fromhex('d5040000'))

    def test_new_layout_failure_after_reads_does_not_fall_back(self):
        def ioctl(fd, req, arg, mutate=False):
            raise OSError(errno.ENOTTY, 'not a tty')
        regread.REQ = regread.REQ_NEW
        with mock.patch('fcntl.ioctl', ioctl):
            with self.assertRaises(OSError):
                R.ctrl_write(7, 0x1d, b'\x31')
        self.assertIs(regread.REQ, regread.REQ_NEW)

    def test_nothing_or_too_much_to_send_is_refused(self):
        for data in (b'', b'\x00' * 4097):
            with self.assertRaises(ValueError):
                R.ctrl_write(7, 0x1d, data)

    def test_other_errors_propagate(self):
        def ioctl_broken(fd, req, arg, mutate=False):
            raise OSError(errno.EPIPE, 'pipe')
        with mock.patch('fcntl.ioctl', ioctl_broken):
            with self.assertRaises(OSError):
                R.ctrl_write(7, 0x1d, b'\x31')
        self.assertIsNone(regread.REQ)


if __name__ == '__main__':
    unittest.main()
