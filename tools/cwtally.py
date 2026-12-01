#!/usr/bin/env python3
"""cwtally.py - what the driver (or another host tool) wrote to given registers, from a usbmon capture.

Lists every control-out transfer (bmRequestType 0x40, bRequest 0x05, wValue = register)
to the requested registers with its data word, counted, in order of first appearance,
with the time of the first and last write. Times are seconds from the FIRST WRITE TO
THE REQUESTED REGISTERS in the file (+0), not from the file's start (corrected
2026-12-01: the docstring said "first stick event"; a scan's worth of writes lies
between the two). Reads are not listed. Firmware writes go over the chip's own bus and
are not visible here.

Usage: python3 -I cwtally.py FILE.gz|FILE REG[:WIDTH] [REG[:WIDTH] ...] [--all]
       --all   list every write with its time instead of counting
Data words are printed as the register's value (little-endian), hex.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scanstats as S  # noqa: E402
import usbstats as U  # noqa: E402


def writes(fn, regs):
    """Yield (ts, reg, width, value, raw usbmon text)."""
    want = {}
    for r in regs:
        a, _, w = r.partition(':')
        want[int(a, 16)] = int(w) if w else 4
    addr = S.stick_addr(fn)
    co = 'Co:' + (addr or '-') + ':0'
    prev = off = 0
    for line in U.open_any(fn):
        p = line.split()
        if len(p) < 13 or p[2] != 'S' or p[4] != 's' or not p[3].startswith(co) or p[11] != '=':
            continue
        if p[5] != '40':
            continue
        try:
            ts, reg, ln = int(p[1]), int(p[7], 16), int(p[9], 16)
        except ValueError:
            continue
        if prev and ts + (1 << 31) < prev:
            off += U.WRAP_US
        prev = ts
        if reg in want and ln == want[reg]:
            yield ts + off, reg, ln, U.bytes_le(p[12:]), line.rstrip()


def main():
    args = sys.argv[1:]
    every = '--all' in args
    regs = [a for a in args if not a.startswith('--')]
    if not regs:
        sys.exit(__doc__)
    fn = regs.pop(0)
    first = last = None
    tally = collections.OrderedDict()
    n = 0
    for ts, reg, width, val, line in writes(fn, regs):
        n += 1
        if first is None:
            first = ts
        last = ts
        key = (reg, width, val)
        t = tally.setdefault(key, [0, ts, ts])
        t[0] += 1
        t[1], t[2] = min(t[1], ts), max(t[2], ts)
        if every:
            print('+%9.3f  0x%04X:%d = 0x%0*X' % ((ts - first) / 1e6, reg, width, 2 * width, val))
    if first is None:
        print('no write to %s in %s' % (' '.join(regs), os.path.basename(fn)))
        return
    span = (last - first) / 1e6
    print('%s: %d writes to %s, times counted from the first of them (+0) to +%.0f s'
          % (os.path.basename(fn), n, ' '.join(regs), span))
    if every:
        return
    for (reg, width, val), (c, t0, t1) in sorted(tally.items()):
        print('  0x%04X:%d = 0x%0*X   x%-7d first +%8.3f s, last +%8.3f s' % (
            reg, width, 2 * width, val, c, (t0 - first) / 1e6, (t1 - first) / 1e6))


if __name__ == '__main__':
    main()
