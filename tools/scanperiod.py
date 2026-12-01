#!/usr/bin/env python3
"""scanperiod.py FILE [FILE ...] - when do scans start (the read of 0x0550 the driver makes first)?
Prints, per file, the seconds between consecutive scan starts, and the length of each scan
(last config() write of the scan minus its start)."""
import os
import statistics
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import readbacks as R    # noqa: E402'

CFG = R.CFG_WRITE | {0x0550}


def scan_starts(fn):
    addr = R.stick_address(fn)
    p = R.Parser(addr)
    starts, last_cfg, prev_cfg = [], None, None
    for ln in R.open_any(fn):
        t = p.feed(ln)
        if t is None or t['kind'] not in ('r', 'w', 'o') or t['reg'] is None:
            continue
        if t['reg'] == 0x0550 and t['kind'] == 'r':
            starts.append(t['t_sub'])
        if t['reg'] in CFG and t['kind'] in ('w', 'o'):
            prev_cfg = last_cfg
            last_cfg = t['t_cb']
    return starts, last_cfg, prev_cfg


allg = []
for fn in sys.argv[1:]:
    starts, last_cfg, prev_cfg = scan_starts(fn)
    gaps = [(b - a) / 1e6 for a, b in zip(starts, starts[1:])]
    allg += gaps
    print('%s: %d scan starts; gaps between them (s): %s' % (
        os.path.basename(fn), len(starts), ' '.join('%.1f' % g for g in gaps)))
if allg:
    print('all: n=%d min %.1f  median %.1f  max %.1f' % (len(allg), min(allg), statistics.median(allg), max(allg)))
