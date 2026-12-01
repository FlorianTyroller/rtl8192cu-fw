#!/usr/bin/env python3
"""Offline tests for readprobe.py (no USB device is opened; Dev is replaced by a fake).
Run: python3 -I test_readprobe.py
"""
import ctypes
import errno
import os
import struct
import sys
import tempfile
import time
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readprobe as P    # noqa: E402

PTR = ctypes.sizeof(ctypes.c_void_p)


def field(r, fmt, f):
    return struct.unpack_from(fmt, bytes(r.urb), f.offset)[0]


def word(v, length):
    return v.to_bytes(length, 'little')


class CodesTest(unittest.TestCase):
    def test_ioctl_numbers(self):
        """44-byte URB struct with 4-byte pointers (32-bit ARM), 56 with 8 (64-bit)."""
        base = 0x55 << 8
        self.assertEqual(P.ioctl_codes(44, 4), ((2 << 30) | (44 << 16) | base | 10, (1 << 30) | (4 << 16) | base | 12,
                                                (1 << 30) | (4 << 16) | base | 13, base | 11))
        self.assertEqual(P.ioctl_codes(56, 8)[0], (2 << 30) | (56 << 16) | base | 10)
        self.assertEqual(P.ioctl_codes(), P.ioctl_codes(ctypes.sizeof(P.Urb), PTR))
        self.assertIn(ctypes.sizeof(P.Urb), (44, 56))

    def test_urb_layout(self):
        u = P.Urb
        self.assertEqual((u.type.offset, u.endpoint.offset, u.status.offset, u.flags.offset), (0, 1, 4, 8))
        self.assertEqual(u.buffer.offset, (12 + PTR - 1) // PTR * PTR)    # after status and flags, pointer-aligned
        self.assertEqual(u.buffer_length.offset, u.buffer.offset + PTR)
        self.assertEqual([u.actual_length.offset, u.start_frame.offset, u.number_of_packets.offset, u.error_count.offset],
                         [u.buffer_length.offset + 4 * i for i in (1, 2, 3, 4)])
        self.assertEqual(u.signr.offset, u.buffer_length.offset + 20)
        self.assertEqual(u.usercontext.offset, ctypes.sizeof(u) - PTR)


class ReqTest(unittest.TestCase):
    def test_setup(self):
        r = P.Req(7)
        r.setup(0x01CC, 1)
        self.assertEqual(r.buf.raw[:8], bytes([0xC0, 0x05, 0xCC, 0x01, 0x00, 0x00, 0x01, 0x00]))
        self.assertEqual((bytes(r.urb)[P.Urb.type.offset], bytes(r.urb)[P.Urb.endpoint.offset]), (P.URB_TYPE_CONTROL, 0))
        self.assertEqual(field(r, 'i', P.Urb.buffer_length), 9)
        self.assertEqual(field(r, 'P', P.Urb.buffer), ctypes.addressof(r.buf))
        self.assertEqual(field(r, 'P', P.Urb.usercontext), 7)
        self.assertEqual(len(r.urb), ctypes.sizeof(P.Urb))
        self.assertIsNone(r.value())                             # nothing received yet
        addr = r.addr
        r.setup(0x0884, 4)                                       # submitted again: the URB keeps its address
        self.assertEqual((r.addr, field(r, 'i', P.Urb.buffer_length), r.status, r.actual_length), (addr, 12, 0, 0))

    def test_shared_buffer(self):
        a, b = P.Req(1), P.Req(2)
        a.setup(0x0900, 4)
        b.setup(0x0884, 4, buf=a.buf)
        self.assertIs(b.buf, a.buf)
        self.assertEqual(b.buf.raw[:8], bytes([0xC0, 0x05, 0x84, 0x08, 0x00, 0x00, 0x04, 0x00]))
        self.assertEqual(field(b, 'P', P.Urb.buffer), ctypes.addressof(a.buf))

    def test_value(self):
        r = P.Req(9)
        r.setup(0x0884, 4)
        r.complete(word(0x4D5, 4))
        self.assertEqual((r.status, r.actual_length, r.value()), (0, 4, word(0x4D5, 4)))
        r.complete(word(0x4D5, 3))                                # short
        self.assertIsNone(r.value())
        r.complete(b'', status=-32)                               # stalled
        self.assertEqual((r.status, r.actual_length), (-32, 0))
        self.assertIsNone(r.value())
        r.complete(word(0x4D5, 4))
        r.err = errno.ETIME
        self.assertIsNone(r.value())


class FakeDev(P.Dev):
    """Dev's logic with canned answers: submit(), wait() and the identifier bookkeeping are the real ones."""

    def __init__(self, inflight=False, wrong_every=0):
        _, self.reap_code, self.reap_nd_code, _ = P.ioctl_codes()
        self.ra, self.rb, self.rs = P.Req(1), P.Req(2), P.Req(3)
        self.pending, self.by_addr = {}, {}
        self.inflight = inflight                    # only the non-blocking reap reports nothing
        self.n = 0
        self.wrong_every = wrong_every

    def _canned(self, r):
        reg, length = r.reg, r.length
        if reg == 0x0884 and length == 4:
            self.n += 1
            v = 0xBF4000 if self.wrong_every and self.n % self.wrong_every == 0 else 0x4D5
        elif length == 4:
            v = 0x65 if reg == 0x0820 else 0
        else:
            v = 0x31 if reg == 0x0522 else 0
        r.complete(word(v, length))

    def _reap(self, code):
        if code == self.reap_nd_code and self.inflight:
            return None
        if not self.pending:
            return None
        k = next(iter(self.pending))
        r = self.pending.pop(k)
        self.by_addr.pop(r.addr, None)
        return r

    def submit(self, r):
        self._canned(r)
        self.pending[r.key] = r
        self.by_addr[r.addr] = r
        return r


class PairTest(unittest.TestCase):
    def test_wait_then_victim_reuses_the_buffer(self):
        dev = FakeDev()
        a, b, queued = P.pair(dev, (0x01CC, 1), 0x0884, P.WAIT, True)
        self.assertEqual((a is dev.ra, b is dev.rs, queued), (True, True, False))
        self.assertIs(b.buf, a.buf)                                     # as the driver uses one buffer
        self.assertEqual((a.val, b.val), (b'\x00', word(0x4D5, 4)))     # a.val was taken before b reused the buffer
        self.assertFalse(dev.pending or dev.by_addr)

    def test_queued_keeps_its_own_buffer(self):
        dev = FakeDev()
        a, b, queued = P.pair(dev, (0x01CC, 1), 0x0884, P.QUEUED, True)
        self.assertEqual((b is dev.rb, queued), (True, True))
        self.assertIsNot(b.buf, a.buf)
        self.assertFalse(dev.pending or dev.by_addr)
        self.assertEqual((a.val, b.val), (b'\x00', word(0x4D5, 4)))

    def test_timed(self):
        """A number of microseconds after the predecessor's submission: through by then (its buffer
        is reused) or not (the victim is queued behind it with its own)."""
        dev = FakeDev()
        a, b, queued = P.pair(dev, (0x01CC, 1), 0x0884, 250, True)
        self.assertEqual((b is dev.rs, queued, b.buf is a.buf), (True, False, True))
        dev = FakeDev(inflight=True)
        a, b, queued = P.pair(dev, (0x01CC, 1), 0x0884, 250, True)
        self.assertEqual((b is dev.rb, queued, b.buf is a.buf), (True, True, False))
        self.assertFalse(dev.pending or dev.by_addr)
        self.assertEqual((a.val, b.val), (b'\x00', word(0x4D5, 4)))

    def test_without_predecessor_and_separate_buffers(self):
        a, b, queued = P.pair(FakeDev(), None, 0x0820, P.WAIT, True)
        self.assertEqual((a, queued, b.val), (None, False, word(0x65, 4)))
        a, b, queued = P.pair(FakeDev(), (0x0522, 1), 0x0820, 250, False)
        self.assertEqual((b.buf is not a.buf, queued, a.val, b.val), (True, False, b'\x31', word(0x65, 4)))

    def test_read(self):
        self.assertEqual(FakeDev().read(0x0884, 4), word(0x4D5, 4))
        self.assertEqual(FakeDev(inflight=True).read(0x0884, 4), word(0x4D5, 4))   # the blocking wait does not poll


class GateTest(unittest.TestCase):
    LINE_W = 'c41be600 2048354567 S Co:1:013:0 s 40 05 0e08 0000 0004 4 = 2a289003'
    LINE_W2 = 'c41be600 2048352842 S Co:1:013:0 s 40 05 0840 0000 0004 4 = 0b048001'
    LINE_BOX = 'c41be580 2112807289 S Co:1:013:0 s 40 05 01d0 0000 0004 4 = 0500003d'
    LINE_R = 'c41be780 2110954224 S Ci:1:013:0 s c0 05 0e08 0000 0004 4 <'
    LINE_START = 'c40dc240 1990536685 S Ci:1:013:0 s c0 05 0550 0000 0001 1 <'

    def test_feed(self):
        self.assertEqual(P.SCAN_FIRST_REG, 0x0550)
        self.assertTrue(all(isinstance(s, str) for s in P.SCAN_SIGNS))   # the capture is read as text
        g = P.CaptureTail()
        self.assertFalse(g.busy())
        g.feed([self.LINE_R, self.LINE_BOX, None, 'x'])
        self.assertEqual((g.n_starts, g.scan_start, g.last), (0, None, None))
        g.feed([self.LINE_START])
        self.assertEqual((g.n_starts, g.last), (1, None))
        g.feed([self.LINE_W])
        self.assertLess(time.monotonic() - g.last, 0.1)
        self.assertTrue(g.busy())
        g.feed([self.LINE_W2])
        self.assertEqual(g.n_starts, 1)

    def test_window(self):
        g, now = P.CaptureTail(), time.monotonic()
        self.assertFalse(g.window_open(3.0, 100.0, now))                # nothing seen
        g.scan_start, g.last = now - 20.0, now - 10.0
        self.assertTrue(g.window_open(3.0, 100.0, now))                 # the quiet stretch after the scan
        self.assertFalse(g.window_open(3.0, 15.0, now))                 # the stretch is over
        g.last = now - 1.0
        self.assertFalse(g.window_open(3.0, 100.0, now))                # inside the settle time
        g.scan_start, g.last = now - 4.0, now - 5.0
        self.assertFalse(g.window_open(3.0, 100.0, now))                # the second scan may still come
        g.scan_start, g.last = now - 20.0, None
        self.assertFalse(g.window_open(3.0, 100.0, now))                # no write was ever seen
        self.assertFalse(g.busy(now))
        g.last = now
        self.assertTrue(g.busy(now))                                   # a write just now
        self.assertFalse(g.busy(now + 0.021))

    def test_signatures_match_capture_format(self):
        for reg in (0x0550, 0x0608, 0x0E08, 0x086C, 0x0838, 0x0603, 0x0800, 0x0900, 0x0884, 0x0824, 0x0840):
            line = 'c41be600 2048354567 S Co:1:013:0 s 40 05 %04x 0000 0004 4 = 2a289003' % reg
            g = P.CaptureTail()
            g.feed([line])
            self.assertLess(time.monotonic() - g.last, 0.1, '0x%04x' % reg)
        g = P.CaptureTail()
        g.feed([self.LINE_BOX, self.LINE_R])
        self.assertIsNone(g.last)                                        # the mailbox write and reads do not count

    def test_check_reads_new_lines_and_survives_a_rotation(self):
        with tempfile.TemporaryDirectory() as d:
            fn = os.path.join(d, 'usbmon-wifi.log')
            with open(fn, 'w') as f:
                f.write(self.LINE_R + '\n')                 # written before the first check: not seen
            g = P.CaptureTail(fn)
            g.check()
            self.assertIsNone(g.last)
            with open(fn, 'a') as f:                        # a partial line waits for its end
                f.write(self.LINE_W[:-4])
            g.check()
            self.assertIsNone(g.last)
            with open(fn, 'a') as f:
                f.write(self.LINE_W[-4:] + '\n' + self.LINE_START + '\n')
            g.check()
            self.assertIsNotNone(g.last)
            self.assertEqual(g.n_starts, 1)
            before = g.n_starts
            with open(fn, 'w') as f:                        # logrotate copytruncate: the file starts over
                f.write('')
            g.check()
            with open(fn, 'a') as f:
                f.write(self.LINE_START + '\n')
            g.check()
            self.assertEqual(g.n_starts, before + 1)        # the new file is read from its start


def open_window(window=100.0):
    g = P.CaptureTail()
    now = time.monotonic()
    g.scan_start, g.last = now - 20.0, now - 10.0
    return g


class VariantTest(unittest.TestCase):
    def test_counts(self):
        got = []
        done, wrong, queued, aborted, open_ = P.run_variant(FakeDev(wrong_every=50), open_window(), (0x01CC, 1), 0x0884,
                                                             0x4D5, 0, True, 250, 5, 3.0, 100.0, got.append)
        self.assertEqual((done, queued, aborted, open_), (250, 0, 0, True))
        self.assertEqual(wrong, ['0x00BF4000'] * 5)
        self.assertEqual(sum(1 for ln in got if ln.startswith('wrong')), 5)
        done, wrong, queued, aborted, open_ = P.run_variant(FakeDev(), open_window(), None, 0x0820, 0x65, 0, True,
                                                            100, 5, 3.0, 100.0, got.append)
        self.assertEqual((done, wrong, queued, aborted, open_), (100, [], 0, 0, True))
        done, wrong, queued, aborted, open_ = P.run_variant(FakeDev(), open_window(), (0x0522, 1), 0x0820, 0x65, P.QUEUED,
                                                            True, 100, 5, 3.0, 100.0, got.append)
        self.assertEqual((done, queued, aborted, open_), (100, 100, 0, True))
        self.assertEqual(sum(1 for ln in got if ln.startswith('wrong')), 5)

    def test_gate_shut_or_closing(self):
        got = []
        g = P.CaptureTail()                               # nothing seen: no window
        self.assertEqual(P.run_variant(FakeDev(), g, None, 0x0820, 0x65, 0, True, 10, 5, 3.0, 100.0, got.append),
                         (0, [], 0, 0, False))
        g = P.CaptureTail()
        g.scan_start = time.monotonic() - 200.0           # the stretch is over
        g.last = time.monotonic() - 150.0
        self.assertEqual(P.run_variant(FakeDev(), g, None, 0x0820, 0x65, 0, True, 10, 5, 3.0, 100.0, got.append),
                         (0, [], 0, 0, False))
        g = open_window()
        real_pair = P.pair

        def pair_then_scan(dev, pred, victim, delay, same_buffer):
            g.feed([GateTest.LINE_W])                    # a channel change begins during the pair
            return real_pair(dev, pred, victim, delay, same_buffer)

        P.pair = pair_then_scan
        try:
            self.assertEqual(P.run_variant(FakeDev(), g, None, 0x0820, 0x65, 0, True, 10, 5, 3.0, 100.0, got.append),
                             (0, [], 0, 1, False))
        finally:
            P.pair = real_pair


class HelperTest(unittest.TestCase):
    """run_variant_helper(): counts from the compiled helper's lines."""

    def test_counts_from_the_helper(self):
        with tempfile.TemporaryDirectory() as d:
            helper = os.path.join(d, 'readprobe')
            calls = []

            def fake(cmd):
                calls.append(cmd)
                return types.SimpleNamespace(
                    stdout='wrong i=3 got=0x00BF4000 expected=0x000004d5 pred=yes mode=t300\n'
                           'readprobe pred=01cc:1 mode=t300 victim=0884 pairs=300 wrong=1 aborted=0 queued=0 '
                           'pred-not-ok=0 rc=0\n',
                    stderr='', returncode=0)

            real = P.subprocess.run
            P.subprocess.run = lambda cmd, **kw: fake(cmd)
            try:
                got = []
                done, wrong, queued, aborted, open_ = P.run_variant_helper(
                    helper, '/dev/x', '/nonexistent', open_window(), (0x01CC, 1), 0x0884, 0x4D5, 300, True,
                    600, 5, 3.0, 100.0, 300, got.append)
            finally:
                P.subprocess.run = real
            self.assertEqual((done, len(wrong), queued, aborted, open_), (600, 2, 0, 0, True))
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0][calls[0].index('--mode') + 1], 't300')
            self.assertEqual(calls[0][calls[0].index('--pred') + 1], '01cc:1')
            self.assertNotIn('--separate-buffers', calls[0])
            self.assertEqual(calls[0][calls[0].index('--expect') + 1], '0x4d5')
            self.assertEqual(sum(1 for ln in got if ln.startswith('helper wrong')), 2)
            P.subprocess.run = lambda cmd, **kw: fake(cmd)
            try:
                P.run_variant_helper(helper, '/dev/x', '/nonexistent', open_window(), None, 0x0820, 0x65, P.WAIT,
                                     False, 10, 5, 3.0, 100.0, 300, lambda t: None)
                P.run_variant_helper(helper, '/dev/x', '/nonexistent', open_window(), (0x0522, 1), 0x0820, 0x65, P.QUEUED,
                                     False, 10, 5, 3.0, 100.0, 300, lambda t: None)
            finally:
                P.subprocess.run = real
            self.assertEqual(calls[-2][calls[-2].index('--mode') + 1], 'w')
            self.assertEqual(calls[-2][calls[-2].index('--pred') + 1], 'none')
            self.assertEqual(calls[-1][calls[-1].index('--mode') + 1], 'q')
            self.assertIn('--separate-buffers', calls[-1])


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]] + sys.argv[1:])
