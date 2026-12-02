#!/usr/bin/env python3
"""contend.py - every register read inside the driver's channel changes, by its order relative to the
rate-adaptation work item's mailbox code, and which of them were wrong reads.

Mechanism to test (host side): a register read of the driver is lost when a second kernel thread
contends for the driver's register mutex while that read is in flight, because the mutex and the
driver's 4-byte register buffer share one cache line and the waiting thread writes into it (owner
flags, wait list) before the DMA data is made visible (v6_dma_inv_range cleans the line first).
The contending thread in the captures is the rate-adaptation work item, whose H2C code does a
1-byte read of REG_HMTFR (0x01CC) and then writes a HMBOX register (0x01D0-0x01DC).

Classes of a config() read (a control IN whose register is one of rtl8xxxu_config()'s):
  "bracketed": the mailbox read completed within A_US before the read's submit, and the next
               mailbox write was submitted after the read's callback (the work item got the mutex
               between two of the scan thread's transfers, and wants it again during this read);
  "followed":  the next mailbox read was submitted within B_US after the read's callback (the
               work item was waiting for the mutex during this read);
  "alone":     neither.
Wrong reads are taken from the list of known events (raw usbmon stamp of the callback line,
register, data) found by tools/readbacks.py; a wrong read whose stale value happens to equal the
register's value would not be found by it (and would change nothing either).

Usage: python3 -I contend.py --out FILE FILE [FILE ...]
"""
import collections
import statistics
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import usbstats as U    # noqa: E402'

W = '/home/florian/wedge-captures/'
D1 = W + '20261201-0830-daily/'
D2 = W + '20261202-0830-daily/'
WRAP, HALF = 4096 * 10**6, 2048 * 10**6
LIMITS = [(1000, 1000), (1000, 5000)]      # (A_US, B_US) pairs, all evaluated in one run
CUTS = {D1 + 'pi/var/log/usbmon-wifi.log.7.gz': (286401189, '0040bf01')}   # stop reading this file at the wedge's first wrong read
HMBOX = ('01d0', '01d4', '01d8', '01dc')
CFG = {'0e08', '086c', '0838', '0e00', '0830', '0e04', '0834', '0e10', '083c', '0e14', '0848', '0e18', '084c', '0e1c',
       '0c90', '0c91', '0c92', '0868', '0c98', '0c99', '0c9a', '0603', '0440', '0800', '0900', '0884', '0824', '0820',
       '08b8', '08a0', '0840', '0515', '0517', '063c', '063e'}
EVENT_DA, EVENT_DB = [88, 90, 140, 342], [428, 407, 667, 4199]     # events 1,3,4,5 and 2,6,7,8: see the journal
EVENTS = [                  # (label, file, raw stamp of the read's callback, register, data in memory order)
    ('1 Nov 6', W + '20261106-0126-wedge.gz', 1737921808, '0884', '0040bf00'),
    ('2 Nov 29 21:15', W + '20261129-controls/usbmon-healthy/usbmon-wifi.log.1.gz', 1506400561, '0820', '04003980'),
    ('3 Nov 30 23:12', D1 + 'pi/var/log/usbmon-wifi.log.8.gz', 719521021, '0820', '04003980'),
    ('4 Nov 30 23:53', D1 + 'pi/var/log/usbmon-wifi.log.8.gz', 3161442284, '0884', '00000000'),
    ('5 Dec 1 00:13:42', D1 + 'pi/var/log/usbmon-wifi.log.7.gz', 286401189, '08b8', '0040bf01'),
    ('6 Dec 1 08:35', D1 + 'pi/var/log/usbmon/usbmon-wifi.log.live-0848', 1674563917, '0820', '04003980'),
    ('7 Dec 1 19:41', D2 + 'pi/var/log/usbmon-wifi.log.8', 712960622, '0884', '00000000'),
    ('8 Dec 2 01:26', D2 + 'pi/var/log/usbmon-wifi.log.4', 949760528, '0820', '04003980'),
    ('9 Dec 2 11:15', D2 + 'phaseA/spool2/usbmon-wifi.log.20261202-111515.gz', 3506810879, '0820', '0040bf80'),
    ('10 Dec 2 11:20', D2 + 'phaseA/spool3/usbmon-wifi.log.20261202-113016.gz', 3806320623, '0e08', '06048001'),
    ('11 Dec 2 11:28', D2 + 'phaseA/spool3/usbmon-wifi.log.20261202-113016.gz', 176244018, '0820', '04003980'),
    ('12 Dec 2 11:29', D2 + 'phaseA/spool3/usbmon-wifi.log.20261202-113016.gz', 276080609, '0e08', '07048001'),
    ('13 Dec 2 11:31', D2 + 'phaseA/spool3/usbmon-wifi.live-113603', 394641056, '0824', 'd5040000'),
]
# 9-13 fell in the scan-load experiment (stock driver, one scan request every 8 s).


CUT_SEEN = {}


class Tx:
    __slots__ = ('t_sub', 't_cb', 'tag', 'kind', 'reg', 'data', 'raw')

    def __init__(self, t_sub, t_cb, tag, kind, reg, data, raw):
        self.t_sub, self.t_cb, self.tag, self.kind, self.reg, self.data, self.raw = (t_sub, t_cb, tag, kind, reg, data, raw)


def read_txs(fn):
    txs, pending, base, prev = [], {}, 0, None
    stop, stop_data, cut_seen = (CUTS.get(fn) or (None, None))[0], (CUTS.get(fn) or (None, None))[1], False
    with U.open_any(fn) as f:
        for line in f:
            p = line.split(None, 13)
            if len(p) < 4 or p[2] not in 'SC' or not (p[3].startswith('Ci:') or p[3].startswith('Co:')):
                continue
            s = int(p[1])
            if prev is not None and s < prev - HALF:
                base += WRAP
            prev = s
            if cut_seen:
                break
            if stop is not None and s == stop and p[2] == 'C' and len(p) > 7 and p[7] == stop_data:
                cut_seen = True       # the wedge's first wrong read: nothing after it belongs to a working link
            if p[2] == 'S':
                if p[4] == 's' and len(p) > 8:
                    pending[p[0]] = (base + s, p[7].lower(), p[3][:2])
            else:
                q = pending.pop(p[0], None)
                if q is None:
                    continue
                data = p[7] if len(p) > 7 and p[6] == '=' else None
                txs.append(Tx(q[0], base + s, p[0], 'in' if q[2] == 'Ci' else 'out', q[1], data, s))
    txs.sort(key=lambda t: t.t_cb)
    CUT_SEEN[fn] = cut_seen
    return txs


def klass(txs, i, a_us, b_us):
    """The classes of the config read at index i, with the two distances (µs, or None).

    'bracketed': the mailbox read completed at most a_us before this read's submit and is one of the two
                 control transactions before it, and no mailbox write was submitted in between (the work
                 item got the mutex between two transfers of the scan thread and wants it again now).
    'followed':  the next mailbox read was submitted at most b_us after this read's callback.
    'after-out': the previous transaction of the driver's channel change is a write (the first read after it).
    """
    t = txs[i]
    k, da, db = set(), None, None
    back = txs[max(0, i - 2):i]
    for u in back:
        if u.kind == 'in' and u.reg == '01cc':
            da = t.t_sub - u.t_cb
            if 0 <= da <= a_us:
                k.add('bracketed')
    if 'bracketed' in k:
        for u in txs[i + 1:]:
            if u.kind == 'out' and u.reg in HMBOX:
                if u.t_sub < t.t_cb:
                    k.discard('bracketed')
                break
    for u in txs[i + 1:]:
        if u.kind == 'in' and u.reg == '01cc':
            db = u.t_sub - t.t_cb
            if 0 <= db <= b_us:
                k.add('followed')
            break
        if u.kind == 'out' and u.reg in HMBOX:
            break
    j = i - 1
    while j >= 0 and not (txs[j].reg in CFG or (txs[j].kind == 'out' and txs[j].reg in HMBOX)):
        j -= 1                      # the previous transaction of the driver's channel change
    if j >= 0 and txs[j].kind == 'out':
        k.add('after-out')
    return k, da, db


def main(argv):
    outname = D2 + 'out/contend.txt'
    args = list(argv)
    if '--out' in args:
        n = args.index('--out')
        outname = args[n + 1]
        del args[n:n + 2]
    res = []
    keys = ('bracketed', 'followed', 'followed after-out', 'both', 'alone')
    tot = {L: collections.Counter() for L in LIMITS}
    wrong_in = {L: collections.Counter() for L in LIMITS}
    dist = {L: {'bracketed': [], 'followed': [], 'wrong bracketed': [], 'wrong followed': [], 'wrong followed after-out': []} for L in LIMITS}
    types = {}
    for fn in args:
        txs = read_txs(fn)
        cut_seen_in_file = CUT_SEEN.get(fn, False)
        want = [(label, stamp, reg, data) for label, f, stamp, reg, data in EVENTS if f == fn]
        found = set()
        per = {}
        for L in LIMITS:
            c = collections.Counter()
            w = collections.Counter()
            for i, t in enumerate(txs):
                if t.kind == 'in' and t.reg in CFG:
                    k, da, db = klass(txs, i, *L)
                    hit = [label for label, stamp, reg, data in want
                           if reg == t.reg and data == t.data and abs(stamp - t.raw) <= 2000]
                    if 'bracketed' in k:
                        c['bracketed'] += 1
                        dist[L]['bracketed'].append(da)
                    if 'followed' in k:
                        c['followed'] += 1
                        dist[L]['followed'].append(db)
                        if 'after-out' in k:
                            c['followed after-out'] += 1
                    if 'bracketed' in k and 'followed' in k:
                        c['both'] += 1
                    if not k & {'bracketed', 'followed'}:
                        c['alone'] += 1
                    c['all'] += 1
                    if hit:
                        w['found'] += 1
                        for kk in ('bracketed', 'followed'):
                            if kk in k:
                                w[kk] += 1
                                dist[L]['wrong ' + kk].append(da if kk == 'bracketed' else db)
                        if 'followed' in k and 'after-out' in k:
                            w['followed after-out'] += 1
                            dist[L]['wrong followed after-out'].append(db)
                        if 'bracketed' in k and 'followed' in k:
                            w['both'] += 1
                        if not k & {'bracketed', 'followed'}:
                            w['alone'] += 1
                        types.setdefault(hit[0], {})[L] = ', '.join(sorted(k)) or 'alone'
                        types[hit[0]]['lines'] = ' | '.join(
                            '%s %s %s%s' % (x.kind, x.reg, x.data or '-', ' <<<' if x is t else '') for x in txs[max(0, i - 3):i + 4])
                        types[hit[0]]['da'] = da
                        types[hit[0]]['db'] = db
            tot[L].update(c)
            wrong_in[L].update(w)
            per[L] = (c, w)
        cut = (" (cut at the wedge's first wrong read%s)" % ('' if cut_seen_in_file else ' - NOT FOUND')) if fn in CUTS else ''
        res.append('%s%s: config reads %d: at 1 ms: %s, wrong %s; at 1/5 ms: %s, wrong %s' % (
            fn.replace(W, ''), cut, per[LIMITS[0]][0]['all'],
            ', '.join('%s %d' % kv for kv in sorted(per[LIMITS[0]][0].items()) if kv[0] != 'all'),
            ', '.join('%s %d' % kv for kv in sorted(per[LIMITS[0]][1].items())) or '0',
            ', '.join('%s %d' % kv for kv in sorted(per[LIMITS[1]][0].items()) if kv[0] != 'all'),
            ', '.join('%s %d' % kv for kv in sorted(per[LIMITS[1]][1].items())) or '0'))
    for L in LIMITS:
        T, Wd, D = tot[L], wrong_in[L], dist[L]
        n_all = T['all']
        union = T['bracketed'] + T['followed'] - T['both']
        wu = Wd['bracketed'] + Wd['followed'] - Wd['both']
        res.append('')
        res.append('limits: mailbox read at most %d us before the submit / at most %d us after the callback' % L)
        res.append('  all %d files: config() reads %d; wrong reads among them: %d' % (len(args), n_all, Wd['found']))
        for k in keys:
            res.append('  %-18s reads %7d   wrong reads %d' % (k, T[k], Wd[k]))
        res.append('  bracketed or followed (union): reads %d, wrong %d; neither: reads %d, wrong %d' % (
            union, wu, T['alone'], Wd['alone']))
        if wu and n_all:
            res.append('  if wrong reads fell independently of that order, the chance that all %d fell among the %d reads of that order out of %d: (%d/%d)^%d = %.1e' % (
                wu, union, n_all, union, n_all, wu, (union / n_all) ** wu))
        for nm in ('bracketed', 'followed', 'wrong bracketed', 'wrong followed', 'wrong followed after-out'):
            xs = D[nm]
            res.append('  distance %-24s min %6.0f, median %6.0f, max %8.0f us (n=%d)' % (
                nm + ':', min(xs or [0]), statistics.median(xs or [0]), max(xs or [0]), len(xs)))
    res.append('')
    res.append('the %d wrong reads (class at %d/%d us, at %d/%d us):' % ((len(EVENTS),) + LIMITS[0] + LIMITS[1]))
    for label, f, stamp, reg, data in EVENTS:
        ty = types.get(label)
        if not ty:
            res.append('   %-16s file not among the arguments, or not matched' % label)
            continue
        res.append('   %-16s %s; %s; mailbox read %s; transfers around it: %s' % (
            label, ' / '.join(ty[L] or '?' for L in LIMITS),
            ('%.0f us before its submit' % ty['da']) if ty['da'] is not None else 'no mailbox read in the two transactions before it',
            ('%.0f us after its callback' % ty['db']) if ty['db'] is not None and ty['db'] <= 5000 else 'no mailbox read within 5 ms after it',
            ty['lines']))
    out = '\n'.join(res)
    print(out)
    with open(outname, 'w') as f:
        f.write(out + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
