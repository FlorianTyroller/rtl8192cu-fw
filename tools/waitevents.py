#!/usr/bin/env python3
"""waitevents.py - was a thread queued on the driver's register mutex while a register read was
in flight? For every register read of the driver in capture files (usbmon) and for every 1-byte
mailbox read, say whether a __mutex_add_waiter call for a given lock address falls between the
read's submit and its callback; and whether readbacks.py counted the read as a wrong one.

The waiter events come from a kprobe trace (scripts/waitertrace.sh). Its clock ("global") is the
kernel's scheduler clock, which runs ahead of CLOCK_MONOTONIC (the clock of usbmon's stamps) by
a slowly drifting offset (measured with scripts/clockmark4.py before and after: --anchors).

Usage: python3 -I waitevents.py --trace FILE --anchors FILE [--lock 0x...] [--gap S:E ...]
                       [--mono-start S --mono-end E] READBACKS_OUTPUT.txt FILE [FILE ...]
--anchors: lines "CLOCK_MONOTONIC_SECONDS OFFSET_SECONDS" (see clockmark4.py output).
--gap:    a CLOCK_MONOTONIC interval in which tracing was off (reads there: "not traced").
--mono-start/--mono-end: CLOCK_MONOTONIC seconds covering the captures (undo the 4096-s wrap).
--lock:   the mutex address to test; without it the address with the most events inside driver
          read flights is taken.
"""
import argparse
import bisect
import collections
import re
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import usbstats as U    # noqa: E402

WRAP, HALF = 4096 * 10**6, 2048 * 10**6
HMBOX = ('01d0', '01d4', '01d8', '01dc')
CFG = {'0e08', '086c', '0838', '0e00', '0830', '0e04', '0834', '0e10', '083c', '0e14', '0848', '0e18', '084c', '0e1c',
       '0c90', '0c91', '0c92', '0868', '0c98', '0c99', '0c9a', '0603', '0440', '0800', '0900', '0884', '0e08', '0824', '0820',
       '08b8', '08a0', '0840', '0515', '0517', '063c', '063e'}


class Tx:
    __slots__ = ('t_sub', 't_cb', 'tag', 'kind', 'reg', 'data', 'raw')

    def __init__(self, t_sub, t_cb, tag, kind, reg, data, raw):
        self.t_sub, self.t_cb, self.tag, self.kind, self.reg, self.data, self.raw = (t_sub, t_cb, tag, kind, reg, data, raw)


def load(fn):
    """Control transfers of the file in callback order; times unwrapped in µs from the first line;
    a write's data is taken from its submit line."""
    txs, pending, base, prev = [], {}, 0, None
    with U.open_any(fn) as f:
        for line in f:
            p = line.split(None, 13)
            if len(p) < 4 or p[2] not in 'SC' or not (p[3].startswith('Ci:') or p[3].startswith('Co:')):
                continue
            s = int(p[1])
            if prev is not None and s < prev - HALF:
                base += WRAP
            prev = s
            if p[2] == 'S':
                if p[4] == 's' and len(p) > 8:
                    pending[p[0]] = (base + s, p[7].lower(), p[3][:2], p[12].lower() if len(p) > 12 and p[11] == '=' else None)
            else:
                q = pending.pop(p[0], None)
                if q is None:
                    continue
                data = p[7].lower() if len(p) > 7 and p[6] == '=' else q[3]
                txs.append(Tx(q[0], base + s, p[0], 'in' if q[2] == 'Ci' else 'out', q[1], data, s))
    txs.sort(key=lambda t: t.t_cb)
    return txs


def parse_events(text):
    """(stamp µs, register, little-endian word as printed) of every EVENT line."""
    out = []
    for line in text.splitlines():
        m = re.match(r'^EVENT\s+([\d.]+) s\s+stamp (\d+)\s+read ([0-9A-Fa-f]{4}) = ([0-9A-Fa-f]+)', line)
        if m:
            out.append((int(m.group(2)), m.group(3).lower(), m.group(4).lower()))
    return out


MAW = re.compile(r'^\s*(\S+)-\d+\s+\[\d+\]\s+\S+\s+(\d+\.\d+): maw: .*lock=0x([0-9a-f]+) waiter=0x([0-9a-f]+)')


def load_trace(fn):
    ev = []
    with open(fn, errors='replace') as f:
        for line in f:
            m = MAW.match(line)
            if m:
                ev.append((float(m.group(2)), int(m.group(3), 16), m.group(1), int(m.group(4), 16)))
    return ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--trace', required=True)
    ap.add_argument('--anchors', required=True)
    ap.add_argument('--gap', action='append', default=[], help='CLOCK_MONOTONIC start:end with tracing off')
    ap.add_argument('--traced', default=None, help='CLOCK_MONOTONIC start:end of the trace (default: first .. last waiter event)')
    ap.add_argument('--mono-start', type=float, required=True)
    ap.add_argument('--mono-end', type=float, required=True)
    ap.add_argument('--lock')
    ap.add_argument('--margin', type=float, default=0.0, help='count a waiter this many µs outside the flight too (sensitivity)')
    ap.add_argument('readbacks')
    ap.add_argument('files', nargs='+')
    a = ap.parse_args()
    # the offset of the trace clock: piecewise linear between the anchors
    an = sorted(tuple(float(x) for x in l.split()[:2]) for l in open(a.anchors) if l.strip() and not l.startswith('#'))
    ax = [x for x, _ in an]

    def off(mono):
        if mono <= ax[0]:
            (x0, y0), (x1, y1) = an[0], an[1]
        elif mono >= ax[-1]:
            (x0, y0), (x1, y1) = an[-2], an[-1]
        else:
            i = bisect.bisect_right(ax, mono) - 1
            (x0, y0), (x1, y1) = an[i], an[i + 1]
        return y0 + (y1 - y0) * (mono - x0) / (x1 - x0)

    tr = load_trace(a.trace)
    waits = []
    for t, lock, task, waiter in tr:
        # the offset is a function of CLOCK_MONOTONIC time; one iteration is enough (it drifts
        # by 33 ppm, so evaluating it at the trace time instead would err by 33 ppm x 54 s = 1.8 ms)
        mono = t - off(t)
        mono = t - off(mono)
        waits.append((mono * 1e6, lock, task, waiter, t))
    waits.sort()
    gaps = [tuple(float(x) * 1e6 for x in g.split(':')) for g in a.gap]
    traced_lo, traced_hi = (waits[0][0], waits[-1][0]) if not a.traced else tuple(float(x) * 1e6 for x in a.traced.split(':'))
    print('anchors (CLOCK_MONOTONIC, offset): %s' % ', '.join('%.3f/%.6f' % x for x in an))
    if len(an) >= 2:
        r = (an[-1][1] - an[0][1]) / (an[-1][0] - an[0][0])
        print('offset drift between first and last anchor: %.2f ppm' % (r * 1e6))
    print('trace: %d waiter events, CLOCK_MONOTONIC %.3f .. %.3f; traced %.3f .. %.3f; tracing off in: %s' % (
        len(waits), waits[0][0] / 1e6, waits[-1][0] / 1e6, traced_lo / 1e6, traced_hi / 1e6,
        ', '.join('%.1f..%.1f' % g for g in gaps) or 'nowhere'))
    wrong = set(parse_events(open(a.readbacks).read()))
    reads, flights = [], []
    prev_start = a.mono_start * 1e6          # the files come in chronological order
    prev_end = a.mono_start * 1e6
    for fn in a.files:
        txs = load(fn)
        if not txs:
            continue
        u0 = txs[0].t_sub
        # undo the 4096-s wrap: the file starts no earlier than where the previous file ended
        # (5 s of overlap allowed) and at most one wrap later than that
        k = (prev_end - 5e6 - u0) // WRAP
        while u0 + k * WRAP < prev_end - 5e6:
            k += 1
        abs0 = u0 + k * WRAP
        if abs0 < prev_start:
            abs0 += WRAP
        prev_start = abs0
        prev_end = max(prev_end, abs0 + txs[-1].t_cb - u0)
        if abs0 > a.mono_end * 1e6:
            print('%s: starts at CLOCK_MONOTONIC %.3f, beyond --mono-end; check the anchors' % (fn.split('/')[-1], abs0 / 1e6))
        print('%s: starts at CLOCK_MONOTONIC %.3f, %.1f s long' % (fn.split('/')[-1], abs0 / 1e6, (txs[-1].t_cb - txs[0].t_sub) / 1e6))
        for i, t in enumerate(txs):
            if t.kind != 'in':
                continue
            is_drv = t.reg in CFG and t.reg not in ('0884', '0e08')
            if t.reg in ('0884', '0e08'):
                for w in txs[i + 1:i + 3]:
                    if w.reg in CFG or w.reg == '01cc' or w.reg in HMBOX or w.reg in ('001d', '06b8', '0522', '0608'):
                        is_drv = (w.kind == 'out' and w.reg == t.reg and w.t_sub - t.t_cb <= 2000)
                        break
            kind = 'mailbox' if (t.reg == '01cc' and t.data and len(t.data) == 2) else ('read' if is_drv else None)
            if kind:
                # usbmon prints the bytes on the wire; readbacks.py prints the little-endian word
                val = ''.join(t.data[i:i + 2] for i in range(len(t.data) - 2, -1, -2)) if t.data else None
                reads.append((t.t_sub - u0 + abs0, t.t_cb - u0 + abs0, kind, t.reg, t.raw, (t.raw, t.reg, val) in wrong, fn.split('/')[-1]))
        for t in txs:
            if t.reg in CFG or t.reg in ('0884', '0e08', '01cc'):
                flights.append((t.t_sub - u0 + abs0, t.t_cb - u0 + abs0, t.kind))
    nr = sum(1 for r in reads if r[2] == 'read')
    nm = sum(1 for r in reads if r[2] == 'mailbox')
    print('reads: %d (%d driver register reads, %d mailbox reads); wrong among them: %d' % (len(reads), nr, nm, sum(1 for r in reads if r[5])))
    # which lock addresses get queued during driver-read flights? (identifies the register mutex)
    by_lock = collections.defaultdict(list)
    for w in waits:
        by_lock[w[1]].append(w)
    score = []
    for lock, ws in by_lock.items():
        nread = sum(1 for r in reads if r[2] == 'read' and any(r[0] <= w[0] <= r[1] for w in ws))
        nall = sum(1 for f in flights if any(f[0] <= w[0] <= f[1] for w in ws))
        score.append((nread, nall, lock, len(ws), collections.Counter(w[2] for w in ws).most_common(3)))
    score.sort(reverse=True)
    print('lock addresses, by waiter events falling inside driver read flights (of %d flights):' % nr)
    for nread, nall, lock, n, tasks in score[:8]:
        print('   %#11x: in %4d read flights, %4d inside any register transfer, %4d events in the trace; tasks %s' % (lock, nread, nall, n, tasks))
    L = int(a.lock, 16) if a.lock else score[0][2]
    ws = by_lock.get(L, [])
    print('testing lock %#x: %d waiter events; tasks %s' % (L, len(ws), collections.Counter(w[2] for w in ws).most_common(6)))
    m = a.margin * 1e6
    for kind in ('read', 'mailbox'):
        tab = collections.Counter()
        rows, durs = [], collections.defaultdict(list)
        for r in reads:
            if r[2] != kind:
                continue
            if r[0] < traced_lo or r[1] > traced_hi or any(r[0] < g[1] and r[1] > g[0] for g in gaps):
                tab['not traced'] += 1
                continue
            inside = [w for w in ws if r[0] - m <= w[0] <= r[1] + m]
            has = any(r[0] <= w[0] <= r[1] for w in ws)
            durs['waiter, WRONG' if (has and r[5]) else 'waiter, ok' if has else 'no waiter, WRONG' if r[5] else 'no waiter, ok'].append(r[1] - r[0])
            tab['waiter %s, %s' % ('IN ' if has else 'out', 'WRONG' if r[5] else 'ok')] += 1
            if inside or r[5]:
                near = [w for w in ws if r[0] - 5000 <= w[0] <= r[1] + 5000]
                rows.append('   %s %s stamp %d, flight %.0f µs (submit %.3f); waiter inside: %s; waiter events within +-5 ms: %s' % (
                    'WRONG' if r[5] else 'ok   ', r[3], r[4], r[1] - r[0], r[0] / 1e6, 'yes' if has else 'NO',
                    ', '.join('%+.0f µs from submit (%+.0f µs before the callback; %s)' % (w[0] - r[0], r[1] - w[0], w[2]) for w in near) or 'none'))
        print('%s flights (2 x 2): %s' % (kind, ', '.join('%s %d' % kv for kv in sorted(tab.items()))))
        for k, v in durs.items():
            v.sort()
            print('   flight length, %s: n=%d, median %.0f µs, min %.0f, max %.0f' % (k, len(v), v[len(v) // 2], v[0], v[-1]))
        if a.margin:
            print('   (margin %.0f µs: waiter counted as inside when within the margin)' % (a.margin * 1e3))
        for row in rows:
            print(row)
        if not a.margin:
            pass
    if ws:
        tot = len(ws)
        infl = sum(1 for w in ws if any(f[0] <= w[0] <= f[1] for f in flights))
        print('of the %d waiter events on lock %#x, %d fall inside a register transfer flight (read or write) of the driver' % (tot, L, infl))


if __name__ == '__main__':
    main()
