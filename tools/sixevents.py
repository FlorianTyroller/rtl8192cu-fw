#!/usr/bin/env python3
"""sixevents.py - the raw capture lines around each of the six wrong reads, as plain text.

For every (file, register, value in memory order) below: the control-in callback of a read of
that register whose data equals the value, with the control transfers before and after it.
Output: out/six-events-raw.txt
"""
import os
import sys

sys.path.insert(0, '/home/florian/rtl8192cu-fw/tools')
import usbstats as U    # noqa: E402'

W = '/home/florian/wedge-captures/'
EVENTS = [
    ('Nov 6, 20261106-0126-wedge.gz, read of 0x0884 returned 0040bf00', W + '20261106-0126-wedge.gz', '0884', '0040bf00'),
    ('Nov 29, 20261129-controls/usbmon-healthy/usbmon-wifi.log.1.gz, read of 0x0820 returned 04003980', W + '20261129-controls/usbmon-healthy/usbmon-wifi.log.1.gz', '0820', '04003980'),
    ('Nov 30 23:12, 20261201-0830-daily/pi/var/log/usbmon-wifi.log.8.gz, read of 0x0820 returned 04003980', W + '20261201-0830-daily/pi/var/log/usbmon-wifi.log.8.gz', '0820', '04003980'),
    ('Nov 30 23:53, 20261201-0830-daily/pi/var/log/usbmon-wifi.log.8.gz, read of 0x0884 returned 00000000', W + '20261201-0830-daily/pi/var/log/usbmon-wifi.log.8.gz', '0884', '00000000'),
    ('Dec 1 00:13:42, 20261201-0830-daily/pi/var/log/usbmon-wifi.log.7.gz, read of 0x08B8 returned 0040bf01', W + '20261201-0830-daily/pi/var/log/usbmon-wifi.log.7.gz', '08b8', '0040bf01'),
    ('Dec 1 08:35, 20261201-0830-daily/pi/var/log/usbmon/usbmon-wifi.log.live-0848, read of 0x0820 returned 04003980', W + '20261201-0830-daily/pi/var/log/usbmon/usbmon-wifi.log.live-0848', '0820', '04003980'),
]
BEFORE, AFTER = 44, 28
out = []
for title, fn, reg, val in EVENTS:
    ctrl = []            # (index in file, line)
    tags = {}
    hit = None
    for i, line in enumerate(U.open_any(fn)):
        p = line.split()
        if len(p) < 8 or p[2] not in 'SC' or not p[3].startswith(('Ci:', 'Co:')):
            continue
        ctrl.append((i, line.rstrip()))
        if p[2] == 'S' and p[4] == 's':
            tags[p[0]] = p[7]
        elif p[2] == 'C' and tags.get(p[0], '') == reg and len(p) > 7 and p[6] == '=' and p[7] == val:
            if hit is None:
                hit = len(ctrl) - 1
    out.append('=' * 100)
    out.append('EVENT %s' % title)
    out.append('file: %s   (control transfers only; stamps are usbmon text stamps, (seconds & 0xfff)*1e6 + usec)' % fn)
    out.append('     file line   raw stamp   tag          type endpoint ...   data in memory order')
    if hit is None:
        out.append('   NOT FOUND')
        continue
    for k in range(max(0, hit - BEFORE), min(len(ctrl), hit + AFTER + 1)):
        i, line = ctrl[k]
        p = line.split()
        body = ' '.join(p[2:]).replace(':1:004', '').replace(':1:013', '')
        out.append('%s %8d %12s %-10s %s' % ('>>' if k == hit else '  ', i, p[1], p[0], body))
dst = os.path.join(W, '20261201-0830-daily/out/six-events-raw.txt')
with open(dst, 'w') as f:
    f.write('\n'.join(out) + '\n')
print('written %s (%d lines)' % (dst, len(out)))
