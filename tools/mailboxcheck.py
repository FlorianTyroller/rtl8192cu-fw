#!/usr/bin/env python3
"""mailboxcheck.py - the mirror image of the waiter test, on the watchdog's own reads.

The watchdog worker's 1-byte read of the mailbox register (0x01CC) takes the same register mutex;
when the scan thread queues on the mutex during that read's flight, the read should come back with
the buffer's previous content (the first byte of the last 4-byte payload). The register holds
 mailbox-busy bits (values 0x00..0x0F), so a returned byte above 0x0F, or a byte equal to the
previous payload's first byte when that byte is not a plausible mailbox value, shows a lost read.
For every mailbox read in the traced window: whether a waiter was queued during its flight, when,
the byte it returned, and the last 4-byte payload before it.

Usage: python3 -I mailboxcheck.py --trace FILE --anchors FILE --lock 0x... --traced MONO_FROM:MONO_TO
                       [--gap S:E] FILE:MONO_OF_DAY [FILE:MONO_OF_DAY ...]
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
gaps = []
if '--gap' in args:
    gaps = [tuple(float(x) * 1e6 for x in args[args.index('--gap') + 1].split(':'))]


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
        waits.append((m * 1e6, task))
waits.sort()
files, skip = [], False            # every argument that is not an option or an option's value
for a in args:
    if skip:
        skip = False
    elif a.startswith('--'):
        skip = True
    else:
        files.append(a)
prev_end = 0
mboxes = []
for spec in files:
    fn, m = spec.rsplit(':', 1)
    txs = W.load(fn)
    if not txs:
        continue
    u0 = txs[0].t_sub
    hint = float(m) * 1e6                # the file starts in [hint, hint + 4096 s)
    k = (hint - u0) // W.WRAP
    while u0 + k * W.WRAP < hint:
        k += 1
    abs0 = u0 + k * W.WRAP
    prev_end = abs0 + txs[-1].t_cb - u0
    last = None                     # last 4-byte transfer before the mailbox read (in submit order)
    bysub = sorted(txs, key=lambda t: t.t_sub)
    for t in bysub:
        if t.data and len(t.data) == 8:
            last = t
        if t.reg == '01cc' and t.kind == 'in' and t.data and len(t.data) == 2:
            sub, cb = t.t_sub - u0 + abs0, t.t_cb - u0 + abs0
            if not (t0 <= sub and cb <= t1) or any(sub < g[1] and cb > g[0] for g in gaps):
                continue
            mboxes.append((sub, cb, int(t.data, 16), last.reg, last.kind, last.data, fn.split('/')[-1], t.raw))
tab = collections.Counter()
hist = collections.defaultdict(collections.Counter)
rows = []
for sub, cb, val, preg, pkind, pdata, fn, raw in mboxes:
    inside = [(w, task) for w, task in waits if sub <= w <= cb]
    early = [(w, task) for w, task in waits if sub - 2000 <= w <= sub]
    prev0 = int(pdata[:2], 16) if pdata else None
    key = 'waiter during flight' if inside else 'no waiter during flight'
    odd = val > 0x0F
    tab[(key, 'byte > 0x0F' if odd else 'byte 0x00..0x0F')] += 1
    hist[key][val] += 1
    if not inside and odd:
        rows.append('NO WAITER, byte above 0x0F: %s raw %d: flight %d µs; returned 0x%02X; previous payload %s %s = %s' % (
            fn, raw, cb - sub, val, 'write' if pkind == 'out' else 'read ', preg, pdata))
    if inside:
        rows.append('%s raw %d: flight %d µs, waiter at %s; returned 0x%02X; previous payload %s %s = %s (byte 0 = %s)%s%s' % (
            fn, raw, cb - sub, ', '.join('%+.0f µs (%s)' % (w - sub, task) for w, task in inside), val,
            'write' if pkind == 'out' else 'read ', preg, pdata, ('0x%02X' % prev0) if prev0 is not None else '-',
            '   <<< ABOVE 0x0F' if odd else '', ('   <<< equals byte 0 of the previous payload' if prev0 == val else '')))
print('mailbox reads in the traced window: %d; waiter events on lock %#x: %d' % (len(mboxes), L, len(waits)))
for k, n in sorted(tab.items()):
    print('   %-24s %-18s %6d' % (k[0], k[1], n))
for key in ('no waiter during flight', 'waiter during flight'):
    print('   returned bytes, %-24s %s' % (key, ', '.join('0x%02X:%d' % kv for kv in sorted(hist[key].items()))))
print('mailbox reads with a waiter queued during the flight:')
for r in rows:
    print('  ' + r)
