#!/usr/bin/env python3
"""healthstats.py - beacon-rate statistics from wifi-calmond health logs.

Parses health.log files (one sample per 30 s, see tools/wifi-calmond.py),
buckets them by local hour and reports how often an hour that is entirely
associated to the main AP has a low median beacon rate. Used to test whether
a falling beacon rate before a wedge onset is a precursor or common.

Usage: python3 -I healthstats.py LOG [LOG ...] [--onset "YYYY-MM-DD HH:MM:SS"] ... [--low 7.5] [--within 2]
"""
import statistics as st
import sys
import time


class Row(object):
    __slots__ = ('t', 'bssid', 'beacon', 'rxpkt', 'bloss', 'sig', 'rxdrop', 'txfail', 'da6', 'da8', 'hb')

    def __init__(self, line):
        p = line.split()
        self.t = int(p[0])
        self.bssid = None if p[1] == 'assoc=none' else p[1][6:]
        for name in self.__slots__[2:]:
            setattr(self, name, None)
        for kv in p[2:]:
            k, _, v = kv.partition('=')
            k = KEYMAP.get(k, k)
            if k in self.__slots__:
                try:
                    setattr(self, k, float(v))
                except ValueError:
                    setattr(self, k, v)


KEYMAP = dict([('beacon/s', 'beacon'), ('rxpkt/s', 'rxpkt'), ('0DA6', 'da6'), ('0DA8', 'da8')])


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load(files):
    rows = []
    for fn in files:
        for line in open(fn):
            if line[:1].isdigit():
                rows.append(Row(line))
    rows.sort(key=lambda r: r.t)
    return rows


def hms(t):
    return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t))


def main():
    args, onsets, low, within = [], [], 7.5, 2
    it = iter(sys.argv[1:])
    for a in it:
        if a == '--onset':
            onsets.append(time.mktime(time.strptime(next(it), '%Y-%m-%d %H:%M:%S')))
        elif a == '--low':
            low = float(next(it))
        elif a == '--within':
            within = float(next(it))
        else:
            args.append(a)
    rows = load(args)
    if not rows:
        sys.exit('no samples')
    # the main AP = the BSSID with the most associated samples
    cnt = dict()
    for r in rows:
        if r.bssid:
            cnt[r.bssid] = cnt.get(r.bssid, 0) + 1
    ap = max(cnt, key=cnt.get)
    print('samples %d  %s .. %s  (%.1f h)  main AP (AP-P) share of associated samples %.1f%%  BSSIDs seen %d' % (
        len(rows), hms(rows[0].t), hms(rows[-1].t), (rows[-1].t - rows[0].t) / 3600.0,
        100.0 * cnt[ap] / sum(cnt.values()), len(cnt)))

    # per local hour (CET hours align with epoch hours)
    hours = dict()
    for r in rows:
        h = r.t - r.t % 3600
        hours.setdefault(h, []).append(r)
    res = []
    for h in sorted(hours):
        w = hours[h]
        b = [f(r.beacon) for r in w if r.bssid == ap]
        b = [x for x in b if x is not None]
        complete = bool(w) and all(r.bssid == ap and f(r.beacon) is not None for r in w) and len(w) >= 100
        if b:
            b.sort()
            res.append(dict(h=h, n=len(w), complete=complete, med=st.median(b), p10=b[len(b) // 10],
                            mn=b[0], mx=b[-1], na=sum(1 for r in w if r.bssid != ap),
                            sig=st.median([f(r.sig) for r in w if r.bssid == ap and f(r.sig) is not None] or [0])))
    comp = [x for x in res if x['complete']]
    byhour = dict((x['h'], x) for x in res)
    meds = sorted(x['med'] for x in comp)
    print('hours with samples %d, hours entirely associated to AP-P %d' % (len(res), len(comp)))
    print('median beacon/s over complete hours: percentiles' + '  '.join(
        'p%d=%.1f' % (q, meds[min(len(meds) - 1, q * len(meds) // 100)]) for q in (1, 5, 10, 25, 50, 75, 90, 99)))
    print('lowest and highest hourly median: %.1f and %.1f/s' % (meds[0], meds[-1]))
    print('complete hours with median below 8.6/s (the 1st percentile): %d of %d' % (sum(1 for m in meds if m < 8.6), len(comp)))
    lowh = [x for x in comp if x['med'] < low]
    print('complete hours with median below %.1f/s: %d of %d (%.1f%%)' % (low, len(lowh), len(comp), 100.0 * len(lowh) / len(comp)))

    # precursor test: is a low hour followed by an onset more often than any hour?
    def followed(h):
        return any(h + 3600 < o <= h + 3600 + within * 3600 for o in onsets)
    fl = sum(1 for x in lowh if followed(x['h']))
    fa = sum(1 for x in comp if followed(x['h']))
    print('onsets given: %d; complete hours followed by an onset within %.0f h: %d of %d; of the low hours: %d of %d' % (
        len(onsets), within, fa, len(comp), fl, len(lowh)))

    print('\ncomplete hours with median below %.1f/s (hour start, n, median, p10, min, max, sig):' % low)
    for x in lowh:
        print('  %s  n=%3d med=%.1f p10=%.1f min=%.1f max=%.1f sig=%.0f%s' % (
            hms(x['h'])[:16], x['n'], x['med'], x['p10'], x['mn'], x['mx'], x['sig'], '   <- onset within %.0f h' % within if followed(x['h']) else ''))

    print('five complete hours with the lowest tenth percentile of the 30-s beacon rate: ' + '  '.join(
        '%s p10=%.1f' % (hms(x['h'])[:16], x['p10']) for x in sorted(comp, key=lambda x: x['p10'])[:5]))
    for o in onsets:

        print('\n4 h before onset %s (hour start, complete = all samples associated to AP-P, n, median, p10, min):' % hms(o))
        ho = o - o % 3600                  # hour buckets are aligned hours
        for k in range(1, 5):
            x = byhour.get(ho - k * 3600)
            if x is None:
                print('  %s  no samples' % hms(ho - k * 3600)[:16])
            else:
                print('  %s  %s n=%3d med=%.1f p10=%.1f min=%.1f' % (
                    hms(x['h'])[:16], 'complete' if x['complete'] else 'partial ', x['n'], x['med'], x['p10'], x['mn']))


if __name__ == '__main__':
    main()
