#!/usr/bin/env python3
"""exposure.py - where the driver's H2C mailbox code lands in the scans, and where the wrong reads fell.

A scan of the driver makes, per channel X, a change to X ("dwell X") and, 84-115 ms later, the change
back to the home channel H ("return X"); once per scan X is H ("dwell H", "return H"). One change is
one rtl8xxxu_config() call with two writes to 0x0840 (the first and the second read-modify-write of
RF 0x18, about 3 ms apart). Changes are paired by their spacing here (a dwell is followed by its
return within DWELL_US; the next dwell comes about 230 ms after that), so no home channel has to be
given. The "slot" of a change is the channel the scan was on: its own for a dwell, the dwell
partner's for a return.

The driver's H2C code (a 1-byte read of 0x01CC and a write to a HMBOX register, rtl8xxxu_gen1_h2c_cmd,
run from the rate-adaptation work item in another thread) is "inside" a change when its read was
submitted from 15 ms before the change's first write to 0.5 ms after its second one.

Usage: python3 -I exposure.py --out FILE FILE [FILE ...]
Prints per file: changes by type, the home channel, the periods of the H2C code and of the scan
slots, every mailbox read inside a change with its slot (in time order), and the wrong reads with
the change they fell in; then the same totals over all files by slot.
Wrong reads: the eight known ones (raw usbmon stamp of the read's callback line), see EVENTS.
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
CUTS = {D1 + 'pi/var/log/usbmon-wifi.log.7.gz': (286401189, '0040bf01')}   # stop this file at the wedge's first wrong read
PAIR_US, DWELL_MIN, DWELL_MAX = 30000, 60000, 160000
BEFORE_US, AFTER_US = 15000, 500
EVENTS = [                  # (label, file, raw stamp of the read's callback, data in memory order)
    ('1 Nov 6', W + '20261106-0126-wedge.gz', 1737921808, '0040bf00'),
    ('2 Nov 29 21:15', W + '20261129-controls/usbmon-healthy/usbmon-wifi.log.1.gz', 1506400561, '04003980'),
    ('3 Nov 30 23:12', D1 + 'pi/var/log/usbmon-wifi.log.8.gz', 719521021, '04003980'),
    ('4 Nov 30 23:53', D1 + 'pi/var/log/usbmon-wifi.log.8.gz', 3161442284, '00000000'),
    ('5 Dec 1 00:13:42', D1 + 'pi/var/log/usbmon-wifi.log.7.gz', 286401189, '0040bf01'),
    ('6 Dec 1 08:35', D1 + 'pi/var/log/usbmon/usbmon-wifi.log.live-0848', 1674563917, '04003980'),
    ('7 Dec 1 19:41', D2 + 'pi/var/log/usbmon-wifi.log.8', 712960622, '00000000'),
    ('8 Dec 2 01:26', D2 + 'pi/var/log/usbmon-wifi.log.4', 949760528, '04003980'),
]
EVENT_REGS = ['0884', '0820', '0820', '0884', '08b8', '0820', '0884', '0820']     # the register of each of the eight


def read_file(fn):
    """Writes to 0x0840 (unwrapped µs, word), submits of reads of 0x01CC (unwrapped µs), H2C mailbox writes,
    the unwrapped times of the EVENTS reads, the first control transfer's time."""
    writes, reads, hmbox, base, prev, ev, first = [], [], [], 0, None, {}, None
    pending = {}
    stop, stop_data, cut_seen = CUTS.get(fn, (None, None))[0], CUTS.get(fn, (None, None))[1], False
    want = [(label, stamp, data) for label, f, stamp, data in EVENTS if f == fn]
    with U.open_any(fn) as f:
        for line in f:
            p = line.split(None, 13)
            if len(p) < 8 or p[2] not in 'SC' or not (p[3].startswith('Ci:') or p[3].startswith('Co:')):
                continue
            s = int(p[1])
            if prev is not None and s < prev - HALF:
                base += WRAP
            prev = s
            if cut_seen:
                break           # the wedge's first wrong read: nothing after it belongs to a working link
            if stop is not None and s == stop and p[2] == 'C' and len(p) > 7 and p[7] == stop_data:
                cut_seen = True
            if first is None:
                first = base + s
            if p[2] == 'S' and p[4] == 's' and len(p) > 8:
                pending[p[0]] = (p[7].lower(), p[3])          # the tag's request: register, direction
                reg = p[7].lower()
                if p[3].startswith('Co:') and len(p) > 12 and p[11] == '=' and reg == '0840':
                    try:
                        writes.append((base + s, int.from_bytes(bytes.fromhex(p[12]), 'little') & 0xFFFF))
                    except ValueError:
                        pass
                elif p[3].startswith('Ci:') and reg == '01cc':     # the capture prints register addresses in lower case
                    reads.append(base + s)
                elif p[3].startswith('Co:') and reg in ('01d0', '01d4', '01d8', '01dc'):
                    hmbox.append(base + s)
            elif p[2] == 'C' and p[3].startswith('Ci:') and want and p[6] == '=' and len(p) > 7:
                for label, f, stamp, data, ereg in [(a, b, c, d, e) for (a, b, c, d), e in zip(EVENTS, EVENT_REGS) if b == fn]:
                    if p[7] == data and stamp - 2000 <= s <= stamp + 2000 and pending.get(p[0], ('', ''))[0] == ereg:
                        ev.setdefault(label, []).append((base + s, s))
    return writes, reads, hmbox, ev, first


def classify(ws):
    """Changes as [first write, second write, word, type, slot, scan]."""
    ch = []
    for t, w in ws:
        if ch and ch[-1][2] & 0xFF == w & 0xFF and t - ch[-1][0] < PAIR_US:
            ch[-1][1] = t                    # the second write of the same change
            continue
        ch.append([t, t, w, 'unpaired', w & 0xFF, 0])
    i = scan = 0
    while i < len(ch):
        if i + 1 < len(ch) and DWELL_MIN <= ch[i + 1][0] - ch[i][0] <= DWELL_MAX and ch[i][1] - ch[i][0] < PAIR_US:
            same = (ch[i][2] & 0xFF) == (ch[i + 1][2] & 0xFF)
            ch[i][3] = 'dwell home' if same else 'dwell other'
            ch[i + 1][3] = 'return home' if same else 'return other'
            ch[i][4] = ch[i + 1][4] = ch[i][2] & 0xFF
            if same:
                scan += 1                   # one home pass per scan: number the scans by it
            ch[i][5] = ch[i + 1][5] = scan
            i += 2
        else:
            i += 1
    return ch


def inside(ch, reads):
    k, ins = 0, []
    for m in reads:                          # both lists are in time order
        while k < len(ch) and ch[k][1] + AFTER_US < m:
            k += 1
        if k < len(ch) and ch[k][0] - BEFORE_US <= m <= ch[k][1] + AFTER_US:
            ins.append((m, ch[k]))
    return ins


def med(xs):
    return statistics.median(xs) if xs else float('nan')


def main(argv):
    outname = D2 + 'out/exposure.txt'
    args = list(argv)
    if '--out' in args:
        k = args.index('--out')
        outname = args[k + 1]
        del args[k:k + 2]
    res = []
    tot_type, tot_slot, inside_slot, inside_type, event_slot = (collections.Counter() for _ in range(5))
    homes = collections.Counter()
    types = {}
    for fn in args:
        ws, reads, hmbox, ev, first = read_file(fn)
        if not ws:
            res.append('%s: no writes to 0x0840' % fn.replace(W, ''))
            continue
        ch = classify(ws)
        home = collections.Counter(w & 0xFF for t1, t2, w, typ, slot, sc in ch if typ == 'return other').most_common(1)
        home = home[0][0] if home else -1
        homes[(fn, home)] += 1
        c = collections.Counter(x[3] for x in ch)
        tot_type.update(c)
        for x in ch:
            tot_slot[x[4]] += 1
        ins = inside(ch, reads)
        for m, x in ins:
            inside_slot[x[4]] += 1
            inside_type[x[3]] += 1
        h2c_period = [b - a for a, b in zip(reads, reads[1:]) if 500000 < b - a < 5000000]
        slot_period = [ch[i + 2][0] - ch[i][0] for i in range(len(ch) - 2)
                       if ch[i][3] == 'dwell other' and ch[i + 1][3] == 'return other' and ch[i + 2][3] == 'dwell other'
                       and (ch[i + 2][2] & 0xFF) == (ch[i][2] & 0xFF) + 1]
        name = fn.replace(W, '')
        res.append('%s: %s, home channel %d, %d changes: %s; %.1f min' % (
            name, '(link state: see the journal)', home, len(ch),
            ', '.join('%s %d' % kv for kv in sorted(c.items())), (ch[-1][1] - first) / 60e6))
        res.append('    H2C reads %d: period %.3f-%.3f s (median %.3f); scan starts per hour %.1f; dwell X to dwell X+1 median %.0f ms (n=%d); '
                   'changes per hour %.0f' % (
                       len(reads), min(h2c_period) / 1e6 if h2c_period else 0, max(h2c_period) / 1e6 if h2c_period else 0,
                       med(h2c_period) / 1e6, ch[-1][5] / ((ch[-1][1] - first) / 3600e6), med(slot_period) / 1000.0, len(slot_period),
                       len(ch) / ((ch[-1][1] - first) / 3600e6)))
        res.append('    changes by slot: %s' % ', '.join('%d:%d' % kv for kv in sorted(collections.Counter(x[4] for x in ch).items())))
        res.append('    mailbox reads inside changes: %d = %s' % (len(ins), ', '.join('%s %d' % kv for kv in sorted(collections.Counter(x[3] for m, x in ins).items()))))
        res.append('    by slot: %s' % (', '.join('%d:%d' % kv for kv in sorted(collections.Counter(x[4] for m, x in ins).items())) or 'none'))
        res.append('    in time order (minutes from the first transfer: slot, type, channel written, mailbox write +ms): %s' % (
            '; '.join('%.1f: slot %d, %s, ch %d, hmbox %+.1f' % (
                (m - first) / 60e6, x[4], x[3], x[2] & 0xFF,
                (min([h for h in hmbox if h >= m] or [m]) - m) / 1000.0) for m, x in ins) or 'none'))
        for label, ts in sorted(ev.items()):
            if len(ts) != 1:
                types[label] = 'the read occurs %d times in the file' % len(ts)
                continue
            t = ts[0][0]
            after = [x for x in ch if -30000 <= x[0] - t < 20000]
            if not after:
                types[label] = 'no change within 20 ms'
                continue
            x = after[0]
            event_slot[x[4]] += 1
            near = [(m - t) / 1000.0 for m, y in ins if y is x]
            nxt = [(h - t) / 1000.0 for h in hmbox if -20000 <= h - t <= 20000]
            types[label] = ('%s, channel %d, slot %d (the change\'s first write %+.1f ms after the read); mailbox reads in this change: %s ms; '
                            'mailbox writes within +-20 ms: %s ms' % (
                                x[3], x[2] & 0xFF, x[4], (x[0] - t) / 1000.0, ', '.join('%+.3f' % v for v in near) or 'none',
                                ', '.join('%+.3f' % v for v in nxt) or 'none'))
    res.append('')
    res.append('all %d files: %d changes: %s; home channels: %s' % (
        len(args), sum(tot_type.values()), ', '.join('%s %d' % kv for kv in sorted(tot_type.items())),
        ', '.join('channel %d in %d files' % (h, n) for h, n in sorted(collections.Counter({h: 0 for (f, h) in homes}).items()) for n in [sum(1 for (f, hh) in homes if hh == h)])))
    res.append('mailbox reads inside changes: %d = %s' % (sum(inside_type.values()), ', '.join('%s %d' % kv for kv in sorted(inside_type.items()))))
    res.append('')
    res.append('by slot (the channel the scan was on)          ' + ' '.join('%6d' % s for s in range(1, 14)))
    res.append('  changes (dwell and return on that channel)   ' + ' '.join('%6d' % tot_slot[s] for s in range(1, 14)))
    res.append('  mailbox reads inside                          ' + ' '.join('%6d' % inside_slot[s] for s in range(1, 14)))
    res.append('  wrong reads (events 1-8)                      ' + ' '.join('%6d' % event_slot[s] for s in range(1, 14)))
    res.append('')
    res.append('the eight wrong reads, by the change they fell in:')
    for label, f, stamp, data in EVENTS:
        res.append('   %-16s %s' % (label, types.get(label, 'file not among the arguments')))
    out = '\n'.join(res)
    print(out)
    with open(outname, 'w') as f:
        f.write(out + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
