#!/usr/bin/env python3
"""alignscan.py - is the trace-to-capture alignment right where the clock anchors are far away?

A thread can only queue on the register mutex while another thread holds it: from its mutex_lock
(before the submit line of its transfer) to its mutex_unlock (after the callback line). So with the
right offset every waiter event lies just inside a transfer's [submit - 60 µs, callback + 10 µs].
This shifts the model's offset by -800 .. +800 µs and counts, per period, how many waiter events
on the given lock fall into such windows; the true offset is where the count peaks.

Usage: python3 -I alignscan.py --trace FILE --anchors FILE --lock 0x... --traced MONO_FROM:MONO_TO
                       [--gap S:E] PERIOD_MONO_FROM:MONO_TO ... -- FILE:MONO_OF_DAY [FILE:MONO_OF_DAY ...]
"""
import bisect
import collections
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import waitevents as W    # noqa: E402

args = sys.argv[1:]
tr = W.load_trace(args[args.index('--trace') + 1])
an = sorted(tuple(float(x) for x in l.split()[:2]) for l in open(args[args.index('--anchors') + 1]) if l.strip() and not l.startswith('#'))
ax = [x for x, _ in an]
L = int(args[args.index('--lock') + 1], 16)
t0, t1 = (float(x) * 1e6 for x in args[args.index('--traced') + 1].split(':'))
gaps = [tuple(float(x) * 1e6 for x in args[args.index('--gap') + 1].split(':'))] if '--gap' in args else []
i = args.index('--')
period_args, skip = [], False        # before '--': every argument that is not an option's value
for a in args[0:i]:
    if skip:
        skip = False
    elif a.startswith('--'):
        skip = True
    else:
        period_args.append(a)
periods = [tuple(float(x) * 1e6 for x in p.split(':')) for p in period_args]
files = args[i + 1:]


def off(mono):
    if mono <= ax[0]:
        (x0, y0), (x1, y1) = an[0], an[1]
    elif mono >= ax[-1]:
        (x0, y0), (x1, y1) = an[-2], an[-1]
    else:
        i = bisect.bisect_right(ax, mono) - 1
        (x0, y0), (x1, y1) = an[i], an[i + 1]
    return y0 + (y1 - y0) * (mono - x0) / (x1 - x0)


waits = []
for t, lock, task, waiter in tr:
    if lock == L:
        m = t - off(t)
        m = t - off(m)
        waits.append(m * 1e6)
waits.sort()
wins = []
for spec in files:
    fn, m = spec.rsplit(':', 1)
    txs = W.load(fn)
    if not txs:
        continue
    u0 = txs[0].t_sub
    hint = float(m) * 1e6
    k = (hint - u0) // W.WRAP
    while u0 + k * W.WRAP < hint:
        k += 1
    abs0 = u0 + k * W.WRAP
    for t in txs:
        if t.reg in W.CFG or t.reg in ('0884', '0e08', '01cc'):
            sub, cb = t.t_sub - u0 + abs0, t.t_cb - u0 + abs0
            if t0 <= sub and cb <= t1 and not any(sub < g[1] and cb > g[0] for g in gaps):
                wins.append((sub - 60, cb + 10))
wins.sort()
starts = [w[0] for w in wins]
print('%d transfer windows (submit - 60 us .. callback + 10 us) in the traced time; %d waiter events on lock %#x' % (len(wins), len(waits), L))
for p0, p1 in periods:
    ws = [w for w in waits if p0 <= w <= p1]
    res = []
    for d in range(-800, 801, 20):
        n = 0
        for w in ws:
            x = w + d
            j = bisect.bisect_right(starts, x) - 1
            if j >= 0 and x <= wins[j][1]:
                n += 1
        res.append((n, d))
    best = max(res)
    at0 = [n for n, d in res if d == 0][0]
    print('period CLOCK_MONOTONIC %.0f .. %.0f (%d waiter events): inside a window at shift 0: %d; best: %d at shift %+d µs; curve: %s' % (
        p0 / 1e6, p1 / 1e6, len(ws), at0, best[0], best[1], ' '.join('%+d:%d' % (d, n) for n, d in res[::4])))
