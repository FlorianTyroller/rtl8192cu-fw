#!/usr/bin/env python3
"""waitwin.py - every mutex-waiter event of a trace inside a CLOCK_MONOTONIC window (all locks).

Usage: python3 -I waitwin.py TRACEFILE ANCHORSFILE MONO_FROM MONO_TO [MARGIN_SECONDS]
"""
import bisect
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import waitevents as W    # noqa: E402

tr = W.load_trace(sys.argv[1])
an = sorted(tuple(float(x) for x in l.split()[:2]) for l in open(sys.argv[2]) if l.strip() and not l.startswith('#'))
ax = [x for x, _ in an]
t0, t1 = float(sys.argv[3]) * 1e6, float(sys.argv[4]) * 1e6
m = float(sys.argv[5]) * 1e6 if len(sys.argv) > 5 else 0.0


def off(mono):
    if mono <= ax[0]:
        (x0, y0), (x1, y1) = an[0], an[1]
    elif mono >= ax[-1]:
        (x0, y0), (x1, y1) = an[-2], an[-1]
    else:
        i = bisect.bisect_right(ax, mono) - 1
        (x0, y0), (x1, y1) = an[i], an[i + 1]
    return y0 + (y1 - y0) * (mono - x0) / (x1 - x0)


rows = []
for t, lock, task, waiter in tr:
    mono = t - off(t)          # the offset belongs to CLOCK_MONOTONIC time, not to the trace time
    mono = (t - off(mono)) * 1e6
    if t0 - m <= mono <= t1 + m:
        rows.append((mono, lock, task, waiter))
for mono, lock, task, waiter in rows:
    print('%s  %+8.0f µs from the start of the window  lock %#11x  %-18s waiter %#x' % (
        '%.6f' % (mono / 1e6), mono - t0, lock, task, waiter))
print('%d waiter events in [%.6f .. %.6f] +- %.3f s' % (len(rows), t0 / 1e6, t1 / 1e6, m / 1e6))
