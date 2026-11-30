#!/usr/bin/env python3
"""scanstats.py - what a scanning RTL8188CUS stick sends and receives, from a usbmon capture.

Reads a usbmon text capture (first 32 bytes of each transfer) and reports:
  * whole-file counts, independent of any segmentation: received frames by class
    (bc broadcast / mc multicast / uc unicast), probe requests sent (bulk-out,
    management queue 0x12, broadcast flag in the TX descriptor), and unicast
    frames received within 40 ms after a probe request;
  * with --split: the same counts for the two parts on either side of the
    longest silence of the stick in the file (the USB re-enumeration of a
    driver reload, several seconds);
  * per dwell window (from one channel write to the next): probe requests and
    frames received, overall and within 40 ms after a probe request. Windows
    shorter than --min-dwell are skipped in this table only.

A channel write is a control-out to 0x0840 (REG_FPGA0_XA_LSSI_PARM) whose bits
20-27 (FPGA0_LSSI_PARM_ADDR_SHIFT / _MASK) hold 0x18 (RF6052_REG_MODE_AG); the
channel is then bits 0-9 of the data (MODE_AG_CHANNEL_MASK), all rtl8xxxu_regs.h.

Frame types are not captured. The classes come from bits 31/30 of the second
dword of the RX descriptor (bc, mc in struct rtl8xxxu_rxdesc16, rtl8xxxu.h).

  * with --cut SECONDS: the same counts for the two parts before and after a
    file offset given by the caller (seconds from the first event), e.g. the
    time of a driver reload taken from an independent log.

Usage: python3 -I scanstats.py FILE.gz|FILE [...] [--min-dwell 50] [--split] [--cut S] [--verbose]
"""
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usbstats as U  # noqa: E402

MGNT = 0x12                      # TXDESC_QUEUE_MGNT
RF_MODE_AG = 0x18
AFTER_MS = 40
# usbmon text stamps are (seconds & 0xFFF) * 1e6 + microseconds (mon_text.c, mon_get_timestamp):
# they wrap every 4096 s. Checked on the captures: no raw stamp reaches 4.096e9.
WRAP_US = 4096 * 1000000


_ADDR = {}


def stick_addr(fn):
    """'bus:address' of the stick in this capture, or None.

    The address changes at every re-enumeration (004 on Nov 6, 013 since Nov 29), so
    the stick is recognised by its protocol: the only device with vendor control
    transfers, bmRequestType 0xc0/0x40, bRequest 0x05 (REALTEK_USB_CMD_REQ,
    rtl8xxxu_core.c), on its control endpoint.
    """
    key = (fn, os.path.getmtime(fn))
    if key not in _ADDR:
        m = _CTRL_RE.search(U.open_any(fn).read(8000000))
        _ADDR[key] = m.group(1) if m else None
    return _ADDR[key]


_CTRL_RE = re.compile(r'^\S+ \d+ S C[io]:(\d+:\d+):0 s (?:c0|40) 05 ', re.M)


def events(fn):
    """Yield (ts unwrapped, kind, payload) in file order; kind: 'ch', 'tx', 'rx'."""
    addr = stick_addr(fn)
    if addr is None:
        return
    co, bo, bi = 'Co:' + addr + ':0', 'Bo:' + addr, 'Bi:' + addr
    off = 0
    prev = None
    for line in U.open_any(fn):
        p = line.split()
        if len(p) < 7:
            continue
        ep = p[3]
        try:
            ts = int(p[1])
        except ValueError:
            continue
        if prev is not None and ts + (1 << 31) < prev:
            off += WRAP_US
        prev = ts
        ts += off
        if ep.startswith(co):
            # control-out submit: s bmRequestType bRequest wValue wIndex wLength len = data
            if p[2] == 'S' and p[4] == 's' and len(p) > 12 and p[11] == '=' and p[7] == '0840':
                w = U.bytes_le(p[12:])
                if (w >> 20) & 0xff == RF_MODE_AG:
                    yield ts, 'ch', w & 0x3ff
            continue
        if p[6] != '=':
            continue
        d = p[7:]
        if ep.startswith(bo) and p[2] == 'S' and len(d) >= 2:
            w0, w1 = U.le32(d[0]), U.le32(d[1])
            yield ts, 'tx', (w0 & 0xffff, (w0 >> 24) & 1, (w1 >> 8) & 0x1f)   # size, broadcast flag, queue
        elif ep.startswith(bi) and p[2] == 'C' and len(d) >= 2:
            w1 = U.le32(d[1])
            f0 = U.le32(d[0])
            yield ts, 'rx', (f0 & 0x3fff, (w1 >> 31) & 1, (w1 >> 30) & 1)   # length, bc, mc


def is_probe(x):
    """A probe request: a broadcast frame in the management queue."""
    return x[0] > 0 and x[1] == 1 and x[2] == MGNT


def count(evs):
    """Whole-interval counts. `evs` is a list of (ts, kind, payload)."""
    c = collections.Counter()
    last_probe = None
    for ts, kind, x in evs:
        if kind == 'tx':
            if is_probe(x):
                c['probe_req_sent'] += 1
                last_probe = ts
        elif kind == 'rx':
            cls = 'bc' if x[1] else ('mc' if x[2] else 'uc')
            c['rx_' + cls] += 1
            if last_probe is not None and ts - last_probe <= AFTER_MS * 1000:
                c['after_probe_' + cls] += 1
    return c


def dwell_windows(evs):
    """One record per window from a channel write to the next one."""
    out = []
    cur = None
    last_probe = None
    for ts, kind, x in evs:
        if kind == 'ch':
            if cur is not None:
                cur['dur'] = ts - cur['t0']
                out.append(cur)
            cur = dict(ch=x, t0=ts, dur=0, probe=0,
                       rx=collections.Counter(), after=collections.Counter())
            continue
        if cur is None:
            continue
        if kind == 'tx':
            if is_probe(x):
                cur['probe'] += 1
                last_probe = ts
        else:
            cls = 'bc' if x[1] else ('mc' if x[2] else 'uc')
            cur['rx'][cls] += 1
            if last_probe is not None and ts - last_probe <= AFTER_MS * 1000:
                cur['after'][cls] += 1
    if cur is not None:
        out.append(cur)
    return out


def dwell_table(dw, min_ms, chans=None):
    n = probes = with_probe = 0
    rx = collections.Counter()
    after = collections.Counter()
    for w in dw:
        if chans and w['ch'] not in chans:
            continue
        if w['dur'] < min_ms * 1000:
            continue
        n += 1
        probes += w['probe']
        with_probe += 1 if w['probe'] else 0
        rx.update(w['rx'])
        after.update(w['after'])
    return n, probes, with_probe, rx, after


def longest_silence(evs):
    """(index just after the largest gap between consecutive events, gap in seconds)."""
    best = (0, 0)
    for i in range(1, len(evs)):
        g = evs[i][0] - evs[i - 1][0]
        if g > best[0]:
            best = (g, i)
    return best[1], best[0] / 1e6


def show(c):
    keys = ('probe_req_sent', 'rx_bc', 'rx_mc', 'rx_uc', 'after_probe_uc', 'after_probe_bc', 'after_probe_mc')
    return '  '.join('%s=%d' % (k, c[k]) for k in keys if k in c)


def main():
    args, skip = [], 0
    min_ms = 50
    for a in sys.argv[1:]:
        if skip:
            skip -= 1
        elif a in ('--min-dwell', '--cut'):
            skip = 1
        elif not a.startswith('--'):
            args.append(a)
    for i, a in enumerate(sys.argv):
        if a == '--min-dwell':
            min_ms = int(sys.argv[i + 1])
    verbose = '--verbose' in sys.argv
    for fn in args:
        evs = list(events(fn))
        print('== %s' % os.path.basename(fn))
        if not evs:
            print('   no stick events')
            continue
        print('   span %.1f min, %d events' % ((evs[-1][0] - evs[0][0]) / 6e7, len(evs)))
        print('   whole file:  %s' % show(count(evs)))
        if '--split' in sys.argv:
            i, gap = longest_silence(evs)
            print('   split at the longest silence of the stick (%.1f s, ending at +%.1f min):' % (gap, (evs[i][0] - evs[0][0]) / 6e7))
            print('     before:    %s' % show(count(evs[:i])))
            print('     after:     %s' % show(count(evs[i:])))
        for k, a in enumerate(sys.argv):
            if a == '--cut':
                t_cut = evs[0][0] + float(sys.argv[k + 1]) * 1e6
                i = sum(1 for e in evs if e[0] < t_cut)
                print('   cut at +%.0f s (given by the caller):' % float(sys.argv[k + 1]))
                print('     before:    %s' % show(count(evs[:i])))
                print('     after:     %s' % show(count(evs[i:])))
        dw = dwell_windows(evs)
        for lab, chs in (('channel 11', (11,)), ('all channels', None)):
            n, probes, with_probe, rx, after = dwell_table(dw, min_ms, chs)
            print('   dwells >= %d ms, %-13s dwells=%5d probes=%5d  received: %s  within 40 ms after a probe: %s'
                  % (min_ms, lab, n, probes, dict(rx), dict(after)))
        per = collections.Counter(w['ch'] for w in dw if w['dur'] >= min_ms * 1000)
        print('   dwells >= %d ms per channel: %s' % (min_ms, ' '.join('%d:%d' % (c, per[c]) for c in sorted(per))))
        pr = collections.Counter()
        for w in dw:
            pr[w['ch']] += w['probe']
        print('   probe requests sent per channel (all dwell lengths): %s' % ' '.join('%d:%d' % (c, pr[c]) for c in sorted(pr)))
        if verbose:
            shown = 0
            for w in dw:
                if w['ch'] != 11 or w['dur'] < min_ms * 1000:
                    continue
                shown += 1
                if shown > 10:
                    break
                print('     ch11 %.0f ms  probes=%d  received=%s' % (w['dur'] / 1000.0, w['probe'], dict(w['rx'])))


if __name__ == '__main__':
    main()
