#!/usr/bin/env python3
"""rstslog.py - log the BCM2835 power-management (watchdog) registers once (read-only).

Why: the Pi stopped four times on 2026-12-23 without a clean shutdown and without a kernel
message (16:43; and 22:45 to 22:55: two boots of seconds, then a stable one). The watchdog's
sysfs "bootstatus" is always 0 with this driver. The SoC's power-management block keeps
registers that survive a reset; whether they tell a power-on reset from a watchdog reset or a
commanded reboot is not established. The driver source that would name them is not at hand
(the review of 2026-12-24 and the agent remember different offsets for the reset-status
register, 0x20 against 0x10), so the values are logged by offset only.

The block is at 0x20100000 on ARM. The mapping is PROT_READ only: nothing can be written
through it. One line is appended to /var/log/wifi-calmond/rsts.log (and printed): wallclock,
the first eight characters of the boot id, the uptime, and the words at offsets 0x00, 0x10,
0x1C, 0x20 and 0x24 (reg_00 ... reg_24). The wallclock may still be unsynchronised at that
moment: the uptime and the boot id are the reliable fields. Nothing printed names a network.
Observed on 2026-12-24: reg_00 and reg_10 read the same word (0x0000706d), and that word did
not change over two clean reboots.

Usage (as root): python3 -I rstslog.py
"""
import mmap
import os
import struct
import sys
import time

PM_BASE = 0x20100000
LOG = '/var/log/wifi-calmond/rsts.log'
OFFSETS = (0x00, 0x10, 0x1C, 0x20, 0x24)


def read():
    fd = os.open('/dev/mem', os.O_RDONLY | os.O_SYNC)
    try:
        m = mmap.mmap(fd, 4096, mmap.MAP_SHARED, mmap.PROT_READ, offset=PM_BASE)
        try:
            return ' '.join('reg_%02X=0x%08x' % (off, struct.unpack('<I', m[off:off + 4])[0]) for off in OFFSETS)
        finally:
            m.close()
    finally:
        os.close(fd)


def main():
    boot = open('/proc/sys/kernel/random/boot_id').read().strip()
    up = open('/proc/uptime').read().split()[0]
    status = 0
    try:
        regs = read()
    except Exception as exc:                          # reported, never hidden
        regs = 'ERROR %s: %s' % (type(exc).__name__, exc)
        status = 1
    line = '%s boot=%s uptime=%s %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S%z'), boot[:8], up, regs)
    fd = os.open(LOG, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o644)
    try:
        os.write(fd, line.encode())
    finally:
        os.close(fd)
    sys.stdout.write(line)
    return status


if __name__ == '__main__':
    sys.exit(main())
