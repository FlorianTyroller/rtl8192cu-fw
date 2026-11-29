#!/usr/bin/env python3
"""Offline tests for the write refusal in rfread.py (no root, no USB). Run: python3 -I tools/test_rfread.py"""
import errno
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


if __name__ == '__main__':
    unittest.main()
