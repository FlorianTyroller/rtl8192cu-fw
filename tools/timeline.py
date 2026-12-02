#!/usr/bin/env python3
"""timeline.py - one transfer's neighbourhood on one time axis: every control transfer line usbmon
recorded (submits and callbacks separately) and every mutex-waiter event of the trace, in
CLOCK_MONOTONIC microseconds relative to the transfer's submit.

Usage: python3 -I timeline.py TRACEFILE ANCHORSFILE CAPTUREFILE STAMP MONO_OF_DAY [BEFORE_US] [AFTER_US]
STAMP: the transfer's raw usbmon stamp (as readbacks.py prints it: the callback's stamp).
MONO_OF_DAY: a CLOCK_MONOTONIC second within the hour before the capture file starts (to undo
usbmon's 4096-s wrap), e.g. 1647600 for the file that starts at 16:15 on 2026-12-02.
"""
import bisect
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import waitevents as W    # noqa: E402
import usbstats as U     # noqa: E402

tr = W.load_trace(sys.argv[1])
an = sorted(tuple(float(x) for x in l.split()[:2]) for l in open(sys.argv[2]) if l.strip() and not l.startswith('#'))
ax = [x for x, _ in an]
cap = sys.argv[3]
stamp = int(sys.argv[4])
mono_first = float(sys.argv[5]) * 1e6
before = int(sys.argv[6]) if len(sys.argv) > 6 else 4000
after = int(sys.argv[7]) if len(sys.argv) > 7 else 1500


def off(mono):
    if mono <= ax[0]:
        (x0, y0), (x1, y1) = an[0], an[1]
    elif mono >= ax[-1]:
        (x0, y0), (x1, y1) = an[-2], an[-1]
    else:
        i = bisect.bisect_right(ax, mono) - 1
        (x0, y0), (x1, y1) = an[i], an[i + 1]
    return y0 + (y1 - y0) * (mono - x0) / (x1 - x0)


lo, hi = stamp - before - 60000, stamp + after + 60000
subs = {}                 # (tag, kind) -> submit lines not yet answered
rows = []                 # (unwrapped stamp, tag, S/C, read/write, register, data)
base, prev = 0, None      # usbmon's stamps wrap every 4096 s: undo it line by line
sub_u = None              # unwrapped stamp of the transfer's submit
cb_u = None
with U.open_any(cap) as f:
    for line in f:
        p = line.split(None, 13)
        if len(p) < 4 or p[2] not in 'SC' or p[3][:2] not in ('Ci', 'Co'):
            continue
        s = int(p[1])
        if prev is not None and s < prev - W.HALF:
            base += W.WRAP
        prev = s
        u = base + s
        if lo <= s <= hi or base + lo <= u <= base + hi:
            tag, kind = p[0], p[3][:3]
            if p[2] == 'S':
                # submit line: tag time S type s bmRequestType bRequest wValue wIndex wLength length [<|= data]
                subs.setdefault((tag, kind), []).append((u, p))
                continue
            # callback line: tag time C type status length [= data]
            lst = subs.get((tag, kind))
            if not lst:
                continue
            us, q = lst.pop(0)
            reg, is_in = q[7], kind[1] == 'i'
            data_in = ('= ' + p[7]) if (is_in and len(p) > 7 and p[6] == '=') else ''
            data_out = ('= ' + q[12]) if (not is_in and len(q) > 12 and q[11] == '=') else ''
            what = 'read ' if is_in else 'write'
            rows.append((us, tag, 'S', what, reg, data_out))
            rows.append((u, tag, 'C', what, reg, data_in))
            if s == stamp and cb_u is None:
                sub_u, cb_u = us, u
if sub_u is None:
    raise SystemExit('callback line with stamp %d (and its submit) not found in %s' % (stamp, cap))
# the unwrapped stamps start at 0 for the first line of the file; put the transfer in the right wrap
k = (mono_first - sub_u) // W.WRAP
while sub_u + k * W.WRAP < mono_first:
    k += 1
mono_sub = sub_u + k * W.WRAP
out = []
for u, tag, lab, what, reg, data in rows:
    r = u - sub_u
    if -before <= r <= after:
        out.append((r, '%8d  %s  %s %s %s %s' % (r, tag, lab, what, reg, data)))
for t, lock, task, waiter in tr:
    m = t - off(t)
    m = t - off(m)
    r = m * 1e6 - mono_sub
    if -before <= r <= after:
        out.append((r, '%8d          WAITER  %-18s lock %#x' % (r, task, lock)))
out.sort()
print('%s: the transfer, submit stamp %d, callback stamp %d (flight %d µs), CLOCK_MONOTONIC %.6f' % (
    cap.split('/')[-1], stamp - (cb_u - sub_u), stamp, cb_u - sub_u, mono_sub / 1e6))
for r, text in out:
    print(text + ('   <<< submit' if r == 0 else ''))
print('times in µs relative to the submit; S = usbmon submit line, C = callback line (its data is what the buffer held at giveback)')
