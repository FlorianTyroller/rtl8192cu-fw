#!/usr/bin/env python3
"""snifferd.py - collect the ESP32 sniffer's UDP lines into a log with receive times.

The sniffer (tools/esp32-sniffer) sends each log line as one UDP datagram.
This writes one line per datagram: local time, epoch, sender address, then the
line as sent. One file per day in --dir (<name>-YYYYMMDD.log); nothing is
deleted here, so the disk use is the sniffer's rate (a few lines a second at
most) — rotate or archive the directory by hand or by another job.

On the Pi it runs as its own systemd unit named wifi-snifferd — not wedge-*:
the hourly check on homesever does nothing while a wedge-* unit is active.
Stdlib only.

Usage: python3 -I snifferd.py [--bind 0.0.0.0] [--port 5511] [--dir /var/log/wifi-sniffer] [--name sniffer]
"""
import argparse
import os
import socket
import sys
import time


def handle(data, sender, directory, name, current, now=None):
    """Append one datagram's text; returns the path of the day's file.

    `current` is the path announced last, so that a new file is announced once.
    Embedded line breaks are replaced by spaces: one datagram, one line.
    """
    now = time.time() if now is None else now
    path = os.path.join(directory, '%s-%s.log' % (name, time.strftime('%Y%m%d', time.localtime(now))))
    if path != current:
        print('%s writing %s' % (time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(now)), path), flush=True)
    line = data.decode('utf-8', 'replace').replace('\r', '').replace('\n', ' ')
    try:
        with open(path, 'a') as f:
            f.write('%s %d %s %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(now)), int(now),
                                       sender[0], line))
    except OSError as e:
        print('cannot write %s: %s' % (path, e), file=sys.stderr, flush=True)
    return path


def serve(sock, directory, name):
    """Append every datagram to <directory>/<name>-<day>.log; never returns."""
    current = None
    while True:
        data, addr = sock.recvfrom(4096)
        current = handle(data, addr, directory, name, current)


def main(argv=None):
    ap = argparse.ArgumentParser(description='collect the ESP32 sniffer\'s UDP lines (see module docstring)')
    ap.add_argument('--bind', default='0.0.0.0')
    ap.add_argument('--port', type=int, default=5511)
    ap.add_argument('--dir', default='/var/log/wifi-sniffer')
    ap.add_argument('--name', default='sniffer')
    a = ap.parse_args(argv)
    try:
        os.makedirs(a.dir, exist_ok=True)
    except OSError as e:
        sys.exit('cannot create %s: %s' % (a.dir, e))
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.bind((a.bind, a.port))
    except OSError as e:
        sys.exit('cannot bind %s:%d: %s' % (a.bind, a.port, e))
    print('%s listening on %s:%d, writing %s/%s-<day>.log' % (
        time.strftime('%Y-%m-%dT%H:%M:%S'), a.bind, a.port, a.dir, a.name), flush=True)
    try:
        serve(s, a.dir, a.name)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
