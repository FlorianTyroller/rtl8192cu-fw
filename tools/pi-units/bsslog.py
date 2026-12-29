#!/usr/bin/env python3
"""bsslog.py - log the signal of every BSS in NetworkManager's scan cache (read-only).

Why: the signal the stick receives from its access point stepped between about -34 dBm and
-50 dBm several times from Dec 24 to Dec 26 (wedge.md, "Dec 25" and "Dec 26", daily run), at
an unchanged beacon rate. Whether that was the access point's transmit power, the path or the
stick's receiver is not known. The other BSSes in the same scans are the comparison: if their
signals step at the same seconds, it is the receiver; if they do not, the access point or the
path. That needs their values from strong and from weak periods, hence this log.

Every INTERVAL seconds the logger reads LastScan (a property of the wireless device on D-Bus:
when the last scan finished, CLOCK_BOOTTIME milliseconds) and the cache itself with
`nmcli device wifi list --rescan no`: the cache only, no scan is asked for. One line is appended
to /var/log/wifi-calmond/bss.log whenever LastScan changed (so one line per scan, about every
five minutes) and every HEARTBEAT seconds otherwise. A BSS is named by the first six hex digits
of the SHA-256 of a secret and its address in lower case: a label that stays the same on this
Pi, not the address. The secret (16 random bytes, made at the first run) is kept in SALT_FILE,
readable by root only, and stays on the Pi. Until 2026-12-29 the label was the hash of the bare
address: who guesses the first bytes of an address could reverse such a label by trying all
combinations (weekly audit of Dec 27), so the labels are salted since then and differ from the
ones in the log before that day. A line "logger start" marks every start of the logger.
Each line: time, the age of the scan, the connected station's signal (iw: the driver's value),
the number of BSSes, then label, "*" when connected to it, the channel and NM's signal in
percent (0-100). The logger never opens the USB device and writes no register.

Usage (as root): python3 -I bsslog.py [--log PATH] [--once]     (for a test: --log /tmp/x --once)
"""
import hashlib
import os
import secrets
import subprocess
import sys
import time

LOG = '/var/log/wifi-calmond/bss.log'
SALT_FILE = '/etc/wifi-bsslog.salt'
INTERVAL = 60
HEARTBEAT = 1800
ERROR_EVERY = 600
NM = 'org.freedesktop.NetworkManager'


def salt():
    """The secret of the labels: read from SALT_FILE, or made there at the first run (root only)."""
    try:
        with open(SALT_FILE) as f:
            s = f.read().strip()
        if len(s) >= 32:
            return s
    except OSError:
        pass
    s = secrets.token_hex(16)
    fd = os.open(SALT_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(s + '\n')
    os.chmod(SALT_FILE, 0o600)
    return s


def run(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
    except (subprocess.TimeoutExpired, OSError) as e:
        return None, str(e)[:100]
    if out.returncode != 0:
        return None, out.stderr.strip()[:100]
    return out.stdout, ''


def last_scan():
    out, err = run(['nmcli', '-g', 'GENERAL.DBUS-PATH', 'device', 'show', 'wlan0'])
    if out is None:
        return None, 'dbus path: ' + err
    path = out.strip().splitlines()[0].strip() if out.strip() else ''
    if not path.startswith('/'):
        return None, 'no dbus path of wlan0'
    out, err = run(['busctl', 'get-property', NM, path, NM + '.Device.Wireless', 'LastScan'])
    if out is None:
        return None, 'LastScan: ' + err
    try:
        return int(out.split()[1]), ''
    except (ValueError, IndexError):
        return None, 'LastScan: unexpected answer'


def table(secret):
    # BSSID is six fields separated by colons, each printed with a backslash before the colon that
    # separates it from the next ("aa\:bb\:..."); then IN-USE, CHAN and SIGNAL follow. The backslashes
    # go before the hash, so the label is the hash of the secret and the plain address.
    out, err = run(['nmcli', '-t', '-f', 'BSSID,IN-USE,CHAN,SIGNAL', 'device', 'wifi', 'list',
                    '--rescan', 'no'])
    if out is None:
        return None, 'scan cache: ' + err
    rows = []
    for line in out.splitlines():
        p = [x.rstrip('\\') for x in line.split(':')]
        if len(p) < 9:
            continue
        label = hashlib.sha256((secret + ':' + ':'.join(p[:6]).lower()).encode()).hexdigest()[:6]
        rows.append('%s%s%s=%s' % (label, '*' if p[6].strip() == '*' else '-', p[7].strip(), p[8].strip()))
    return rows, ''


def station_signal():
    out, err = run(['iw', 'dev', 'wlan0', 'link'])
    if out is None:
        return 'sig=?'
    for line in out.splitlines():
        if 'signal:' in line:
            for word in line.replace('dBm', ' ').split():
                if word.lstrip('-').isdigit():
                    return 'sig=' + word
    return 'sig=none'


def main():
    log, once = LOG, False
    args = sys.argv[1:]
    while args:
        if args[0] == '--log' and len(args) > 1:
            log, args = args[1], args[2:]
        elif args[0] == '--once':
            once, args = True, args[1:]
        else:
            sys.exit('usage: bsslog.py [--log PATH] [--once]')
    secret = salt()
    if not once:
        with open(log, 'a') as f:
            f.write('%s logger start (salted labels since 2026-12-29)\n' % time.strftime('%Y-%m-%dT%H:%M:%S%z'))
    written_scan, written_at, error_at = None, 0.0, 0.0
    while True:
        now = time.time()
        stamp, err1 = last_scan()
        rows, err2 = table(secret)
        if stamp is None or rows is None:
            if now - error_at >= ERROR_EVERY or once:
                with open(log, 'a') as f:
                    f.write('%s error %s %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S%z'), err1, err2))
                error_at = now
        else:
            age = int(time.clock_gettime(time.CLOCK_BOOTTIME) - stamp / 1000.0)
            if stamp != written_scan or now - written_at >= HEARTBEAT or once:
                with open(log, 'a') as f:
                    f.write('%s scan_age=%ds %s n=%d %s\n' % (
                        time.strftime('%Y-%m-%dT%H:%M:%S%z'), age, station_signal(), len(rows),
                        ' '.join(rows)))
                written_scan, written_at = stamp, now
        if once:
            break
        time.sleep(INTERVAL)


if __name__ == '__main__':
    main()
