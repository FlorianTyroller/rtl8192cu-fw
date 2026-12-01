#!/usr/bin/env python3
"""probetiming.py FILE [FILE ...] [--last S] [--bin S] - timing of the probe's pairs in the capture.

The probe submits a 1-byte read of 0x01CC and then a 4-byte read of 0x0884 (the driver's work item
reads 0x01CC too, but then writes a mailbox register). For every read of 0x01CC that is followed
within 20 ms by a read of 0x0884 with no other transfer in between: the gap from its callback to
the victim's submit, and the victim's value. --last S: only the last S seconds; --bin S: a histogram
per time bin."""
import collections
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import readbacks as R    # noqa: E402'

import argparse    # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--last', type=float)
ap.add_argument('--bin', type=float)
ap.add_argument('files', nargs='+')
a = ap.parse_args()
last, bin_s, files = a.last, a.bin, a.files
BUCKETS = (0, 100, 200, 300, 400, 500, 700, 1000, 1500, 2000, 3000, 5000, 10000, 10 ** 9)


def bucket(gap):
    return next(b for b in BUCKETS if gap < b)


rows = []
for fn in files:
    addr = R.stick_address(fn)
    p = R.Parser(addr)
    prev = None
    for ln in R.open_any(fn):
        t = p.feed(ln)
        if t is None or t['status'] != 0:
            continue
        if prev is not None and prev['kind'] == 'r' and prev['reg'] == 0x01CC and t['kind'] == 'r' and t['reg'] == 0x0884 \
                and t['t_sub'] - prev['t_cb'] <= 20000:
            rows.append((t['t_cb'], t['t_sub'] - prev['t_cb'], t['value']))
        prev = t
if last is not None and rows:
    end = rows[-1][0]
    rows = [r for r in rows if r[0] > end - last * 1e6]


def show(label, rs):
    hist = collections.Counter(bucket(r[1]) for r in rs)
    vals = collections.Counter(r[2] for r in rs)
    print('%s: %d pairs; victim values %s' % (label, len(rs), ', '.join('0x%08X x%d' % kv for kv in vals.most_common(6))))
    print('   gap from the predecessor\'s callback to the victim\'s submit (µs): '
          + '  '.join('%s%d' % ('<' + ('%.0f' % b) if b < 10 ** 9 else '>=10000', hist[b]) for b in BUCKETS if hist[b]))


if bin_s and rows:
    t0 = rows[0][0]
    start = t0
    group = []
    for r in rows:
        if r[0] - start > bin_s * 1e6:
            show('%.0f s after the first pair' % ((start - t0) / 1e6), group)
            group, start = [], r[0]
        group.append(r)
    if group:
        show('%.0f s after the first pair' % ((start - t0) / 1e6), group)
show('all', rows)
