#!/usr/bin/env python3
"""Offline test for tools/snifferd.py (loopback only). Run: python3 -I test_snifferd.py"""
import os
import socket
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snifferd as S  # noqa: E402


def test_handle_writes_one_line_per_datagram():
    d = tempfile.mkdtemp(prefix='snifferd-test-')
    now = time.time()
    p1 = S.handle(b'H sniffer starting, build Nov 30 2026', ('127.0.0.1', 40000), d, 'sniffer', None, now)
    p2 = S.handle(b'S 1234 ch=11 mgmt=10 dropped=0', ('127.0.0.1', 40000), d, 'sniffer', p1, now)
    p3 = S.handle(b'F 1300 mgmt sub=4 len=128\r\nnot a second line', ('fe80::1', 40001, 0, 0), d, 'sniffer', p2, now)
    assert p1 == p2 == p3 and os.path.basename(p1).startswith('sniffer-') and p1.endswith('.log'), p1
    files = os.listdir(d)
    assert files == [os.path.basename(p1)], files
    lines = open(p1).read().splitlines()
    assert len(lines) == 3, lines
    stamp = time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(now))
    assert lines[0] == '%s %d 127.0.0.1 H sniffer starting, build Nov 30 2026' % (stamp, int(now)), lines[0]
    assert lines[1].endswith('127.0.0.1 S 1234 ch=11 mgmt=10 dropped=0'), lines[1]
    assert lines[2].endswith('fe80::1 F 1300 mgmt sub=4 len=128 not a second line'), lines[2]


def test_day_file_changes_with_the_date():
    d = tempfile.mkdtemp(prefix='snifferd-test-')
    t0 = time.mktime((2026, 11, 30, 23, 59, 59, 0, 0, -1))
    a = S.handle(b'x', ('127.0.0.1', 1), d, 's', None, t0)
    b = S.handle(b'y', ('127.0.0.1', 1), d, 's', a, t0 + 2)
    assert a.endswith('s-20261130.log') and b.endswith('s-20261201.log'), (a, b)
    assert open(a).read().count('\n') == 1 and open(b).read().count('\n') == 1


def test_serve_loop():
    d = tempfile.mkdtemp(prefix='snifferd-test-')
    collector = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    collector.bind(('127.0.0.1', 0))
    collector.settimeout(3)
    port = collector.getsockname()[1]
    for text in (b'one', b'two', b'three'):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.sendto(text, ('127.0.0.1', port))
        s.close()
    done = threading.Event()

    def run():
        for _ in range(3):
            data, addr = collector.recvfrom(4096)
            S.handle(data, addr, d, 'sniffer', None)
        done.set()

    threading.Thread(target=run, daemon=True).start()
    assert done.wait(3), 'three datagrams were not received'
    (name,) = os.listdir(d)
    lines = open(os.path.join(d, name)).read().splitlines()
    assert [l.split(' ', 3)[3] for l in lines] == ['one', 'two', 'three'], lines


if __name__ == '__main__':
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('snifferd: %d tests ok' % n)
