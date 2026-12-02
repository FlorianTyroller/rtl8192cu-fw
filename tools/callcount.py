#!/usr/bin/env python3
"""callcount.py - channel changes (config() calls) of the driver in a CLOCK_MONOTONIC window.

A channel change starts with the driver's read of REG_FPGA0_RF_MODE (0x0800); every such read is
counted once. Files are given in chronological order as CAPTUREFILE:MONO_OF_DAY pairs, where
MONO_OF_DAY is a CLOCK_MONOTONIC second within the hour before the file's first line.

Usage: python3 -I callcount.py MONO_FROM_MONO_MONO_TO FILE:MONO_OF_DAY [FILE:MONO_OF_DAY ...]
"""
import sys

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import waitevents as W    # noqa: E402

a = sys.argv[1].split(':')
lo, hi = float(a[0]) * 1e6, float(a[1]) * 1e6
total = 0
for spec in sys.argv[2:]:
    fn, m = spec.rsplit(':', 1)
    txs = W.load(fn)
    if not txs:
        print('%s: empty' % fn)
        continue
    u0 = txs[0].t_sub
    k = (float(m) * 1e6 - u0) // W.WRAP
    while u0 + k * W.WRAP < float(m) * 1e6:
        k += 1
    abs0 = u0 + k * W.WRAP
    n = sum(1 for t in txs if t.kind == 'in' and t.reg == '0800' and lo <= t.t_sub - u0 + abs0 <= hi)
    first = next((t.t_sub - u0 + abs0 for t in txs if t.kind == 'in' and t.reg == '0800' and t.t_sub - u0 + abs0 >= lo), None)
    last = next((t.t_cb - u0 + abs0 for t in reversed(txs) if t.kind == 'in' and t.reg == '0800' and t.t_cb - u0 + abs0 <= hi), None)
    print('%s: starts at CLOCK_MONOTONIC %.3f; %d channel changes in the window' % (fn.split('/')[-1], abs0 / 1e6, n))
    total += n
print('channel changes between CLOCK_MONOTONIC %.3f and %.3f (%.0f s): %d' % (lo / 1e6, hi / 1e6, (hi - lo) / 1e6, total))
