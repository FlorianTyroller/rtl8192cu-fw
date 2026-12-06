#!/usr/bin/env python3
"""rxerrcal.py - calibrate REG_RXERR_RPT (0x0664) of the stick: read each counter type.

Why: the beacon-rate dips of Dec 4-6 (analysis/wedge.md, "Dec 5-6") lose the AP's
beacon in about half of the beacon intervals while frames 3.5 ms later arrive.
The USB capture cannot show whether a lost beacon reached the stick undecoded:
with RCR bit RCR_ACCEPT_CRC32 clear no received frame carried the descriptor's
crc32 bit (0 of 878,756 bulk IN callbacks of Dec 5-6; so none that failed its
CRC was delivered). The MAC counts received frames by outcome, in one register
with a type selector:

  REG_RXERR_RPT 0x0664            (rtl8xxxu_regs.h:818; reg.h:263 - name only there)
    RXERR_COUNTER_MASK 0xFFFFF    (reg.h:1127)   counter, bits 0-19
    RXERR_RPT_RST BIT(27)         (reg.h:1128)   never set by this tool
    _RXERR_RPT_SEL(type) type<<28 (reg.h:1129)   type, bits 28-31
    types (reg.h:1112-1126): 0 OFDM PPDU, 1 OFDM false alarm, 2 OFDM MPDU OK,
    3 OFDM MPDU FAIL, 4 CCK PPDU, 5 CCK false alarm, 6 CCK MPDU OK, 7 CCK MPDU
    FAIL, 8 HT PPDU, 9 HT false alarm, 10 HT MPDU total, 11 HT MPDU OK, 12 HT
    MPDU FAIL, 15 RX full drop

What the types count on this chip is not documented in the sources at hand;
this tool measures it on the stick as it runs. For every type it writes only the
selector bits (bits 28-31; the counter and bit 27 are written as 0, as in every
healthy dump), then reads the register every --step seconds for --seconds, plus
a second read 10 ms after the first one (does a read clear the counter?). At
the end the selector is set back to the value it had at the start.

Observed on this stick on 2026-12-06 (first run, 12:59-13:03; see
~/wedge-captures/20261206-1232-inbox/README.txt): the selector reads back; the
counter is 16 bits wide here, not 20 (RXERR_COUNTER_MASK); a read does not clear
it; types 0, 4 and 6 were seen to count on while another type was selected (not
shown for the other types); RXERR_RPT_RST (bit 27) was never tried. What the
types count (before or after the address filter, what "PPDU" means) is open.
Before any dip is read with these counters, log 24 h of healthy baseline and
measure how much the means move from block to block (review of 2026-12-06).

Writes go through regwrite.write_register: same refusals (eFuse/EEPROM), same
log (--log; default /var/log/wifi-regwrite.log). Nothing persistent is touched.
A read of the register outside the selector write is a plain read.

Usage (as root):
  python3 -I rxerrcal.py                          # types 0-7 and 15, 20 s each
  python3 -I rxerrcal.py --types 4,5,6,7 --seconds 40
  python3 -I rxerrcal.py --types 6 --seconds 10 --no-restore
Output: one line per type on stdout, with first/second/last raw value, counts
and rate; the writes in the log.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regwrite as R                   # noqa: E402

REG_RXERR_RPT = 0x0664
COUNTER_MASK = 0xFFFFF
SEL_SHIFT = 28
NAMES = {
    0: 'OFDM PPDU', 1: 'OFDM false alarm', 2: 'OFDM MPDU OK', 3: 'OFDM MPDU FAIL',
    4: 'CCK PPDU', 5: 'CCK false alarm', 6: 'CCK MPDU OK', 7: 'CCK MPDU FAIL',
    8: 'HT PPDU', 9: 'HT false alarm', 10: 'HT MPDU total', 11: 'HT MPDU OK',
    12: 'HT MPDU FAIL', 15: 'RX full drop',
}


def unwrap(values, start, mask=COUNTER_MASK):
    """Counting differences of a wrapping counter; returns the total counts.

    The header gives a 20-bit counter (reg.h:1127); the healthy dumps of this
    stick show only bits 0-15 moving.  Both widths are handled: a difference
    taken modulo 2^20 that lies in [0xF0000, 0xFFFFF] can only be a wrap of a
    16-bit counter (fewer than 983,040 counts between two reads is assumed).
    """
    total = 0
    prev = start
    for v in values:
        d = (v - prev) & mask
        if d >= 0xF0000:
            d -= 0xF0000
        total += d
        prev = v
    return total


def sample(dev, seconds, step, clock=time.monotonic, sleep=time.sleep, read=None):
    """Read the register at 0 s, 10 ms, then every `step` s until `seconds` have passed.

    Returns [(seconds since the first read, raw word)], in order.
    """
    read = read or dev.read
    out = []
    t0 = clock()
    out.append((0.0, int.from_bytes(read(REG_RXERR_RPT, 4), 'little')))
    sleep(0.01)
    t = clock()
    out.append((t - t0, int.from_bytes(read(REG_RXERR_RPT, 4), 'little')))
    while True:
        sleep(step)
        t = clock()
        out.append((t - t0, int.from_bytes(read(REG_RXERR_RPT, 4), 'little')))
        if t - t0 >= seconds:
            return out


def main(argv=None, open_device=None, find_device=None, open_log_file=None):
    open_device = open_device or R.UsbDev
    find_device = find_device or R.regread.find_device
    open_log_file = open_log_file or R.open_log
    ap = argparse.ArgumentParser(description='calibrate REG_RXERR_RPT (see module docstring)')
    ap.add_argument('--types', default='0,1,2,3,4,5,6,7,15')
    ap.add_argument('--seconds', type=float, default=20.0)
    ap.add_argument('--step', type=float, default=2.0)
    ap.add_argument('--log', default='/var/log/wifi-regwrite.log')
    ap.add_argument('--no-restore', action='store_true', help='leave the last type selected')
    ap.add_argument('--vendor')
    ap.add_argument('--product')
    a = ap.parse_args(argv)
    types = [int(x) for x in a.types.split(',') if x != '']
    for t in types:
        if t not in NAMES:
            print('unknown type %d' % t)
            return 2
    R.check_writable(REG_RXERR_RPT, 4)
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
            log = R.make_logger(f)
            first = int.from_bytes(dev.read(REG_RXERR_RPT, 4), 'little')
            selector0 = (first >> SEL_SHIFT) & 0xF
            log('%s session pid=%d writes=%d (rxerrcal: selector bits 28-31 of 0x%04x only)'
                % (R.now(), os.getpid(), len(types) + (0 if a.no_restore else 1), REG_RXERR_RPT))
            rows = []
            for t in types:
                if ((dev.read(REG_RXERR_RPT, 4)[3] >> 4) & 0xF) != t:
                    R.write_register(dev, REG_RXERR_RPT, 4, t << SEL_SHIFT, None, log)
                out = sample(dev, a.seconds, a.step)
                v0 = out[0][1]
                v1 = out[1][1]
                sel = (v0 >> SEL_SHIFT) & 0xF
                counts = unwrap([x[1] & COUNTER_MASK for x in out], v0 & COUNTER_MASK)
                rows.append('%4d  %-18s 0x%08x 0x%08x 0x%08x  %7d  %7.1f  %6.2f  %3d%s' % (
                    t, NAMES[t], v0, v1, out[-1][1], counts, out[-1][0], counts / out[-1][0] if out[-1][0] else 0,
                    len(out), '' if sel == t else '  (selector reads %d)' % sel))
            if not a.no_restore:
                R.write_register(dev, REG_RXERR_RPT, 4, selector0 << SEL_SHIFT, None, log)
                last = int.from_bytes(dev.read(REG_RXERR_RPT, 4), 'little')
            print('start: 0x%08x (selector %d %s)' % (first, selector0, NAMES.get(selector0, '?')))
            print('type  name               first      +10ms      last       counts  seconds  rate/s  reads')
            for r in rows:
                print(r)
            if not a.no_restore:
                print('restored: selector %d (%s): 0x%08x' % (selector0, NAMES.get(selector0, '?'), last))
            else:
                print('selector left at %d (%s)' % (types[-1], NAMES[types[-1]]))
    finally:
        dev.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
