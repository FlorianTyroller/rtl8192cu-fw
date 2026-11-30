#!/usr/bin/env python3
"""markertimeline.py - runs of the values the driver echoed to marker registers, over time.

At every channel change the driver rewrites REG_FPGA0_ANALOG2 (0x0884) and
REG_TX_AGC_A_CCK1_MCS32 (0x0E08) with read-modify-write (rtl8xxxu_core.c,
rtl8xxxu_gen1_config_channel and rtl8xxxu_gen1_set_tx_power), so the data of those
control-out transfers is a sample of the register at that moment. Scans change the
channel 13 times, so even an associated stick samples the registers every few minutes.

For every capture file this prints the stick's time span and, per register, the
runs of identical values (value, from, to, number of writes), in order.

Times are seconds from the first stick event in the file. With --boot EPOCH (the
wall-clock time of monotonic zero, i.e. `date +%s` minus /proc/uptime) they are
also given as local time: the usbmon stamp is the monotonic clock (wrapping every
4096 s, unwrapped here). That conversion is only as good as --boot and ignores
clock steps, so cross-check it against a known event in the same file.

Usage: python3 -I markertimeline.py [--boot EPOCH] [--regs 0884:4 0E08:4] FILE.gz|FILE ...
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cwtally  # noqa: E402
import scanstats as S  # noqa: E402


def first_event(fn):
    """Stamp of the first stick event in the file."""
    for ts, kind, x in S.events(fn):
        return ts
    return None


def main():
    ap = argparse.ArgumentParser(description='runs of echoed marker register values over time (see module docstring)')
    ap.add_argument('--boot', type=float, default=None, help='epoch of monotonic zero')
    ap.add_argument('--regs', nargs='+', default=['0884:4', '0E08:4'])
    ap.add_argument('files', nargs='+')
    a = ap.parse_args()
    for fn in a.files:
        t0 = first_event(fn)
        print('== %s' % fn)
        if t0 is None:
            print('   no stick events')
            continue
        runs = {}
        last_ts = None
        n_all = 0
        for ts, reg, width, val, _ in cwtally.writes(fn, a.regs):
            n_all += 1
            last_ts = ts
            key = (reg, width)
            r = runs.get(key)
            if r and r[-1][0] == val:
                r[-1][2], r[-1][3] = ts, r[-1][3] + 1
            else:
                runs.setdefault(key, []).append([val, ts, ts, 1])
        if last_ts is None:
            print('   no write to %s' % ' '.join(a.regs))
            continue

        def when(ts):
            rel = (ts - t0) / 1e6
            if a.boot is None:
                return '+%8.0f' % rel
            return '%s (+%.0f)' % (time.strftime('%m-%d %H:%M:%S', time.localtime(a.boot + ts / 1e6)), rel)

        print('   stick traffic: %s .. %s, %d writes' % (when(t0), when(last_ts), n_all))
        for key in runs:
            print('   0x%04X:%d' % key)
            for val, ts0, ts1, n in runs[key]:
                print('      0x%0*X  %s .. %s  x%d' % (2 * key[1], val, when(ts0), when(ts1), n))


if __name__ == '__main__':
    main()
