#!/usr/bin/env python3
"""rxerrsel.py - move the type selector of REG_RXERR_RPT (0x0664) one step along a cycle.

Why: the MAC's receive counters sit behind one selector (reg.h:1112-1129, see
rxerrcal.py).  A read-only logger (rxerrlog.py) shows the counter of the type
currently selected.  This tool selects the next type of a cycle so that a timer
can make the logger cover two or more types in turn.  Types 0, 4 and 6 were seen
to keep their own counters running while another type was selected (Dec 6,
rxerrcal: type 4 counted 205 in the 80 s between two passes, the rate it had
while sampled), so nothing is lost by switching.

Not to be left running unattended as it is (review of 2026-12-06): it writes
whatever the link state is.  Before it is put on a timer it needs a guard that
refuses to write while /var/log/wifi-calmond/health.log shows the link bad,
and the wedge playbook must stop the timer first: a wedged stick on the control
build is to be interrogated before anything touches it.

Only bits 28-31 ever change: the new value is the next type shifted by 28,
with the counter bits and the reset bit (RXERR_RPT_RST, bit 27) written as 0,
exactly as in every healthy dump and in rxerrcal.py.  The write goes through
regwrite.write_register: the same refusals (eFuse/EEPROM registers, which this
address is not) and the same log as every other register write.

Usage (as root):
  python3 -I rxerrsel.py --cycle 7,6 --log /var/log/wifi-regwrite.log
The current selector is in the cycle: the next one in the cycle is written.
It is not (0 after a reload or reboot, anything else): the first of the cycle.
Prints and logs old and new value; exit 0 when a write was done or nothing
needed doing, 2 on an error (then nothing was written).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regwrite as R                     # noqa: E402
import rxerrcal as C                     # noqa: E402 (names and constants of the register)

REG_RXERR_RPT = C.REG_RXERR_RPT
SEL_SHIFT = C.SEL_SHIFT


def next_type(current, cycle):
    """The type to select after `current` (a selector nibble) for a cycle like [7, 6]."""
    return cycle[(cycle.index(current) + 1) % len(cycle)] if current in cycle else cycle[0]


def main(argv=None, open_device=None, find_device=None, open_log_file=None):
    open_device = open_device or R.UsbDev
    find_device = find_device or R.regread.find_device
    open_log_file = open_log_file or R.open_log
    ap = argparse.ArgumentParser(description='move the REG_RXERR_RPT type selector along a cycle (see module docstring)')
    ap.add_argument('--cycle', default='7,6', help='types in order, e.g. 7,6')
    ap.add_argument('--log', default='/var/log/wifi-regwrite.log')
    ap.add_argument('--vendor')
    ap.add_argument('--product')
    a = ap.parse_args(argv)
    try:
        cycle = [int(x) for x in a.cycle.split(',') if x != '']
    except ValueError:
        print('error: --cycle must be types separated by commas')
        return 2
    if not cycle or len(set(cycle)) != len(cycle) or any(t not in C.NAMES for t in cycle):
        print('error: --cycle must list known types once each (0-12, 15)')
        return 2
    R.check_writable(REG_RXERR_RPT, 4)
    path, v, p = find_device(a.vendor, a.product)
    if not path:
        print('no Realtek USB wifi device found - the stick is not enumerated at all (USB-level wedge)')
        return 2
    dev = open_device(path)
    try:
        try:
            f = open_log_file(a.log)
        except OSError as e:
            print('error: cannot open the log %s (%s) - nothing is written' % (a.log, e))
            return 2
        with f:
            log = R.make_logger(f)
            data = dev.read(REG_RXERR_RPT, 4)
            if len(data) != 4:
                print('error: 0x%04x could not be read (%d of 4 bytes) - nothing written' % (REG_RXERR_RPT, len(data)))
                return 2
            old = int.from_bytes(data, 'little')
            cur = (old >> SEL_SHIFT) & 0xF
            new_t = next_type(cur, cycle)
            if new_t == cur:
                print('0x%04x: selector already %d (%s); nothing written' % (REG_RXERR_RPT, cur, C.NAMES[cur]))
                return 0
            log('%s session pid=%d writes=1 (rxerrsel: selector bits 28-31 of 0x%04x only)' % (R.now(), os.getpid(), REG_RXERR_RPT))
            _, back = R.write_register(dev, REG_RXERR_RPT, 4, new_t << SEL_SHIFT, None, log)
            print('selector %d (%s) -> %d (%s); read back %s' % (
                cur, C.NAMES.get(cur, '?'), new_t, C.NAMES[new_t],
                'nothing' if back is None else '%d' % ((back >> SEL_SHIFT) & 0xF)))
            return 0
    finally:
        dev.close()


if __name__ == '__main__':
    sys.exit(main())
