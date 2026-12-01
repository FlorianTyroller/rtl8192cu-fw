#!/usr/bin/env python3
"""h2cinside.py - where does the driver's H2C mailbox pair land next to rtl8xxxu_config() transfers,
and was a read beside it wrong?

Usage: python3 -I h2cinside.py [--carry] [--all] FILE [FILE ...]
An H2C pair is the driver's 1-byte read of REG_HMTFR 0x01CC followed by its HMBOX write
(rtl8xxxu_gen1_h2c_cmd), run from a work item every ~2.07 s. A pair is ADJACENT to a config()
call when a config() transfer ended at most ADJ_US before its read was submitted. For the
adjacent pairs:
  between calls      the first transfer after the pair is the next call's first read (of 0x0E08)
  inside a call      another config() transfer follows within ADJ_US
  end of a call      no config() transfer follows within ADJ_US
"wrong" = a wrong read (the classes of tools/readbacks.py) among the first three transfers after
the pair. At the end every wrong read is listed with its distance to the nearest H2C check
(negative: the check came before the wrong read was submitted).
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readbacks as R    # noqa: E402'

argv = sys.argv[1:]
carry, show_all = '--carry' in argv, '--all' in argv
files = [a for a in argv if not a.startswith('--')]
ADJ_US = 2000


def brief(u):
    if u['reg'] is None:
        return 'ctrl'
    v = '' if u['value'] is None else '=%0*X' % (2 * max(u['nbytes'], 1), u['value'])
    return '%s%04X%s' % ('r' if u['kind'] == 'r' else 'w', u['reg'], v)


class S(R.Stream):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.rows = []       # (check, box write or None, config transfer before the check, first transfer after, next two)
        self.pair = None
        self.checks = []     # (submit stamp, callback stamp) of every H2C check
        self.by_index = {}   # every finalised transfer, by its index
        self.open_rows = []  # rows whose two transfers after the first one are not finalised yet

    def _finalise(self, t):
        super()._finalise(t)
        self.by_index[t['i']] = t
        for row in self.open_rows:                # complete rows that wait for the transfers after n0
            if t['cat'] != 'h2c' and t['i'] > row[3]['i']:
                row[4].append(t)
        self.open_rows = [r for r in self.open_rows if len(r[4]) < 2]
        hist = list(self.recent)                  # ends with t
        if self.pair is not None:
            pr = self.pair
            if t['cat'] == 'h2c' and t['kind'] in ('w', 'o') and pr[1] is None:
                pr[1] = t
                return
            nxt = [u for u in hist if u['i'] > pr[0]['i'] and u['cat'] != 'h2c']
            if nxt:
                row = [pr[0], pr[1], pr[2], nxt[0], []]
                self.rows.append(row)
                self.open_rows.append(row)
                self.pair = None
        if t['cat'] == 'h2c' and t['kind'] == 'r':
            self.checks.append((t['t_sub'], t['t_cb']))
            before = [u for u in hist[:-1] if u['cat'] != 'h2c']
            self.pair = [t, None, before[-1] if before else None]


def wrong_by(st):
    return {rec['t']['i']: rec['ev'] for rec in st.events
            if rec['ev']['kind'] == 'mac' or (rec['ev']['kind'] == 'rf' and R.rf_classes(rec['ev']) != ['channel'])
            or (rec['ev']['kind'] == 'ro' and rec['t']['value'] != R.HSSI_PARM1_INIT)}


classes = collections.Counter()
positions = collections.Counter()
wrong_list = []              # (file, seconds into the file, transfer, nearest H2C check in µs)
total_checks = 0
st = None
for fn in files:
    addr = R.stick_address(fn)
    if st is None or not carry:
        st = S(context=2)
    st.events = []
    st.emit = lambda rec, stream: stream.events.append(rec)
    st.rows = []
    st.checks = []
    st.by_index = {}
    st.open_rows = []
    p = R.Parser(addr)
    with R.open_any(fn) as f:
        for ln in f:
            t = p.feed(ln)
            if t is not None:
                st.push(t)
    st.flush()
    bad = wrong_by(st)
    total_checks += len(st.checks)
    print('== %s: %d H2C checks, %d wrong reads' % (os.path.basename(fn), len(st.checks), len(bad)))
    for i, ev in sorted(bad.items()):
        t = st.by_index[i]
        if st.checks:
            # as readbacks.py measures it: a check that ended before the read was submitted, by how long;
            # otherwise the first check submitted after the read completed
            before = min([t['t_sub'] - c[1] for c in st.checks if c[1] <= t['t_sub']] or [1 << 62])
            after = min([c[0] - t['t_cb'] for c in st.checks if c[0] >= t['t_cb']] or [1 << 62])
            if before <= after:
                near = '%s: an H2C check ended %s µs before it was submitted' % (brief(t), before)
            else:
                near = '%s: the next H2C check was submitted %s µs after it completed' % (brief(t), after)
        else:
            near = '%s: no H2C check in the file' % brief(t)
        wrong_list.append((os.path.basename(fn), (t['t_cb'] - st.t0) / 1e6, near))
    for chk, box, prev, n0, after in st.rows:
        if prev is None or not prev['cfg'] or chk['t_sub'] - prev['t_cb'] > ADJ_US:
            continue                                    # not adjacent to a config() transfer
        badidx = [u['i'] for u in [n0] + after if u['i'] in bad]
        gap_after = n0['t_sub'] - (box or chk)['t_cb']
        if n0['cfg'] and gap_after <= ADJ_US:
            where = 'between calls' if n0['kind'] == 'r' and n0['reg'] == 0x0E08 else 'inside a call'
        else:
            where = 'end of a call'
        classes[(where, bool(badidx))] += 1
        if where == 'inside a call':
            positions[(brief(prev), brief(n0), bool(badidx))] += 1
        if badidx or show_all:
            what = '; '.join('%s got %08X expected %08X' % (brief(u), bad[u['i']]['value'], bad[u['i']]['expected'])
                             for u in [n0] + after if u['i'] in bad)
            print('  +%10.3f s  %-14s | %s %s | %-30s gaps %4.0f / %5.0f µs  %-14s%s' % (
                (chk['t_cb'] - st.t0) / 1e6, brief(prev), brief(chk), brief(box) if box else '(no box write)',
                brief(n0) + (' + ' + brief(after[1]) if len(after) > 1 else ''),
                chk['t_sub'] - prev['t_cb'], gap_after, where, '   <<< WRONG READ: ' + what if badidx else ''))
print('== all %d files: %d H2C checks; pairs adjacent (within %d µs) to a config() transfer:' % (len(files), total_checks, ADJ_US))
for where in ('between calls', 'inside a call', 'end of a call'):
    n = sum(v for (w, b), v in classes.items() if w == where)
    k = sum(v for (w, b), v in classes.items() if w == where and b)
    print('   %-14s pairs %5d   with a wrong read among the three transfers after: %d' % (where, n, k))
print('== inside a call: transfer before the pair -> first transfer after it: pairs, with a wrong read')
for k in sorted(positions, key=lambda k: -positions[k]):
    n = sum(v for kk, v in positions.items() if kk[:2] == k[:2])
    print('   %-14s -> %-32s pairs %3d  wrong %d' % (k[0], k[1], n, positions[k] if k[2] else 0))
print('== every wrong read and its nearest H2C check')
for fn, sec, near in wrong_list:
    print('   %-34s +%11.3f s  %s' % (fn, sec, near))
