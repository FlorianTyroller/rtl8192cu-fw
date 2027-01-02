#!/usr/bin/env python3
"""regwatch.py - read-only watcher: log every change of a few MAC registers, with timestamps.

Why: in every wedged register dump (Nov 10, 25, 28) two registers hold values the
driver never writes - 0x0884 (REG_FPGA0_ANALOG2, rtl8xxxu_regs.h) reads 0x00000400
instead of the driver's init-table value 0x000004d5, and bytes 0, 2, 3 of 0x0E08
(REG_TX_AGC_A_CCK1_MCS32) differ from 0x03902a2a (rtl8xxxu_core.c). What changes
them, and whether that happens before or after the link event, is unknown. This
watcher samples them on a healthy stick so the next natural onset shows the order.
Bytes 0x001D and 0x001E of REG_RSV_CTRL (0x001C; neither byte is named in
rtl8xxxu_regs.h) change with no write of the host: 0x001D since Dec 3, 0x001E seen
in the three-hourly dumps of Jan 2. 0x001E was added to the defaults on 2027-01-02
so that the times of both are known to the second, in one line.

It never writes a register. One control-in transfer per register per sample. A line
is written when any value changes and every --heartbeat seconds; read failures and
reopenings are logged too. The device is reopened every --reopen samples and after
a failed read (a handle goes stale when the driver is reloaded).

Usage (as root):  python3 -I regwatch.py [--log /var/log/wifi-calmond/markers.log]
                                     [--regs 0884:4 0E08:4 001D 001E 06B8 0522 0608:4]
                                     [--interval 1] [--heartbeat 600] [--reopen 60]
                                     [--seconds N] [--once]
regread.py must be alongside. --once prints one sample and exits (no log file).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                                   # noqa: E402

DEFAULT_REGS = ('0884:4', '0E08:4', '001D', '001E', '06B8', '0522', '0608:4')   # 001E added 2027-01-02


def parse_regs(specs):
    """['0884:4', '001D'] -> [(0x0884, 4), (0x001D, 1)]"""
    out = []
    for s in specs:
        a, _, w = s.partition(':')
        addr, width = int(a, 16), int(w) if w else 1
        if not 0 <= addr <= 0xfff or width not in (1, 2, 4):
            raise ValueError('bad register %r' % s)
        out.append((addr, width))
    return out


class Stick(object):
    """The stick through usbfs, reopened when asked or after an error."""

    def __init__(self, open_device=None, find_device=None):
        self._open = open_device or (lambda path: os.open(path, os.O_RDWR))
        self._find = find_device or regread.find_device
        self._close = open_device and (lambda fd: fd.close()) or os.close
        self.fd = None

    def open(self):
        self.close()
        path, _, _ = self._find(None, None)
        if not path:
            raise OSError('no Realtek USB wifi device found')
        self.fd = self._open(path)

    def close(self):
        if self.fd is not None:
            try:
                self._close(self.fd)
            except OSError:
                pass
            self.fd = None

    def read(self, addr, width):
        if self.fd is None:
            self.open()
        try:
            d = regread.ctrl_read(self.fd, addr, width, timeout_ms=1000)
        except OSError:
            self.close()
            raise
        if len(d) != width:
            raise OSError('register 0x%04X: short read (%d of %d bytes)' % (addr, len(d), width))
        return int.from_bytes(d, 'little')

    def sample(self, regs):
        """List of values in the order of regs; raises OSError (and closes) if one read fails."""
        return [self.read(a, w) for a, w in regs]


def stamp(t=None):
    return time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(t if t is not None else time.time()))


def watch(stick, regs, out, seconds, interval, heartbeat, reopen_after,
          clock=time.monotonic, sleep=time.sleep):
    """Sample until `seconds` of clock time have passed (None: forever).

    `out(text)` receives one line per event. Returns the number of samples.
    """
    fmt = ['%04X=%%0%dX' % (a, 2 * w) for a, w in regs]
    since_reopen = 0
    last = None
    last_line = clock()
    n = 0
    t_end = None if seconds is None else clock() + seconds
    while True:
        t = clock()
        if t_end is not None and t >= t_end:
            break
        try:
            if since_reopen >= reopen_after:
                stick.open()
                since_reopen = 0
            vals = stick.sample(regs)
        except OSError as e:
            out('%s READ FAILED: %s' % (stamp(), e))
            stick.close()
            since_reopen = 0
            last = None                     # force a line after a gap
            sleep(interval)
            continue
        since_reopen += 1
        n += 1
        if vals != last or t - last_line >= heartbeat:
            out('%s %d  %s' % (stamp(), n, '  '.join(f % v for f, v in zip(fmt, vals))))
            last, last_line = vals, t
        if t_end is not None and clock() >= t_end:
            break
        sleep(max(0.0, interval - (clock() - t)))
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description='log every change of a few MAC registers (read-only; see module docstring)')
    ap.add_argument('--log', default='/var/log/wifi-calmond/markers.log')
    ap.add_argument('--regs', nargs='+', default=list(DEFAULT_REGS))
    ap.add_argument('--interval', type=float, default=1.0)
    ap.add_argument('--heartbeat', type=float, default=600.0)
    ap.add_argument('--reopen', type=int, default=60, help='reopen the device after this many samples')
    ap.add_argument('--seconds', type=float, default=None, help='stop after N seconds (default: run forever)')
    ap.add_argument('--once', action='store_true', help='print one sample and exit')
    a = ap.parse_args(argv)
    try:
        regs = parse_regs(a.regs)
    except ValueError as e:
        sys.exit('error: %s' % e)
    stick = Stick()
    if a.once:
        try:
            vals = stick.sample(regs)
        except OSError as e:
            sys.exit('error: %s' % e)
        finally:
            stick.close()
        print('%s  %s' % (stamp(), '  '.join('%04X=%0*X' % (r, 2 * w, v) for (r, w), v in zip(regs, vals))))
        return 0
    try:
        f = open(a.log, 'a', buffering=1)
    except OSError as e:
        sys.exit('error: cannot open the log %s (%s)' % (a.log, e))

    def out(text):
        f.write(text + '\n')

    out('%s regwatch started pid=%d interval=%ss regs=%s'
        % (stamp(), os.getpid(), a.interval, ' '.join(a.regs)))
    try:
        n = watch(stick, regs, out, a.seconds, a.interval, a.heartbeat, a.reopen)
    except KeyboardInterrupt:
        pass
    finally:
        stick.close()
        out('%s regwatch stopped after %d samples' % (stamp(), n))
        f.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
