#!/usr/bin/env python3
"""events.py - every wrong read tools/readbacks.py counted in one or more capture files, with
(1) its order relative to the rate-adaptation work item's mailbox code,
(2) whether the wrong word is what the driver's register buffer held before the read.

Input is the output of readbacks.py run over capture files (its EVENT lines carry the file, the
time in the file and the raw usbmon stamp); the capture files themselves are read again here.

(1) Order. The work item's H2C code is a 1-byte read of 0x01CC followed by a write to 0x01D0-0x01DC.
    bracketed: the mailbox read completed at most 1 ms before the victim's submit (one of the two
               driver transactions before it) and the mailbox write came after the victim;
    followed:  the next mailbox read was submitted at most 1 ms after the victim's callback;
    alone:     neither. Distances are printed in µs either way.
(2) Word. The driver's transactions before the victim (its channel-change registers and the
    mailbox code; the register watcher's and the tools' reads are left out):
    (a) the payload of the last 4-byte transaction before the victim;
    (b) when a 1-byte mailbox read came directly before the victim: its byte, then the two bytes
        of the USB CRC16 of that packet (low byte first), then byte 3 of (a).
    The DMA of a 1-byte packet writes three bytes; a lost read returns the buffer as it was.

Usage: python3 -I events.py --out FILE READBACKS_OUTPUT.txt
"""
import argparse
import collections
import datetime
import os
import re
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import usbstats as U    # noqa: E402'

WRAP, HALF = 4096 * 10**6, 2048 * 10**6
A_US, B_US = 1000, 1000
HMBOX = ('01d0', '01d4', '01d8', '01dc')
CFG = {'0e08', '086c', '0838', '0e00', '0830', '0e04', '0834', '0e10', '083c', '0e14', '0848', '0e18', '084c', '0e1c',
       '0c90', '0c91', '0c92', '0868', '0c98', '0c99', '0c9a', '0603', '0440', '0800', '0900', '0884', '0824', '0820',
       '08b8', '08a0', '0840', '0515', '0517', '063c', '063e'}


def crc16_usb(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc ^ 0xFFFF


def parse_events(text):
    """EVENT lines of a readbacks output: dicts with file, t, stamp, reg, data (memory order), expected."""
    out, fn = [], None
    for line in text.splitlines():
        if line.startswith('== ') and not line.startswith('== all '):
            fn = line[3:].strip()
            continue
        m = re.match(r'^EVENT\s+([\d.]+) s\s+stamp (\d+)\s+read ([0-9A-Fa-f]{4}) = ([0-9A-Fa-f]+)\s+(.*)$', line)
        if m and fn:
            out.append(dict(file=fn, t=float(m.group(1)), stamp=int(m.group(2)), reg=m.group(3).lower(),
                            data=m.group(4).lower(), rest=m.group(5)))
    return out


class Tx:
    __slots__ = ('t_sub', 't_cb', 'tag', 'kind', 'reg', 'data', 'raw', 'lines')

    def __init__(self, t_sub, t_cb, tag, kind, reg, data, raw):
        self.t_sub, self.t_cb, self.tag, self.kind, self.reg, self.data, self.raw = (t_sub, t_cb, tag, kind, reg, data, raw)


def load(fn):
    """All control transfers of the file, in callback order, with unwrapped times and the raw stamps."""
    txs, pending, base, prev, first_raw, n = [], {}, 0, None, None, 0
    with U.open_any(fn) as f:
        for line in f:
            p = line.split(None, 13)
            if len(p) < 4 or p[2] not in 'SC' or not (p[3].startswith('Ci:') or p[3].startswith('Co:')):
                n += 1
                continue
            s = int(p[1])
            if first_raw is None:
                first_raw = s
            if prev is not None and s < prev - HALF:
                base += WRAP
            prev = s
            if p[2] == 'S':
                if p[4] == 's' and len(p) > 8:
                    out_data = p[12].lower() if len(p) > 12 and p[11] == '=' else None   # a write's data is on its submit line
                    pending[p[0]] = (base + s, p[7].lower(), p[3][:2], n, out_data)
            else:
                q = pending.pop(p[0], None)
                if q is None:
                    n += 1
                    continue
                data = p[7].lower() if len(p) > 7 and p[6] == '=' else q[4]
                txs.append(Tx(q[0], base + s, p[0], 'in' if q[2] == 'Ci' else 'out', q[1], data, s))
            n += 1
    txs.sort(key=lambda t: t.t_cb)
    return txs, first_raw


def driver_txs(txs):
    return [t for t in txs if t.reg in CFG or t.reg == '01cc' or t.reg in HMBOX]


def analyse(fn, ev):
    txs, first_raw = load(fn)
    dt = driver_txs(txs)
    # readbacks prints the word as a number; the capture lines hold the bytes in memory order
    raw = (int(ev['data'], 16) & 0xFFFFFFFF).to_bytes(4, 'little').hex()
    hits = [i for i, t in enumerate(dt) if t.kind == 'in' and t.reg == ev['reg'] and t.data == raw and abs(t.raw - ev['stamp']) <= 2000]
    if len(hits) != 1:
        return None, '%d matching lines in the file' % len(hits)
    i = hits[0]
    v = dt[i]

    def same_driver(u):
        # The register watcher reads 0x0884 and 0x0E08 too (through usbfs; it happens to get the same URB
        # address as the driver). The driver's read of one of them is followed by its write to it within
        # two transfers; the watcher's is followed by its other registers.
        return u.reg in ('01cc',) or u.reg in HMBOX or (u.reg in CFG and u.reg not in ('0884', '0e08')) \
            or (u.reg in ('0884', '0e08') and is_drv_read(u))

    def is_drv_read(u):
        for w in txs[txs.index(u) + 1:][:2]:
            if w.reg in CFG or w.reg == '01cc' or w.reg in HMBOX or w.reg in ('001d', '06b8', '0522', '0608'):
                if w.kind == 'out' and w.reg == u.reg and w.t_sub - u.t_cb <= 2000:
                    return True
        return False

    dd = [u for u in dt if same_driver(u) or u is v]     # the read itself even when its caller is not config()
    j = dd.index(v)
    before = [u for u in dd[max(0, j - 6):j] if u.t_cb <= v.t_sub][-4:]
    after = [u for u in dd[j + 1:j + 8] if u.t_sub >= v.t_cb][:6]
    # (1) order
    k, da, dw, db = [], None, None, None
    for u in reversed(before[-2:]):
        if u.kind == 'in' and u.reg == '01cc':
            da = v.t_sub - u.t_cb
    reads_after = [u for u in after if u.kind == 'in' and u.reg == '01cc']
    writes_after = [u for u in after if u.kind == 'out' and u.reg in HMBOX]
    if reads_after:
        db = reads_after[0].t_sub - v.t_cb
    if writes_after:
        dw = writes_after[0].t_sub - v.t_cb
    if da is not None and 0 <= da <= A_US and dw is not None:
        k.append('bracketed')
    if db is not None and 0 <= db <= B_US:
        k.append('followed')
    # (2) word
    obs = bytes.fromhex(raw)
    last4 = next((bytes.fromhex(u.data) for u in reversed(before) if u.kind in ('in', 'out') and len(u.data or '') == 8), None)
    cand = {}
    if last4 is not None:
        cand['a'] = last4
    if before and before[-1].kind == 'in' and before[-1].reg == '01cc' and len(before[-1].data or '') == 2 and last4 is not None:
        c = crc16_usb(bytes.fromhex(before[-1].data))
        cand['b'] = bytes.fromhex(before[-1].data) + bytes([c & 0xff, c >> 8, last4[3]])
    hit = [kk for kk, val in cand.items() if val == obs]
    wall = ''
    m = re.search(r'usbmon-wifi\.log\.(\d{8})-(\d{6})', fn)
    if m and txs:
        end = datetime.datetime.strptime(m.group(1) + m.group(2), '%Y%m%d%H%M%S')
        wall = (end - datetime.timedelta(seconds=(txs[-1].t_cb - v.t_cb) / 1e6)).strftime('%m-%d %H:%M:%S')
    seq = ' | '.join('%s %s %s' % ('R' if u.kind == 'in' else 'W', u.reg, (u.data or '-')) for u in before[-3:]) \
        + '  >>>  R %s %s  <<<' % (v.reg, v.data) + '  | '.join([''] + ['%s %s %s' % ('R' if u.kind == 'in' else 'W', u.reg, (u.data or '-')) for u in after[:4]])
    return dict(label=ev['label'], wall=wall, reg=ev['reg'], obs=raw, num=ev['data'], klass=', '.join(k) or 'alone', da=da, dw=dw, db=db,
                a=cand.get('a'), b=cand.get('b'), hit=', '.join(hit) or 'NEITHER', seq=seq, dur=v.t_cb - v.t_sub), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('readbacks')
    a = ap.parse_args()
    events = parse_events(open(a.readbacks).read())
    seen, uniq = set(), []
    for e in events:                       # the same read appears again in an overlapping snapshot of the capture
        key = (e['stamp'], e['reg'], e['data'])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(e)
    events = uniq
    by_file = collections.OrderedDict()
    for e in events:
        by_file.setdefault(e['file'], []).append(e)
    rows, cache = [], {}
    n = 0
    for fn, evs in by_file.items():
        for e in evs:
            n += 1
            e['label'] = 'E%d' % n
            if fn not in cache:
                cache = {fn: load(fn)}      # one file at a time (they are large)
            r, err = analyse(fn, e)
            if r is None:
                rows.append('%-4s %s: not found (%s)' % (e['label'], os.path.basename(fn), err))
            else:
                rows.append(r)
    out = []
    for r in rows:
        if isinstance(r, str):
            out.append(r)
            continue
        us = lambda x: '-' if x is None else '%+.0f' % x        # noqa: E731
        out.append('%-4s %s  read %s returned %s (as a number 0x%08X), transfer %d µs  ->  %s' % (
            r['label'], r['wall'], r['reg'], r['obs'], int(r['num'], 16), r['dur'], r['klass']))
        out.append('     word: (a) last 4-byte payload before it %s: %s;  (b) mailbox byte + CRC16 + old byte 3 %s: %s' % (
            r['a'].hex() if r['a'] is not None else '-', 'EQUALS the wrong word' if r['hit'] == 'a' else 'differs',
            r['b'].hex() if r['b'] is not None else 'n/a',
            ('EQUALS the wrong word' if r['hit'] == 'b' else 'differs') if r['b'] is not None else 'n/a'))
        out.append('     order: mailbox read %s µs before the submit; mailbox write %s µs after the callback; next mailbox read %s µs after it' % (
            us(r['da']), us(r['dw']), us(r['db'])))
        out.append('     driver transfers: ' + r['seq'])
    good = [r for r in rows if not isinstance(r, str)]
    out.append('')
    out.append('events: %d; order: %s; wrong word equals (a) the last 4-byte payload: %d, equals (b) mailbox byte + CRC16 + old byte 3: %d, neither: %d' % (
        len(good), ', '.join('%s %d' % kv for kv in sorted(collections.Counter(r['klass'] for r in good).items())),
        sum(1 for r in good if r['hit'] == 'a'), sum(1 for r in good if r['hit'] == 'b'), sum(1 for r in good if r['hit'] == 'NEITHER')))
    text = '\n'.join(out)
    print(text)
    if a.out:
        with open(a.out, 'w') as fh:
            fh.write(text + '\n')


if __name__ == '__main__':
    main()
