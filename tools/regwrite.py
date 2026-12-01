#!/usr/bin/env python3
"""regwrite.py - write one MAC register of an RTL8188CU-family stick over USB.

regread.py (unchanged; also imported by wifi-calmond and the healthy controls)
stays the read tool. This one adds the write path for planned experiments on
a wedged stick. It mirrors the kernel driver: rtl8xxxu_write8/16/32() are
vendor control transfers, bmRequestType 0x40, bRequest 0x05, wValue =
register address (REALTEK_USB_CMD_REQ / REALTEK_USB_WRITE, rtl8xxxu_core.c).

Hard limit, enforced in code: every write that touches the eFuse / EEPROM
registers is refused, whatever the caller asks for:
  0x0030-0x0037  REG_EFUSE_CTRL 0x0030, REG_EFUSE_TEST 0x0034
  0x00cf         REG_EFUSE_ACCESS 0x00cf
  0x000a-0x000f  REG_9346CR 0x000a (EEPROM control), REG_EE_VPD 0x000c
  (names from rtl8xxxu_regs.h; 0x0030/0x0034 likewise in rtlwifi reg.h)
Nothing persistent can be written with it. Only 0x0000-0x0fff (the MAC
register space regread.py dumps) is reachable at all.

Every write is logged, before and after the transfer, to --log (default
/var/log/regwrite.log) and to stdout: time, address, width, old value, new
value, read-back value. If the log cannot be opened, nothing is written.
--expect OLD refuses the write unless the register currently reads OLD.

Usage (as root, see agent/BACKLOG.md):
  python3 -I regwrite.py 001D 0608:4                 # read only
  python3 -I regwrite.py --write 001D=31 --expect 21
  python3 -I regwrite.py --write 0608:4=7000600F --expect 700060CE
  python3 -I regwrite.py --write 0608:4=700060CE     # write the old value back

A spec is ADDRESS[=VALUE][:WIDTH], all hex; WIDTH is 1 (default), 2 or 4.
"""
import argparse
import collections
import ctypes
import fcntl
import os
import re
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                                   # noqa: E402

Spec = collections.namedtuple('Spec', 'addr width value')

# (first address, end address, name) of the registers this tool never writes
NEVER_WRITE = (
    (0x000a, 0x0010, 'REG_9346CR 0x000a / REG_EE_VPD 0x000c (EEPROM control)'),
    (0x0030, 0x0038, 'REG_EFUSE_CTRL 0x0030 / REG_EFUSE_TEST 0x0034'),
    (0x00cf, 0x00d0, 'REG_EFUSE_ACCESS 0x00cf'),
)
REG_SPACE = 0x1000                               # 0x0000-0x0fff only
SPEC_RE = re.compile(r'^([0-9a-fA-F]+)(?::([124]))?(?:=([0-9a-fA-F]+))?(?::([124]))?$')


class Refused(PermissionError):
    """A write that would touch a forbidden register."""


class Unexpected(ValueError):
    """The register does not hold the value given with --expect."""


class BadSpec(ValueError):
    """Unparseable or impossible write request."""


def forbidden(addr, width=1):
    """Names of the forbidden register ranges touched by [addr, addr + width)."""
    hit = []
    for lo, hi, name in NEVER_WRITE:
        if addr < hi and lo < addr + width:
            hit.append(name)
    return hit


def check_writable(addr, width=1):
    """Raise Refused if the write touches the eFuse/EEPROM registers."""
    names = forbidden(addr, width)
    if names:
        raise Refused('refused: 0x%04x width %d touches %s - eFuse/EEPROM is never written'
                      % (addr, width, ' ; '.join(names)))


def parse_spec(text):
    """'001D', '0608:4', '001D=31', '0608:4=7000600F', '001D=31:1' -> Spec."""
    m = SPEC_RE.match(text.strip())
    if not m:
        raise BadSpec('cannot parse %r (want ADDRESS[=VALUE][:WIDTH], hex)' % text)
    addr_s, w1, val_s, w2 = m.groups()
    if len(addr_s) > 4 or (val_s is not None and len(val_s) > 8):
        raise BadSpec('%r is too long' % text)
    addr = int(addr_s, 16)
    if w1 and w2 and w1 != w2:
        raise BadSpec('two different widths in %r' % text)
    width = int(w1 or w2 or 1)
    value = int(val_s, 16) if val_s is not None else None
    if addr + width > REG_SPACE:
        raise BadSpec('0x%04x is outside the MAC register space 0x0000-0x0fff' % addr)
    if width > 1 and addr % width:
        raise BadSpec('a %d-byte access needs an aligned address, got 0x%04x' % (width, addr))
    if value is not None and value >= 256 ** width:
        raise BadSpec('0x%x does not fit in %d byte(s)' % (value, width))
    return Spec(addr, width, value)


def ctrl_write(fd, reg, data, timeout_ms=3000):
    """One vendor control OUT (bmRequestType 0x40, bRequest 0x05), both usbfs layouts.

    regread.REQ holds the layout that worked for the reads so far (None: none tried).
    The write uses that layout: on a kernel with the new struct (6.18+) it is the
    ctypes struct with a data pointer, on an older kernel the 12-byte header followed
    by the data. Sending the old buffer with the new request number makes the kernel
    read the data bytes as a pointer (EFAULT) - that was this function's bug until
    2026-12-01, found by the first write on hardware (a read had set REQ_NEW).
    """
    data = bytes(data)
    if not 0 < len(data) <= 4096:
        raise ValueError('a control transfer carries 1 to 4096 bytes')
    if regread.REQ in (None, regread.REQ_NEW):
        buf = ctypes.create_string_buffer(data, len(data))
        ct = regread.CtrlTransfer(0x40, 0x05, reg, 0, len(data), timeout_ms,
                                  ctypes.addressof(buf))
        try:
            fcntl.ioctl(fd, regread.REQ_NEW, ct)
            regread.REQ = regread.REQ_NEW
            return
        except OSError as e:
            # ENOTTY: kernel with the old struct layout; only then fall back.
            # If reads already worked with the new layout, any error is a real failure.
            if e.errno != 25 or regread.REQ == regread.REQ_NEW:
                raise
        regread.REQ = regread.REQ_OLD
    raw = bytearray(struct.pack('<BBHHHI', 0x40, 0x05, reg, 0, len(data), timeout_ms) + data)
    fcntl.ioctl(fd, regread.REQ_OLD, raw, True)


class UsbDev:
    """The stick, opened through usbfs."""

    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR)

    def read(self, addr, width):
        return regread.ctrl_read(self.fd, addr, width)

    def write(self, addr, data):
        ctrl_write(self.fd, addr, data)

    def close(self):
        os.close(self.fd)


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%S%z')


def write_register(dev, addr, width, value, expect, log):
    """The one write path. `log(text)` is called for every line.

    Raises Refused, Unexpected or OSError; in each case the register was not
    changed by this call (a transfer that fails is logged as FAILED).
    Returns (old value, read-back value or None).
    """
    check_writable(addr, width)
    digits = 2 * width
    old = dev.read(addr, width)
    if len(old) != width:
        log('%s 0x%04x w%d REFUSED: the read returned %d of %d bytes, nothing written'
            % (now(), addr, width, len(old), width))
        raise OSError('register 0x%04x could not be read, nothing written' % addr)
    oldv = int.from_bytes(old, 'little')
    if expect is not None and oldv != expect:
        log('%s 0x%04x w%d REFUSED: reads 0x%0*x, --expect 0x%0*x, nothing written'
            % (now(), addr, width, digits, oldv, digits, expect))
        raise Unexpected('register 0x%04x reads 0x%0*x, expected 0x%0*x: nothing written'
                         % (addr, digits, oldv, digits, expect))
    log('%s 0x%04x w%d WRITE   old=0x%0*x new=0x%0*x' % (now(), addr, width, digits, oldv, digits, value))
    try:
        dev.write(addr, value.to_bytes(width, 'little'))
    except OSError as e:
        log('%s 0x%04x w%d FAILED  %s' % (now(), addr, width, e))
        raise
    back = dev.read(addr, width)
    rb = int.from_bytes(back, 'little') if len(back) == width else None
    log('%s 0x%04x w%d DONE    readback=%s' % (now(), addr, width,
                                               'read failed' if rb is None else '0x%0*x' % (digits, rb)))
    return oldv, rb


def open_log(path):
    """Append-only log; raises OSError if the file cannot be opened."""
    return open(path, 'a')


def make_logger(f):
    def log(text):
        f.write(text + '\n')
        f.flush()
        print(text)
    return log


def main(argv=None, open_device=None, find_device=None, open_log_file=None):
    open_device = open_device or UsbDev
    find_device = find_device or regread.find_device
    open_log_file = open_log_file or open_log
    ap = argparse.ArgumentParser(description='write one MAC register of an RTL8188CU-family stick (see module docstring)')
    ap.add_argument('regs', nargs='*', help='register(s) to read, HEX, optional :len (like regread.py)')
    ap.add_argument('--write', action='append', default=[], metavar='SPEC',
                    help='ADDRESS[=VALUE][:WIDTH]; may be repeated')
    ap.add_argument('--expect', action='append', default=[], metavar='OLD',
                    help='refuse unless the register reads OLD (one per --write, same order)')
    ap.add_argument('--log', default='/var/log/regwrite.log', help='append-only write log')
    ap.add_argument('--vendor', help='override idVendor (hex, no 0x)')
    ap.add_argument('--product', help='override idProduct')
    a = ap.parse_args(argv)
    try:
        writes = [parse_spec(s) for s in a.write]
        for w in writes:
            if w.value is None:
                raise BadSpec('--write %s has no value' % (w,))
        expects = [int(x, 16) for x in a.expect]
        if expects and len(expects) != len(writes):
            raise BadSpec('%d --expect for %d --write' % (len(expects), len(writes)))
    except (BadSpec, ValueError) as e:
        print('error:', e)
        return 2
    for w in writes:
        try:
            check_writable(w.addr, w.width)
        except Refused as e:
            print(e)
            return 2
    path, v, p = find_device(a.vendor, a.product)
    if not path:
        print('no Realtek USB wifi device found - the stick is not enumerated at all (USB-level wedge)')
        return 2
    print('device: %s  idVendor:idProduct = %s:%s' % (path, v, p))
    dev = open_device(path)
    try:
        try:
            f = open_log_file(a.log)
        except OSError as e:
            print('error: cannot open the log %s (%s) - nothing is written' % (a.log, e))
            return 2
        with f:
            log = make_logger(f)
            log('%s session pid=%d writes=%d' % (now(), os.getpid(), len(writes)))
            for spec in a.regs:
                reg, _, ln = spec.partition(':')
                width = int(ln) if ln else 1
                r = int(reg, 16)
                try:
                    data = dev.read(r, width)
                    print('  reg 0x%04X = ' % r + ' '.join('%02X' % b for b in data)
                          + ('' if len(data) == width else '  (short: %d/%d)' % (len(data), width)))
                except OSError as e:
                    print('  reg 0x%04X: TRANSFER FAILED: %s' % (r, e))
                    return 2
            rc = 0
            for i, w in enumerate(writes):
                expect = expects[i] if expects else None
                try:
                    write_register(dev, w.addr, w.width, w.value, expect, log)
                except (Refused, Unexpected) as e:
                    print(e)
                    rc = 2
                    break
                except OSError as e:
                    print('error:', e)
                    rc = 2
                    break
            return rc
    finally:
        dev.close()


if __name__ == '__main__':
    sys.exit(main())
