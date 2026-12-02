#!/usr/bin/env python3
"""beaconsince.py - beacon rate of the logger's samples between two times (HH:MM:SS, local time).

Usage: python3 -I beaconsince.py FROM [TO] [FILE]   (default FILE: /var/log/wifi-calmond/health.log)
"""
import datetime
import statistics
import sys


def main():
    fmt = '%H:%M:%S'
    now = datetime.datetime.now()
    def at(hms):
        return datetime.datetime.combine(now.date(), datetime.datetime.strptime(hms, fmt).time())
    t_from = at(sys.argv[1])
    t_to = at(sys.argv[2]) if len(sys.argv) > 2 and ':' in sys.argv[2] else now
    fn = next((a for a in sys.argv[2:] if a.endswith('.log')), '/var/log/wifi-calmond/health.log')
    rows = []
    for line in open(fn):
        p = line.split()
        if len(p) < 4 or not p[0].isdigit() or 'beacon/s=' not in line:
            continue
        t = datetime.datetime.fromtimestamp(int(p[0]))
        if t_from <= t <= t_to:
            rows.append((t, p[2] == 'assoc=' + 'x' or p[1].startswith('assoc='), float(p[2].split('=')[1]),
                         int(p[5].split('=')[1]), int(p[6].split('=')[1])))
    if not rows:
        print('no samples in that interval')
        return
    bs = sorted(r[2] for r in rows)
    assoc = sum(1 for r in rows if r[1])
    print('%s .. %s: %d logger samples, associated in %d' % (rows[0][0].strftime(fmt), rows[-1][0].strftime(fmt), len(rows), assoc))
    print('  beacon/s: min %.1f, median %.1f, max %.1f; samples below 8.0/s: %d; blossom %d..%d; signal %d..%d' % (
        bs[0], statistics.median(bs), bs[-1], sum(1 for b in bs if b < 8.0), rows[0][3], rows[-1][3],
        min(r[4] for r in rows), max(r[4] for r in rows)))
    print('  in order: ' + ' '.join('%.1f' % r[2] for r in rows))


if __name__ == '__main__':
    main()
