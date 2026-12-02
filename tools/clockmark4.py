#!/usr/bin/env python3
"""clockmark4.py - the offset between the trace clock and CLOCK_MONOTONIC, to a few microseconds.

The trace clock "global" of ftrace is the kernel's scheduler clock (sched_clock_cpu, an
undisciplined counter), while usbmon stamps with ktime (CLOCK_MONOTONIC, which the timekeeping
disciplines), so the offset drifts slowly and has to be measured before and after a trace.
Consecutive trace_marker writes are merged into one trace event with one timestamp, so markers
cannot time single writes. Here the timed event is a syscall nobody else on this box calls
(sched_getaffinity), whose trace event has its own timestamp: for every call the reads of
CLOCK_MONOTONIC right before and after bound the event's time. The syscall event is switched on
and off again here; this process' own 'sys_sched_getaffinity' lines in the trace are matched to
the calls in order.

Usage: sudo python3 -I clockmark4.py [N]
"""
import os
import re
import sys
import time

n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
EVENT = 'syscalls:sys_enter_sched_getaffinity'
T = '/sys/kernel/debug/tracing/'
pat = re.compile(r'\s(\d+\.\d+): sys_sched_getaffinity')


def put(name, text):
    """Write a line to a tracefs file. open() for append is refused with EINVAL by set_event, so
    write() on a file opened for writing only, like the shell's redirection does."""
    fd = os.open(T + name, os.O_WRONLY)
    try:
        os.write(fd, (text + '\n').encode())
    finally:
        os.close(fd)


before = open(T + 'set_event').read().strip()
if EVENT in before.split():
    raise SystemExit('%s is already in set_event (=%r); not touching it' % (EVENT, before))
cg = time.clock_gettime
rows = []
try:
    put('set_event', EVENT)
    for i in range(n):
        t1 = cg(time.CLOCK_MONOTONIC)
        os.sched_getaffinity(0)
        t2 = cg(time.CLOCK_MONOTONIC)
        rows.append((t2 - t1, i, t1, t2))
finally:
    put('set_event', '!' + EVENT)
time.sleep(0.2)                     # let the events reach the ring buffer
stamps = []
me = re.compile(r'^\s*\S+-%d\s+\[\d+\]\s' % os.getpid())
with open(T + 'trace', errors='replace') as f:
    for line in f:
        if me.match(line) and 'sys_sched_getaffinity(' in line:
            m = pat.search(line)
            if m:
                stamps.append(float(m.group(1)))
if len(stamps) != n:
    print('WARNING: %d syscall events of this process in the trace, %d calls' % (len(stamps), n))
rows.sort()
widths = sorted(r[0] for r in rows)
print('%s pid %d: %d calls (%d events found); bracket widths (µs): min %.0f, median %.0f, 9th decile %.0f' % (
    time.strftime('%H:%M:%S'), os.getpid(), n, len(stamps), widths[0] * 1e6, widths[len(widths) // 2] * 1e6,
    widths[len(widths) * 9 // 10] * 1e6))
print('the five tightest (call number, trace stamp, CLOCK_MONOTONIC before .. after, bracket µs, trace minus monotonic):')
for w, i, t1, t2 in rows[:5]:
    if i < len(stamps):
        print('  #%d: %.6f   %.6f .. %.6f  (%.0f µs)   offset %.6f +-%.0f µs' % (
            i, stamps[i], t1, t2, w * 1e6, stamps[i] - (t1 + t2) / 2, w * 1e6 / 2))
print('set_event before: [%s]; after: [%s]' % (before, open(T + 'set_event').read().strip()))
