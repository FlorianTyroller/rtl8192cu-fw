#!/usr/bin/env python3
"""splitblock.py - split a capture file at the stick's first firmware download (the first vendor
control-out of 64 bytes or more after a given point), so that the time before and after a driver
reload can be analysed separately.

Usage: python3 -I splitblock.py FILE OUT_BEFORE OUT_AFTER [--nth N]
OUT_BEFORE gets every line up to (not including) that transfer, OUT_AFTER the rest. With --nth N
the N-th block transfer is the cut (default 1). gz input is read, plain output is written.
"""
import gzip
import re
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import usbstats as U    # noqa: E402'

PAT = re.compile(r'^\S+ \d+ S Co:\S+ s 40 05 [0-9a-f]{4} [0-9a-f]{4} [0-9a-f]{4} (\d+) ')


def main():
    args = sys.argv[1:]
    nth = 1
    if '--nth' in args:
        k = args.index('--nth')
        nth = int(args[k + 1])
        del args[k:k + 2]
    fn, before, after = args
    n = hit = 0
    with U.open_any(fn) as f, open(before, 'w') as fb, open(after, 'w') as fa:
        for line in f:
            if hit < nth:
                m = PAT.match(line)
                if m and int(m.group(1)) >= 64:
                    hit += 1
                    print('block transfer %d at line %d: %s' % (hit, n + 1, line.strip()[:90]))
                    if hit == nth:
                        fa.write(line)
                        n += 1
                        break
                fb.write(line)
            n += 1
        for line in f:
            fa.write(line)
            n += 1
    print('lines: %d before the cut, %d after (total %d)' % (n - sum(1 for _ in open(after)) if False else 0, sum(1 for _ in open(after)), n))


if __name__ == '__main__':
    main()
