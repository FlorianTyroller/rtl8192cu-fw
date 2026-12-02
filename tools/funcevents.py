#!/usr/bin/env python3
"""funcevents.py - which lock was a waiting thread about to take, and in which function?

Input: a ftrace buffer (scripts/functrace.sh) holding both the entry events of the function tracer
(the driver's register-access functions, with their callers) and the mutex-waiter events of the
kprobe on __mutex_add_waiter (scripts/waitertrace.sh). For every waiter event, the last function
event of the same thread before it is what that thread had entered when it queued itself.

Usage: python3 -I funcevents.py TRACEFILE
"""
import collections
import re
import sys

FUNC = re.compile(r'^\s*(\S+)-(\d+)\s+\[\d+\]\s+\S+\s+(\d+\.\d+): (\S+) <-(\S+)')
MAW = re.compile(r'^\s*(\S+)-(\d+)\s+\[\d+\]\s+\S+\s+(\d+\.\d+): maw: .*lock=0x([0-9a-f]+)')


def main():
    last = {}                     # pid -> (time, 'func <-caller')
    per_lock = collections.defaultdict(collections.Counter)
    tasks = collections.defaultdict(collections.Counter)
    callers = collections.Counter()
    nfun = nmaw = 0
    first = lastt = None
    rows = []
    for line in open(sys.argv[1], errors='replace'):
        m = FUNC.match(line)
        if m:
            nfun += 1
            last[m.group(2)] = (float(m.group(3)), '%s <-%s' % (m.group(4), m.group(5)), m.group(1))
            callers['%s <-%s [%s]' % (m.group(4), m.group(5), m.group(1))] += 1
            lastt = float(m.group(3))
            if first is None:
                first = lastt
            continue
        m = MAW.match(line)
        if m:
            nmaw += 1
            ctx = last.get(m.group(2))
            what = ctx[1] if ctx else '(no function event of this thread before it)'
            per_lock[int(m.group(4), 16)][what] += 1
            tasks[int(m.group(4), 16)][m.group(1)] += 1
            rows.append('%s %s: lock %s, %s' % (m.group(3), m.group(1), m.group(4), what))
    print('function events: %d, waiter events: %d, window %.3f .. %.3f (%.0f s)' % (nfun, nmaw, first or 0, lastt or 0, (lastt or 0) - (first or 0)))
    print('function events by caller:')
    for k, n in callers.most_common(40):
        print('   %7d  %s' % (n, k))
    print('waiter events by lock and the function the thread had entered:')
    for lock, c in sorted(per_lock.items(), key=lambda kv: -sum(kv[1].values())):
        print('  lock %#x: %d events; threads %s' % (lock, sum(c.values()), ', '.join('%s %d' % kv for kv in tasks[lock].most_common(6))))
        for k, n in c.most_common(8):
            print('      %4d  %s' % (n, k))
    if len(sys.argv) > 2:
        with open(sys.argv[2], 'w') as f:
            f.write('\n'.join(rows) + '\n')


if __name__ == '__main__':
    main()
