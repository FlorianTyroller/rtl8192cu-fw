#!/usr/bin/env python3
"""clockmark.py - one line into ftrace's trace_marker, bracketed by reads of CLOCK_MONOTONIC.
The marker line carries the trace clock's value at that moment; CLOCK_MONOTONIC is the clock
usbmon's stamps use (seconds modulo 4096). The difference is the offset between the two clocks;
the bracket (read before, read after) bounds the error. Run as root.

Usage: sudo python3 -I clockmark.py LABEL
"""
import time
import sys

label = sys.argv[1] if len(sys.argv) > 1 else 'mark'
t1 = time.clock_gettime(time.CLOCK_MONOTONIC)
with open('/sys/kernel/debug/tracing/trace_marker', 'w') as f:
    f.write('doorpi-mark %s\n' % label)
t2 = time.clock_gettime(time.CLOCK_MONOTONIC)
print('%s: CLOCK_MONOTONIC %.6f .. %.6f (bracket %.0f µs); usbmon would print %.6f' % (
    label, t1, t2, (t2 - t1) * 1e6, (t1 % 4096) + (t2 - t1) / 2))
