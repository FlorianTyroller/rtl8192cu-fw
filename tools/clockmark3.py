#!/usr/bin/env python3
"""clockmark3.py - the offset between the trace clock and CLOCK_MONOTONIC to tens of microseconds,
with a timestamp for every marker.

Consecutive writes to trace_marker are merged into one trace event with one timestamp, so each
marker here is followed by a syscall that has its own trace event (sched_getaffinity, which
nothing else on this box calls). The marker lines then keep their own timestamps in the trace.
Every write is bracketed with reads of CLOCK_MONOTONIC (the clock of usbmon's stamps); the
tightest bracket bounds the error. The syscall event is switched on and off again here.

Usage: sudo python3 -I clockmark3.py LABEL [N]
"""
import os
import sys
import time

label = sys.argv[1] if len(sys.argv) > 1 else 'tight'
n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
EVENT = 'syscalls:sys_enter_sched_getaffinity'
T = '/sys/kernel/debug/tracing/'
before = open(T + 'set_event').read().strip()
if EVENT in before.split():
    raise SystemExit('%s is already in set_event (=%r); not touching it' % (EVENT, before))
def put(name, text):
    """Write a line to a tracefs file. open() for append is refused with EINVAL by set_event, so
    write() on a file opened for writing only, like the shell's redirection does."""
    fd = os.open(T + name, os.O_WRONLY)
    try:
        os.write(fd, (text + '\n').encode())
    finally:
        os.close(fd)


cg = time.clock_gettime
best = None
try:
    put('set_event', EVENT)
    with open(T + 'trace_marker', 'w') as f:
        for i in range(n):
            tag = 'doorpi-%s-%d' % (label, i)
            t1 = cg(time.CLOCK_MONOTONIC)
            f.write(tag + '\n')
            t2 = cg(time.CLOCK_MONOTONIC)
            os.sched_getaffinity(0)
            if best is None or t2 - t1 < best[2] - best[1]:
                best = (tag, t1, t2)
finally:
    put('set_event', '!' + EVENT)
tag, t1, t2 = best
print('%s: tightest of %d: CLOCK_MONOTONIC %.6f .. %.6f (bracket %.0f µs); look up its timestamp in the trace' % (
    tag, n, t1, t2, (t2 - t1) * 1e6))
print('set_event before: [%s]; after: [%s]' % (before, open(T + 'set_event').read().strip()))
