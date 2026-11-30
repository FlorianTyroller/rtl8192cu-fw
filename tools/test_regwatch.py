#!/usr/bin/env python3
"""Offline tests for tools/regwatch.py (no hardware). Run: python3 -I test_regwatch.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regwatch as W  # noqa: E402

REGS = [(0x0884, 4), (0x001D, 1)]


class FakeStick(object):
    """Returns scripted samples; raises OSError for a sample that is an OSError."""

    def __init__(self, script):
        self.script = list(script)
        self.opens = 0
        self.closes = 0

    def open(self):
        self.opens += 1

    def close(self):
        self.closes += 1

    def sample(self, regs):
        """Next scripted sample; the last one repeats once the script is used up."""
        s = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if isinstance(s, OSError):
            raise s
        return s


def run(script, seconds, heartbeat=600, reopen_after=1000, interval=1.0):
    stick = FakeStick(script)
    lines = []
    now = [0.0]

    def clock():
        return now[0]

    def sleep(s):
        now[0] += s

    # the loop ends when `seconds` of clock time have passed; every sample costs `interval`
    W.watch(stick, REGS, lines.append, seconds, interval, heartbeat, reopen_after, clock=clock, sleep=sleep)
    return stick, lines


def test_one_line_per_change():
    stick, lines = run([[0x4D5, 0x31]] * 3 + [[0x400, 0x31]] * 2 + [[0x400, 0x21], [0x4D5, 0x21]], 8)
    assert len(lines) == 4, lines
    assert lines[0].endswith('0884=000004D5  001D=31'), lines[0]
    assert lines[1].endswith('0884=00000400  001D=31'), lines[1]
    assert lines[2].endswith('0884=00000400  001D=21'), lines[2]
    assert lines[3].endswith('0884=000004D5  001D=21'), lines[3]
    assert all(l[:4].isdigit() and 'T' in l[10:11] for l in lines), lines[0]   # ISO date in every line


def test_heartbeat_when_nothing_changes():
    stick, lines = run([[0x4D5, 0x31]] * 10, 10, heartbeat=4)
    # lines at t=0, 4, 8 (heartbeat) -> 3 lines for 10 identical samples
    assert len(lines) == 3, lines


def test_failed_read_is_logged_and_followed_by_a_new_line():
    err = OSError('register 0x0884: short read (0 of 4 bytes)')
    stick, lines = run([[0x4D5, 0x31], [0x4D5, 0x31], err, err, [0x4D5, 0x31], [0x4D5, 0x31]], 8)
    assert sum('READ FAILED' in l for l in lines) == 2, lines
    assert sum('0884=' in l for l in lines) == 2, lines       # before and after the gap
    assert stick.closes >= 2, stick.closes                     # the handle is dropped after a failure


def test_periodic_reopen():
    script = [[0x4D5, 0x31]] * 10
    stick, lines = run(script, 10, reopen_after=3)
    assert stick.opens >= 3, stick.opens
    assert len(lines) == 1, lines                              # reopening does not count as a change


def test_default_registers_and_parsing():
    regs = W.parse_regs(W.DEFAULT_REGS)
    assert regs[:2] == [(0x0884, 4), (0x0E08, 4)] and (0x001D, 1) in regs, regs
    assert W.parse_regs(['0522', '0608:4']) == [(0x0522, 1), (0x0608, 4)]
    for bad in (['1000'], ['0884:3'], ['zz'], ['0884:8']):
        try:
            W.parse_regs(bad)
        except ValueError:
            continue
        raise AssertionError('%r should be refused' % bad)


def test_stick_reopens_after_failed_read():
    class Fd(object):
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    opened = []
    script = [b'\xd5\x04\x00\x00', OSError(5, 'input/output error'), b'\x00\x04\x00\x00']
    import regread
    real = regread.ctrl_read

    def fake(fd, addr, width, timeout_ms=3000):
        s = script.pop(0)
        if isinstance(s, OSError):
            raise s
        return s

    regread.ctrl_read = fake
    paths = []

    def opener(path):
        paths.append(path)
        fd = Fd()
        opened.append(fd)
        return fd

    try:
        stick = W.Stick(open_device=opener,
                        find_device=lambda v, p: ('/dev/bus/usb/001/013', '7392', '7811'))
        assert stick.sample([(0x0884, 4)]) == [0x4D5]
        assert len(opened) == 1 and stick.fd is not None
        try:
            stick.sample([(0x0884, 4)])
            raise AssertionError('should have raised')
        except OSError:
            pass
        assert stick.fd is None and opened[0].closed is True            # the stale handle is closed
        assert stick.sample([(0x0884, 4)]) == [0x400]                    # reopened transparently
        assert len(opened) == 2 and paths == ['/dev/bus/usb/001/013'] * 2
    finally:
        regread.ctrl_read = real


if __name__ == '__main__':
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('regwatch: %d tests ok' % n)
