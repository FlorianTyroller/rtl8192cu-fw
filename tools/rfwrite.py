#!/usr/bin/env python3
"""rfwrite.py - write one RF register (path A) of an RTL8188CU-family stick over USB.

rfread.py stays the read tool. This one adds the RF write path for planned
experiments on a wedged stick. It mirrors the kernel driver:
rtl8xxxu_write_rfreg() writes (reg << FPGA0_LSSI_PARM_ADDR_SHIFT) | data to
REG_FPGA0_XA_LSSI_PARM (0x0840), rtl8xxxu_core.c; the value is then read back
with the sequence of rtl8xxxu_read_rfreg() (rfread.rf_read).

Limits, enforced in code:
  * only the RF register space is reachable: address 0x00-0x3f, 20 bits of data;
  * the only MAC register written is 0x0840, plus 0x0824 by rfread's read
    sequence: the two registers the driver itself writes at every channel
    change. regwrite.check_writable() is applied to 0x0840 and rfread.write32
    refuses the eFuse/EEPROM registers. The RF has nothing persistent.
  * the write is refused unless two reads taken before it agree with --expect.

Every write is logged, before and after the transfer, to --log (default
/var/log/regwrite.log) and to stdout: time, register, old value, new value,
read-back values (two reads). If the log cannot be opened, nothing is written.
It can race the driver's own RF accesses (a scan changes the channel 13 times
within 5 s); the driver re-writes its view of the register at every channel
change, with the bits it does not own mirrored from what it reads then.

Usage (as root):
  python3 -I rfwrite.py 18 07                      # read only (two passes each)
  python3 -I rfwrite.py --write 18=0740B --expect F440B --log /var/log/wifi-regwrite.log

A spec is REG[=VALUE], hex; REG 0x00-0x3f, VALUE up to 0xFFFFF.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                                   # noqa: E402
import regwrite as R                              # noqa: E402
import rfread                                     # noqa: E402

RF_MAX_REG = 0x3f
RF_DATA_MASK = 0xfffff
LSSI_PARM = 0x0840                                # REG_FPGA0_XA_LSSI_PARM
ADDR_SHIFT = 20                                   # FPGA0_LSSI_PARM_ADDR_SHIFT


class BadSpec(ValueError):
    """Unparseable or impossible RF write request."""


def parse_spec(text):
    """'18', '18=0740B' -> (reg, value or None)."""
    reg_s, eq, val_s = text.strip().partition('=')
    if eq and not val_s:
        raise BadSpec('cannot parse %r (want REG[=VALUE], hex)' % text)
    try:
        reg = int(reg_s, 16)
        value = int(val_s, 16) if val_s else None
    except ValueError:
        raise BadSpec('cannot parse %r (want REG[=VALUE], hex)' % text)
    rf_word(reg, 0)
    if value is not None:
        rf_word(reg, value)
    return reg, value


def rf_word(reg, value):
    """The 32-bit word the driver writes to REG_FPGA0_XA_LSSI_PARM; raises BadSpec out of range."""
    if not 0 <= reg <= RF_MAX_REG:
        raise BadSpec('RF register 0x%x is outside 0x00-0x3f' % reg)
    if not 0 <= value <= RF_DATA_MASK:
        raise BadSpec('0x%x does not fit in 20 bits' % value)
    return (reg << ADDR_SHIFT) | value


def read_twice(dev, reg):
    """Two RF reads; ((first, second), whether they agree)."""
    a, _ = rfread.rf_read(dev.fd, reg)
    b, _ = rfread.rf_read(dev.fd, reg)
    return (a, b), a == b


def write_rf(dev, reg, value, expect, log):
    """The one RF write path. `log(text)` is called for every line.

    Raises BadSpec, R.Refused, R.Unexpected or OSError. In the first three the
    register was not changed by this call. Returns (old value, read-back pair).
    """
    word = rf_word(reg, value)                    # range check before anything else
    R.check_writable(LSSI_PARM, 4)
    (a, b), agree = read_twice(dev, reg)
    if not agree:
        log('%s rf 0x%02x REFUSED: two reads differ (0x%05X, 0x%05X), nothing written' % (R.now(), reg, a, b))
        raise R.Unexpected('RF 0x%02x reads 0x%05X then 0x%05X: nothing written' % (reg, a, b))
    if expect is not None and a != expect:
        log('%s rf 0x%02x REFUSED: reads 0x%05X, --expect 0x%05X, nothing written' % (R.now(), reg, a, expect))
        raise R.Unexpected('RF 0x%02x reads 0x%05X, expected 0x%05X: nothing written' % (reg, a, expect))
    log('%s rf 0x%02x WRITE   old=0x%05X new=0x%05X (LSSI word 0x%08X)' % (R.now(), reg, a, value, word))
    try:
        dev.write(LSSI_PARM, word.to_bytes(4, 'little'))
    except OSError as e:
        log('%s rf 0x%02x FAILED   %s' % (R.now(), reg, e))
        raise
    (c, d), ok = read_twice(dev, reg)
    log('%s rf 0x%02x DONE     readback=0x%05X, 0x%05X%s' % (R.now(), reg, c, d, '' if ok else '  (reads differ)'))
    return a, (c, d)


def main(argv=None, open_device=None, find_device=None, open_log_file=None):
    open_device = open_device or R.UsbDev
    find_device = find_device or regread.find_device
    open_log_file = open_log_file or R.open_log
    ap = argparse.ArgumentParser(description='write one RF register of an RTL8188CU-family stick, path A (see module docstring)')
    ap.add_argument('regs', nargs='*', help='RF register(s) to read, hex (two passes each)')
    ap.add_argument('--write', action='append', default=[], metavar='SPEC', help='REG[=VALUE]; may be repeated')
    ap.add_argument('--expect', action='append', default=[], metavar='OLD',
                    help='refuse unless the register reads OLD (one per --write, same order)')
    ap.add_argument('--log', default='/var/log/regwrite.log', help='append-only write log')
    a = ap.parse_args(argv)
    try:
        writes = [parse_spec(s) for s in a.write]
        if any(v is None for _, v in writes):
            raise BadSpec('--write needs a value (REG=VALUE)')
        expects = [int(x, 16) for x in a.expect]
        if expects and len(expects) != len(writes):
            raise BadSpec('%d --expect for %d --write' % (len(expects), len(writes)))
        reads = [parse_spec(s)[0] for s in a.regs]
    except (BadSpec, ValueError) as e:
        print('error:', e)
        return 2
    path, v, p = find_device(None, None)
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
            log = R.make_logger(f)
            log('%s rfwrite session pid=%d writes=%d' % (R.now(), os.getpid(), len(writes)))
            orig = rfread.read32(dev.fd, rfread.HSSI_PARM2)
            try:
                for reg in reads:
                    (a1, a2), ok = read_twice(dev, reg)
                    print('  RF 0x%02X = 0x%05X 0x%05X%s' % (reg, a1, a2, '' if ok else '  (reads differ)'))
                rc = 0
                for i, (reg, value) in enumerate(writes):
                    try:
                        write_rf(dev, reg, value, expects[i] if expects else None, log)
                    except (R.Refused, R.Unexpected, BadSpec) as e:
                        print(e)
                        rc = 2
                        break
                    except OSError as e:
                        print('error:', e)
                        rc = 2
                        break
                return rc
            finally:
                rfread.write32(dev.fd, rfread.HSSI_PARM2, orig)
    finally:
        dev.close()


if __name__ == '__main__':
    sys.exit(main())
