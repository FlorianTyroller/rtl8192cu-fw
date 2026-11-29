#!/usr/bin/env python3
"""usbstats.py - read rtl8xxxu traffic out of usbmon text captures (first 32 bytes of each transfer).

Yielded by events(): (ts, kind, arg1, arg2, fields) with kind one of
  'rx'  : bulk-in from the stick, an RX descriptor (arg1 = urb length, fields = decoded rxdesc16)
  'tx'  : bulk-out to the stick, a TX descriptor (arg1 = urb length, arg2 = endpoint, fields = raw dwords)
  'cr'  : control-in result (arg1 = register, fields = data bytes as int)
  'cw'  : control-out request (arg1 = register, arg2 = wLength, fields = data bytes as int)
  'ci'  : interrupt-in completion (arg1 = urb length)
"""
import gzip

# usbmon text stamps wrap every 4096 s: (seconds & 0xFFF) * 1e6 + microseconds (mon_text.c).
WRAP_US = 4096 * 1000000


def open_any(fn):
    return gzip.open(fn, 'rt') if fn.endswith('.gz') else open(fn)


def le32(g):
    """One usbmon data group (4 bytes printed in memory order) as a little-endian value."""
    return int(g[6:8] + g[4:6] + g[2:4] + g[0:2], 16)


def bytes_le(groups):
    v = 0
    for i, g in enumerate(groups):
        if len(g) != 8:
            continue
        for j in range(3, -1, -1):
            v = (v << 8) | int(g[2 * j:2 * j + 2], 16)
    return v


def decode_rx(d):
    w0, w1, w2, w3 = (le32(x) for x in d[:4])
    return dict(pktlen=w0 & 0x3fff, crc32=(w0 >> 14) & 1, icverr=(w0 >> 15) & 1, drvinfo=(w0 >> 16) & 0xf,
                sec=(w0 >> 20) & 7, shift=(w0 >> 24) & 3, phystats=(w0 >> 26) & 1,
                macid=w1 & 0x1f, type=(w1 >> 28) & 3, mc=(w1 >> 30) & 1, bc=(w1 >> 31) & 1,
                seq=w2 & 0xfff, frag=(w2 >> 12) & 0xf, pktcnt=(w2 >> 16) & 0xff,
                rxmcs=w3 & 0x3f, rxht=(w3 >> 6) & 1,
                tsfl=le32(d[5]) if len(d) > 5 else None,      # struct rtl8xxxu_rxdesc16: w0-w3, pattern dword, tsfl
                phy0=bytes_le(d[7:9]) if len(d) > 8 else None)   # first bytes of the PHY stats that follow the 24-byte descriptor


def events(fn, want=None):
    for line in open_any(fn):
        p = line.split()
        if len(p) < 6:
            continue
        typ, ep = p[2], p[3]
        if want and not any(w in ep for w in want):
            continue
        if typ == 'C':
            try:
                length = int(p[5])
            except ValueError:
                continue
            d = p[7:] if len(p) > 7 and p[6] == '=' else []
            if len(ep.split(':')) == 4:
                bus, dev, addr, epn = ep.split(':')
                epn = epn.split('=')[0]
            else:
                continue
            if ep.startswith('Bi'):
                yield int(p[1]), 'rx', length, int(epn), decode_rx(d) if len(d) >= 6 else None
            elif ep.startswith('Bo'):
                yield int(p[1]), 'tx', length, int(epn), [le32(x) for x in d]
            elif ep.startswith('Ii'):
                yield int(p[1]), 'ii', length, int(epn), d
        elif typ == 'S' and len(p) > 10 and p[4] == 's' and ep.startswith('C'):
            try:
                reg = int(p[7], 16)
            except ValueError:
                continue
            d = p[12:] if len(p) > 12 and p[11] == '=' else []
            if p[5] == '40':
                yield int(p[1]), 'cw', reg, int(p[9], 16), bytes_le(d)
