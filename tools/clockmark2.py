#!/usr/bin/env python3
"""clockmark2.py - the offset between the trace clock and CLOCK_MONOTONIC to tens of microseconds.

Writes N lines into ftrace's trace_marker through one open file and brackets every write with
reads of CLOCK_MONOTONIC (the clock of usbmon's stamps). The marker line in the trace carries the
trace clock's value at the write; the tightest bracket bounds the error. Compare with the
marker's timestamp in the trace file. Read-only apart from the marker lines.

Usage: sudo python3 -I clockmark2.py LABEL [N]
"""
import time
import sys

label = sys.argv[1] if len(sys.argv) > 1 else 'tight'
n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
best = None
cg = time.clock_gettime
with open('/sys/kernel/debug/tracing/trace_marker', 'w') as f:
    for i in range(n):
        tag = 'doorpi-%s-%d' % (label, i)
        t1 = cg(time.CLOCK_MONOTONIC)
        f.write(tag + '\n')
        t2 = cg(time.CLOCK_MONOTONIC)
        if best is None or t2 - t1 < best[2] - best[1]:
            best = (tag, t1, t2)
tag, t1, t2 = best
print('%s: tightest of %d: CLOCK_MONOTONIC %.6f .. %.6f (bracket %.0f µs); trace stamp minus midpoint is the offset' % (
    tag, n, t1, t2, (t2 - t1) * 1e6))
