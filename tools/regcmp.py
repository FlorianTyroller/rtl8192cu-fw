#!/usr/bin/env python3
"""regcmp.py - compare register dumps of the stick (regread.py --dump 0000:1000 files).

Two groups are given, each file as LABEL=PATH:

    python3 -I regcmp.py --wedged "Nov25a=.../02-dump-wedged-1.txt" ... --healthy "Nov30=..." ...

Healthy-vs-healthy first: how many addresses differ between healthy files
(and between wedged files), then the bytes that read the same in every
wedged dump and that value in no healthy dump ("stable markers"), with the
value of every file. The same for aligned 2- and 4-byte words is reported
as extra lines when a marker word adds information beyond its bytes.

A marker is only a candidate: whether it means anything needs a control of
the same state and uptime (CLAUDE.md, "Before claiming a cause").

Usage: python3 -I regcmp.py --wedged L=P [L=P ...] --healthy L=P [...] [--show ADDR ...] [--varying N]
       --show    print the value of these addresses (hex, ADDR[:WIDTH]) in every file
       --varying print the N addresses that vary most within a group (default 0)
"""
import argparse
import collections
import sys


def load(path):
    """{address: byte} from a regread --dump file; other lines are ignored."""
    mem = {}
    for line in open(path, errors='replace'):
        if len(line) > 5 and line[4] == ':' and all(c in '0123456789abcdefABCDEF' for c in line[:4]):
            try:
                base = int(line[:4], 16)
                vals = [int(x, 16) for x in line[5:].split()]
            except ValueError:
                continue
            if len(vals) != 16:
                continue
            for i, v in enumerate(vals):
                mem[base + i] = v
    return mem


def word(mem, addr, width):
    try:
        return int.from_bytes(bytes(mem[a] for a in range(addr, addr + width)), 'little')
    except KeyError:
        return None


def fmt(v, width):
    return '-' if v is None else '%0*x' % (2 * width, v)


def main():
    ap = argparse.ArgumentParser(description='compare stick register dumps (see module docstring)')
    ap.add_argument('--wedged', nargs='+', default=[])
    ap.add_argument('--healthy', nargs='+', default=[])
    ap.add_argument('--show', nargs='*', default=[])
    ap.add_argument('--varying', type=int, default=0)
    ap.add_argument('--diff', action='store_true', help='list every byte that separates the groups')
    a = ap.parse_args()
    groups = collections.OrderedDict([('wedged', a.wedged), ('healthy', a.healthy)])
    if not a.wedged or not a.healthy:
        sys.exit('two groups are needed')
    files = collections.OrderedDict()          # (group, label) -> memory
    for g, items in groups.items():
        for it in items:
            label, _, path = it.partition('=')
            try:
                files[(g, label)] = load(path)
            except OSError as e:
                sys.exit('cannot read %s: %s' % (path, e))
    labels = list(files)
    n_bytes = len(next(iter(files.values())))
    print('files: %d wedged, %d healthy; %d bytes each' % (len(a.wedged), len(a.healthy), n_bytes))

    # healthy-vs-healthy and wedged-vs-wedged first
    for g in groups:
        mems = [m for (gr, _), m in files.items() if gr == g]
        if len(mems) < 2:
            continue
        varying = [addr for addr in range(n_bytes) if len({m.get(addr) for m in mems}) > 1]
        print('%-7s vs %s: %d of %d bytes differ between at least two of the %d files'
              % (g, g, len(varying), n_bytes, len(mems)))
        if a.varying:
            # where do the differences sit? 256-byte blocks, most first
            blocks = collections.Counter(addr >> 8 for addr in varying)
            print('   differing bytes per 0x100-block: '
                  + ' '.join('%02x00:%d' % (b, c) for b, c in sorted(blocks.items(), key=lambda kv: -kv[1])[:a.varying]))
    allmem = [m for (g, _), m in files.items()]
    gw = [m for (g, _), m in files.items() if g == 'wedged']
    gh = [m for (g, _), m in files.items() if g == 'healthy']
    diff_groups = [addr for addr in range(n_bytes) if {m.get(addr) for m in gw}.isdisjoint({m.get(addr) for m in gh})]
    print('bytes with no value in common between the wedged and the healthy group: %d of %d' % (len(diff_groups), n_bytes))
    if a.diff:
        for addr in diff_groups:
            print('  0x%04X  wedged {%s}   healthy {%s}' % (
                addr, ','.join('%02X' % v for v in sorted({m.get(addr) for m in gw})),
                ','.join('%02X' % v for v in sorted({m.get(addr) for m in gh}))))

    # stable markers
    for width in (1, 2, 4):
        for addr in range(0, n_bytes, width):
            wv = {word(m, addr, width) for m in gw}
            hv = {word(m, addr, width) for m in gh}
            if len(wv) != 1 or None in wv or not wv.isdisjoint(hv):
                continue
            if width > 1 and all(addr + i in markers1 for i in range(width)):
                continue                      # every byte of the word is already a byte marker
            tag = 'byte' if width == 1 else ('word%d' % width)
            print('stable marker (%s) 0x%04X = %s in all wedged dumps, in none healthy:  %s'
                  % (tag, addr, fmt(wv.pop(), width),
                     '  '.join('%s=%s' % (l, fmt(word(files[(g, l)], addr, width), width)) for (g, l) in labels)))
            if width == 1:
                markers1.add(addr)
    if not markers1:
        print('no byte reads the same in every wedged dump and differs from every healthy dump')

    # the values of given addresses in every file, one line per file
    shows = []
    for s in a.show:
        addr_s, _, w = s.partition(':')
        shows.append((int(addr_s, 16), int(w) if w else 1))
    if shows:
        print('\nvalues of %s (memory order, left to right = low to high address):' % ' '.join(a.show))
        for (g, l) in labels:
            cells = []
            for addr, width in shows:
                m = files[(g, l)]
                cells.append(' '.join('%02X' % m[x] for x in range(addr, addr + width)))
            print('  %-7s %-10s %s' % (g, l, '   '.join(cells)))


markers1 = set()

if __name__ == '__main__':
    main()
