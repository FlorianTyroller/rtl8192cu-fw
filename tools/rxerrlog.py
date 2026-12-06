#!/usr/bin/env python3
"""rxerrlog.py - read-only logger for REG_RXERR_RPT (0x0664): one line per second.

Why: the MAC counts received frames by outcome in one register with a type
selector (see rxerrcal.py for the names from reg.h and the calibration of
Dec 6).  During a dip of the beacon rate the counters can show whether the
AP's lost beacons reached the stick undecodable (a failing or false-alarm
counter rises) or were not received at all (only the OK counter drops).

This tool never writes a register: it imports regread only (no write path
exists in this file), opens the stick like the other read-only loggers and
calls nothing but regread.ctrl_read.  It does not change the selector; the
line tells which type each value belongs to, so a logger started with any
selector, or one that someone switches (rxerrsel.py), is read correctly.

Line (append):  2026-12-06T13:10:01+01:00 t7 4a9a
  time (local, ISO), tN = type selected in bits 28-31, counter bits 0-19.
  A failed read logs:  <time> t? err=<message>

Usage:
  python3 -I rxerrlog.py --log /var/log/wifi-calmond/rxerr.log            # until stopped
  python3 -I rxerrlog.py --log rxerr.txt --seconds 120                    # foreground, 120 s
  python3 -I rxerrlog.py --log /var/log/wifi-calmond/rxerr.log --until "2026-12-16 09:00"
Needs root (usbfs).  About one control-IN transfer of 4 bytes per line.
With --until the process exits with code 0 when the time has come.  Under
systemd run it with Restart=on-failure (or a RuntimeMaxSec), not
Restart=always: with "always" systemd would start it again until the start
limit marks the unit failed (review of 2026-12-06).
One usbfs read a second is still a control transfer next to the driver's: it
belongs in STATE.md as part of whatever long test is running.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                              # noqa: E402  (reads only)

REG_RXERR_RPT = 0x0664


class Stick:
    """The stick through usbfs; reopened when it disappears and comes back."""

    def __init__(self, vendor=None, product=None):
        self.vendor, self.product = vendor, product
        self.dev = None

    def read(self):
        if self.dev is None:
            path, v, p = regread.find_device(self.vendor, self.product)
            if not path:
                raise OSError('no Realtek USB wifi device found')
            self.dev = _Open(path)
        try:
            data = self.dev.read(REG_RXERR_RPT, 4)
        except OSError:
            self.dev = None
            raise
        if len(data) != 4:
            self.dev = None
            raise OSError('short read (%d of 4 bytes)' % len(data))
        return int.from_bytes(data, 'little')


class _Open:
    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR)

    def read(self, addr, width):
        return regread.ctrl_read(self.fd, addr, width)

    def close(self):
        os.close(self.fd)


def main(argv=None):
    ap = argparse.ArgumentParser(description='read-only per-second logger of REG_RXERR_RPT (see module docstring)')
    ap.add_argument('--log', required=True)
    ap.add_argument('--seconds', type=float, default=0.0, help='stop after N seconds (0: until stopped or --until)')
    ap.add_argument('--until', default='', help='stop at this local time, "YYYY-MM-DD HH:MM:SS"')
    ap.add_argument('--interval', type=float, default=1.0)
    ap.add_argument('--vendor')
    ap.add_argument('--product')
    a = ap.parse_args(argv)
    end = time.mktime(time.strptime(a.until, '%Y-%m-%d %H:%M:%S')) if a.until else None
    stick = Stick(a.vendor, a.product)
    t0 = time.monotonic()
    try:
        f = open(a.log, 'a')
    except OSError as e:
        print('error: cannot open the log %s (%s)' % (a.log, e))
        return 2
    with f:
        tick = t0                        # the time of the next read: one cadence, no drift
        while True:
            now = time.time()
            if end is not None and now >= end:
                f.write('%s t- end: --until reached\n' % time.strftime('%Y-%m-%dT%H:%M:%S%z'))
                return 0
            if a.seconds and time.monotonic() - t0 >= a.seconds:
                return 0
            try:
                v = stick.read()
                f.write('%s t%d %05x\n' % (time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(now)),
                                           (v >> 28) & 0xF, v & 0xFFFFF))
            except OSError as e:
                f.write('%s t- err=%s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(now)), str(e)[:80]))
            f.flush()
            tick += a.interval
            delay = tick - time.monotonic()
            if delay < -a.interval:      # the Pi was busy for long: keep the cadence from here
                tick = time.monotonic()
                delay = a.interval
            time.sleep(max(0.0, delay))
    return 0


if __name__ == '__main__':
    sys.exit(main())
