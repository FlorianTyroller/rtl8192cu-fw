#!/usr/bin/env python3
"""rcrwatch.py - keep bit 0 of REG_RCR (0x0608) set for a while, to test whether a
wedged stick receives unicast frames once the MAC's own-address filter is bypassed.

RCR_ACCEPT_AP = BIT(0), "Accept all unicast packet" (rtl8xxxu_regs.h). With this
bit set the MAC admits unicast frames whatever their destination address. With
RCR_ACCEPT_PHYS_MATCH (bit 1) alone, the driver's setting, it admits only frames
addressed to the stick.

The driver rewrites REG_RCR at every scan start (0x7000600e) and end (0x700060ce)
(rtl8xxxu_configure_filter), so a single write would be undone within a second. This
tool polls the register and sets bit 0 again each time it was cleared. Every write
goes through regwrite.write_register (same refusals, same log). The driver's next
own write ends the effect; the tool restores nothing.

Usage (as root):  python3 -I rcrwatch.py --seconds 60 --log /var/log/wifi-regwrite.log
Prints the number of writes and the last value read.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regwrite as R                  # noqa: E402

REG_RCR = 0x0608
RCR_ACCEPT_AP = 1


def watch(dev, seconds, log, poll=0.002, clock=time.monotonic, sleep=time.sleep):
    """Set RCR bit 0 whenever it reads 0; returns the number of writes."""
    writes = 0
    t0 = clock()
    while clock() - t0 < seconds:
        old = dev.read(REG_RCR, 4)
        if len(old) == 4:
            v = int.from_bytes(old, 'little')
            if not v & RCR_ACCEPT_AP:
                R.write_register(dev, REG_RCR, 4, v | RCR_ACCEPT_AP, v, log)
                writes += 1
        sleep(poll)
    return writes


def main(argv=None, open_device=None, find_device=None, open_log_file=None):
    open_device = open_device or R.UsbDev
    find_device = find_device or R.regread.find_device
    open_log_file = open_log_file or R.open_log
    ap = argparse.ArgumentParser(description='keep RCR_ACCEPT_AP set for N seconds (see module docstring)')
    ap.add_argument('--seconds', type=float, default=60.0)
    ap.add_argument('--log', default='/var/log/regwrite.log')
    ap.add_argument('--poll', type=float, default=0.002, help='seconds between register reads')
    a = ap.parse_args(argv)
    R.check_writable(REG_RCR, 4)
    path, v, p = find_device(None, None)
    if not path:
        print('no Realtek USB wifi device found - the stick is not enumerated at all (USB-level wedge)')
        return 2
    print('device: %s  idVendor:idProduct = %s:%s' % (path, v, p))
    dev = open_device(path)
    try:
        try:
            f = open_log_file(a.log)
        except OSError as e:
            print('error: cannot open the log %s (%s) - nothing is written' % (a.log, e))
            return 2
        with f:
            log = R.make_logger(f)
            log('%s rcrwatch start seconds=%s' % (R.now(), a.seconds))
            start = dev.read(REG_RCR, 4)
            try:
                writes = watch(dev, a.seconds, log, a.poll)
            except OSError as e:
                print('error:', e)
                return 2
            end = dev.read(REG_RCR, 4)
            log('%s rcrwatch end writes=%d' % (R.now(), writes))
            print('RCR at start 0x%08x, at end 0x%08x; %d writes' % (
                int.from_bytes(start, 'little'), int.from_bytes(end, 'little'), writes))
            return 0
    finally:
        dev.close()


if __name__ == '__main__':
    sys.exit(main())
