#!/usr/bin/env python3
"""modeaglog.py - log-only follower of RF6052_REG_MODE_AG (RF 0x18) in the usbmon capture.

Why: on 2026-12-01 the stick's link died when bits 12-17 of RF6052_REG_MODE_AG
(rtl8xxxu_regs.h:1335, "RF channel and BW switch") changed from 0x00 to 0x34;
writing them back restored the link without a driver reload. rtl8xxxu reads this
register and writes it back at every channel change with only the channel and
bandwidth bits replaced (rtl8xxxu_gen1_config_channel, rtl8xxxu_core.c:1303-1327),
so every such write on the USB bus carries the register's other bits as they were
a moment earlier. This tool reads them out of the usbmon text capture and logs
every change - a time series of the field without touching the stick.

It never opens the stick and never writes a register: it only reads
/var/log/usbmon-wifi.log (world-readable) and appends to its own log.

A line is written when bits 12-19 of the register value change, at start, after
a rotation of the capture, and every --heartbeat seconds:
  time  MODE_AG=0xNNNNN ch=N bw=N cap=0xNN  link=...  (change|start|rotated|hb)
cap is bits 12-19 (all bits above the bandwidth bits), so that a healthy range
can be established before any detector uses it. link is the first line of
`iw dev wlan0 link` ("Connected to ..." or "Not connected.").

Usage: python3 -I modeaglog.py [--capture /var/log/usbmon-wifi.log]
                              [--log /var/log/wifi-calmond/modeag.log]
                              [--poll 5] [--heartbeat 900] [--once]
--once prints the last value in the capture and exits (nothing is logged).
"""
import argparse
import os
import subprocess
import sys
import time

CAP_SHIFT = 12
CAP_MASK = 0xFF
REG_MODE_AG = 0x18


def parse_write(line):
    """One usbmon text line -> the MODE_AG value written, or None.

    A control-out submit to REG_FPGA0_XA_LSSI_PARM (0x0840) carrying an RF register
    address 0x18 in bits 20-27 (as rtl8xxxu_write_rfreg builds it):
    'tag  ts S Co:1:013:0  s 40 05 0840 0000 0004 4 = 0b048001'
    The data is printed in memory order: 0b048001 is the value 0x0180040B.
    """
    p = line.split()
    if len(p) != 13 or p[2] != 'S' or not p[3].startswith('Co:') or p[4] != 's':
        return None
    if p[5] != '40' or p[6] != '05' or int(p[7], 16) != 0x0840 or p[11] != '=':
        return None
    try:
        word = int(p[12][6:8] + p[12][4:6] + p[12][2:4] + p[12][0:2], 16)
    except ValueError:
        return None
    if (word >> 20) & 0xFF != REG_MODE_AG:
        return None
    return word & 0xFFFFF


def describe(value):
    return 'MODE_AG=0x%05X ch=%d bw=%d cap=0x%02X' % (
        value, value & 0x3FF, (value >> 10) & 3, (value >> CAP_SHIFT) & CAP_MASK)


def link_state():
    try:
        out = subprocess.run(['/usr/sbin/iw', 'dev', 'wlan0', 'link'], capture_output=True,
                             text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError) as e:
        return 'iw failed (%s)' % e
    first = (out.splitlines() or ['?'])[0]
    return 'Connected' if first.startswith('Connected') else first.strip()


class Follower:
    """Reads new lines of the capture; reopens it when it was rotated or truncated."""

    def __init__(self, path):
        self.path = path
        self.f = None
        self.inode = None
        self.pos = 0
        self.rotations = 0

    def _open(self, start):
        self.f = open(self.path, 'r', errors='replace')
        st = os.fstat(self.f.fileno())
        self.inode, self.pos = st.st_ino, st.st_size
        if start == 'end':
            self.f.seek(0, 2)
        else:
            self.pos = 0
        self.tty = False

    def read(self, start=None):
        """Yield new complete lines; `start` ('end'|'begin') is needed only for the first call."""
        if self.f is None:
            self._open(start or 'end')
        try:
            st = os.stat(self.path)
        except OSError:
            return
        if st.st_ino != self.inode or st.st_size < self.pos:
            self.f.close()
            self._open('begin')
            self.rotations += 1
            yield None                                  # signals the rotation
        while True:
            where = self.f.tell()
            line = self.f.readline()
            if not line:
                self.f.seek(where)
                return
            if not line.endswith('\n'):
                self.f.seek(where)                      # a partial line: wait for the rest
                return
            self.pos = self.f.tell()
            yield line


def run(path, log, poll, heartbeat, sleep=time.sleep, clock=time.monotonic, follower=None, link=link_state):
    """Follow the capture; returns when interrupted. `log(text)` receives the lines."""
    fol = follower or Follower(path)
    last_cap = None
    last_value = None
    lines = 0
    t_hb = clock()
    first = True

    def emit(value, why):
        log('%s %s  link=%s  %s  (%d writes seen)' % (
            time.strftime('%Y-%m-%dT%H:%M:%S%z'), describe(value), link(), why, lines))

    while True:
        for line in fol.read('end' if first else None):
            first = False
            if line is None:
                if last_value is not None:
                    emit(last_value, 'rotated %d' % fol.rotations)
                last_cap = None
                continue
            value = parse_write(line)
            if value is None:
                continue
            lines += 1
            cap = (value >> CAP_SHIFT) & CAP_MASK
            if cap != last_cap:
                last_cap = cap
                last_value = value
                emit(value, 'change' if lines > 1 else 'start')
        now = clock()
        if now - t_hb >= heartbeat:
            t_hb = now
            if last_value is not None:
                emit(last_value, 'hb')
            else:
                log('%s no MODE_AG write seen yet  link=%s' % (
                    time.strftime('%Y-%m-%dT%H:%M:%S%z'), link()))
        sleep(poll)


def main():
    ap = argparse.ArgumentParser(description='log-only time series of RF6052_REG_MODE_AG from the usbmon capture (see module docstring)')
    ap.add_argument('--capture', default='/var/log/usbmon-wifi.log')
    ap.add_argument('--log', default='/var/log/wifi-calmond/modeag.log')
    ap.add_argument('--poll', type=float, default=5.0)
    ap.add_argument('--heartbeat', type=float, default=900.0)
    ap.add_argument('--once', action='store_true', help='print the last value in the capture and exit')
    a = ap.parse_args()
    if a.once:
        last = n = None
        with open(a.capture, 'r', errors='replace') as f:
            for line in f:
                v = parse_write(line)
                if v is not None:
                    last, n = v, (n or 0) + 1
        print('%s: %s' % (a.capture, 'no MODE_AG write in the file' if last is None else
                          'last of %d writes: %s' % (n, describe(last))))
        return 0
    try:
        f = open(a.log, 'a', buffering=1)
    except OSError as e:
        sys.exit('error: cannot open the log %s (%s)' % (a.log, e))
    with f:
        def log(text):
            f.write(text + '\n')
            print(text)
            sys.stdout.flush()
        log('%s modeaglog start pid=%d capture=%s (log-only, never touches the stick)' % (
            time.strftime('%Y-%m-%dT%H:%M:%S%z'), os.getpid(), a.capture))
        try:
            run(a.capture, log, a.poll, a.heartbeat)
        except KeyboardInterrupt:
            log('%s modeaglog stopped' % time.strftime('%Y-%m-%dT%H:%M:%S%z'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
