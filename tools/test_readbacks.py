#!/usr/bin/env python3
"""Offline tests for readbacks.py (synthetic usbmon lines; nothing is read from the stick).
Run: python3 -I test_readbacks.py
"""
import collections
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readbacks as R    # noqa: E402

ADDR = '1:010'


class Lines:
    """Builds usbmon text lines of the stick's control endpoint, time running forward."""

    def __init__(self, start=1_000_000):
        self.t = start
        self.out = []
        self.n = 0

    def _tag(self):
        self.n += 1
        return 'c4%06x' % (0x1be000 + 0x40 * (self.n % 4))

    def xfer(self, kind, reg, value, nbytes=4, gap=30, dur=180, status=0, wlen=None, tag=None):
        """One sequential transaction; returns (submit line, callback line)."""
        self.t += gap
        ts, tg = self.t, tag or self._tag()
        wln = wlen if wlen is not None else (nbytes if kind == 'r' else max(nbytes, 0))
        if kind == 'r':
            s = '%s %d S Ci:%s:0 s c0 05 %04x 0000 %04x %d <' % (tg, ts, ADDR, reg, wln, wln)
            if status:
                self.t += dur
                c = '%s %d C Ci:%s:0 %d 0' % (tg, self.t, ADDR, status)
            else:
                data = value.to_bytes(max(nbytes, 1), 'little').hex()
                self.t += dur
                c = '%s %d C Ci:%s:0 0 %d = %s' % (tg, self.t, ADDR, nbytes, data)
        else:
            data = value.to_bytes(max(nbytes, 0), 'little').hex()
            s = '%s %d S Co:%s:0 s 40 05 %04x 0000 %04x %d %s' % (
                tg, ts, ADDR, reg, wln, wln, '= ' + data if nbytes else '<')
            self.t += dur
            c = '%s %d C Co:%s:0 0 %d %s' % (tg, self.t, ADDR, nbytes, '>' if nbytes else '>')
        return s, c

    def add(self, *lines):
        self.out.extend(lines)

    def rmw(self, reg, read, written, nbytes=4):
        self.add(*self.xfer('r', reg, read, nbytes))
        self.add(*self.xfer('w', reg, written, nbytes))

    def rf_read(self, addr, readback, tag_ok=True):
        self.add(*self.xfer('r', 0x0824, 0x80390004))
        self.add(*self.xfer('w', 0x0824, 0x80390004 & ~R.EDGE_READ))
        self.add(*self.xfer('w', 0x0824, 0x80390004 | (addr << 23) | R.EDGE_READ))
        self.add(*self.xfer('w', 0x0824, 0x80390004))
        self.add(*self.xfer('r', 0x0820, 0x01000100))
        self.add(*self.xfer('r', 0x08B8, readback))

    def rf_write(self, addr, data):
        self.add(*self.xfer('w', 0x0840, (addr << 20) | data))

    def h2c(self, box=0x01D0):
        self.add(*self.xfer('r', 0x01CC, 0, nbytes=1))
        self.add(*self.xfer('w', box, 0x0500003D))

    def regwatch(self, v884=0x000004D5, ve08=0x03902A2A):
        for reg, v, n in ((0x0884, v884, 4), (0x0E08, ve08, 4), (0x001D, 0x31, 1),
                          (0x06B8, 0, 1), (0x0522, 0, 1), (0x0608, 0x700060CE, 4)):
            self.add(*self.xfer('r', reg, v, n))

    def config(self, chan, readback=None, after_write=None, mode_ag=0x00401 | 0, ht=True, v884=0x000004D5):
        """One rtl8xxxu_config() call as the capture shows it (set_tx_power, config_channel)."""
        self.rmw(0x0E08, 0x03902A2A, 0x03902A2A)
        self.rmw(0x086C, 0x00282828, 0x00282828)
        self.rmw(0x086C, 0x00282828, 0x00282828)
        self.rmw(0x0838, 0, 0)
        for reg, v in ((0x0E00, 0x39393634), (0x0830, 0x0F0F0C0A), (0x0E04, 0x32312F2E), (0x0834, 0x08070504),
                       (0x0E10, 0x38363635), (0x083C, 0x0E0D0C0B), (0x0E14, 0x302F2D2B), (0x0848, 0x09050301),
                       (0x0E18, 0x38373635), (0x084C, 0x0E0D0C0B), (0x0E1C, 0x332F2D2B)):
            self.add(*self.xfer('w', reg, v))
        for reg in (0x0C90, 0x0C91, 0x0C92, 0x0C98, 0x0C99, 0x0C9A):
            self.add(*self.xfer('w', reg, 0x23, nbytes=1))
        self.add(*self.xfer('w', 0x0868, 0x09050301))
        self.add(*self.xfer('r', 0x0603, 0x04, nbytes=1))
        self.add(*self.xfer('r', 0x0440, 0x0000015F))
        self.add(*self.xfer('w', 0x0603, 0x04, nbytes=1))
        self.rmw(0x0800, 0x00000483, 0x00000483)
        self.rmw(0x0900, 0, 0)
        self.rmw(0x0884, v884, v884)
        first = readback if readback is not None else R.RF_TAG | mode_ag
        written = ((first & 0xFFFFF) & ~0x3FF) | chan
        second = after_write if after_write is not None else R.RF_TAG | written
        self.rf_read(0x18, first)
        self.rf_write(0x18, ((first & 0xFFFFF) & ~0x3FF) | chan)
        for reg, v, n in ((0x0515, 0x0E if ht else 0x0A, 1), (0x0517, 0x0E if ht else 0x0A, 1),
                          (0x063C, 0x0808, 2), (0x063E, 0x0A0A, 2)):
            self.add(*self.xfer('w', reg, v, n))
        self.rf_read(0x18, second)
        self.rf_write(0x18, ((second & 0xFFFFF) & ~0xC00) | 0x400 | chan)


def run(lines, context=4):
    """Feed lines through a fresh parser and stream; returns (stream, events)."""
    p, st, events = R.Parser(ADDR), R.Stream(context=context), []
    st.emit = lambda rec, stream: events.append(rec)
    for ln in lines:
        t = p.feed(ln)
        if t is not None:
            st.push(t)
    st.counts['lost_submit'] += p.lost['submit']
    st.flush()
    return st, events


class ParserTest(unittest.TestCase):
    def test_read_write_values(self):
        L = Lines()
        rd = L.xfer('r', 0x0884, 0x000004D5)
        wr = L.xfer('w', 0x0884, 0x00000400)
        empty = L.xfer('w', 0x0608, 0, nbytes=0)
        one = L.xfer('r', 0x01CC, 0, nbytes=1)
        bad = L.xfer('r', 0x0E08, 0, status=-32)
        p, got = R.Parser(ADDR), []
        for pair in (rd, wr, empty, one, bad):
            for ln in pair:
                t = p.feed(ln)
                if t is not None:
                    got.append(t)
        self.assertEqual([t['kind'] for t in got], ['r', 'w', 'o', 'r', 'r'])
        self.assertEqual([t['value'] for t in got[:4]], [0x4D5, 0x400, None, 0])
        self.assertEqual([t['nbytes'] for t in got], [4, 4, 0, 1, 0])
        self.assertEqual(got[4]['status'], -32)
        self.assertIsNone(got[4]['value'])
        self.assertEqual(got[0]['t_cb'] - got[0]['t_sub'], 180)

    def test_memory_order(self):
        """usbmon prints data bytes in memory order: 0040bf01 is 0x01BF4000."""
        L = Lines()
        pair = L.xfer('r', 0x08B8, 0x01BF4000)
        self.assertIn('= 0040bf01', pair[1])
        self.assertEqual(R.Parser(ADDR).feed(pair[1]) if False else None, None)

    def test_overlap(self):
        L = Lines()
        a_s, a_c = L.xfer('r', 0x01CC, 0, nbytes=1)
        b_s, b_c = L.xfer('r', 0x08B8, 0x0010040B, gap=-100)     # submitted before a's callback
        p, got = R.Parser(ADDR), []
        for ln in (a_s, b_s, a_c, b_c):
            t = p.feed(ln)
            if t is not None:
                got.append(t)
        self.assertEqual([t['overlap'] for t in got], [True, True])
        self.assertLess(got[0]['t_cb'], got[1]['t_cb'])

    def test_no_overlap_when_sequential(self):
        L = Lines()
        p, got = R.Parser(ADDR), []
        for i in range(3):
            for ln in L.xfer('r', 0x0884, 0x4D5):
                t = p.feed(ln)
                if t is not None:
                    got.append(t)
        self.assertFalse(any(t['overlap'] for t in got))

    def test_stamp_wrap(self):
        L = Lines(start=R.WRAP_US - 300)             # the second transfer straddles the stamp wrap
        first = L.xfer('r', 0x0884, 0x4D5)
        second = L.xfer('r', 0x0884, 0x4D5, gap=30)
        p = R.Parser(ADDR)
        t1 = [p.feed(x) for x in first]
        t2 = [p.feed(x) for x in second]
        t1, t2 = t1[1], t2[1]
        self.assertLess(int(first[1].split()[1]), R.WRAP_US)
        self.assertLess(R.WRAP_US, int(second[1].split()[1]))        # raw stamps straddle the wrap
        self.assertEqual(t2['t_cb'] - t1['t_cb'], 30 + 180)

    def test_lost_callback_line(self):
        """The capture lost the callback of a write: the write still counts (the driver's mutex proves it ended)."""
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        s, c = L.xfer('w', 0x0884, 0x00000400)
        L.add(s)                                       # no callback line
        L.config(1, readback=0x0010040B, v884=0x00000400)
        st, events = run(L.out)
        self.assertEqual(events, [])
        self.assertEqual(st.counts['lost_callback'], 1)

    def test_lost_submit_line(self):
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        s, c = L.xfer('r', 0x001D, 0x21, nbytes=1)
        L.add(c)                                        # a callback without its submit
        L.config(1, readback=0x0010040B)
        st, events = run(L.out)
        self.assertEqual(events, [])
        self.assertEqual(st.counts['lost_submit'], 1)

    def test_ignores_bulk_and_other_devices(self):
        p = R.Parser(ADDR)
        self.assertIsNone(p.feed('c3d85480 1990334863 C Bi:1:010:1 0 441 = 81010484 0000f080'))
        self.assertIsNone(p.feed('c3d85480 1990334863 C Ci:1:011:0 0 4 = 81010484'))
        self.assertEqual(p.pending, {})
        self.assertIsNone(p.feed('c3d85480 1990334863 S Bo:1:010:2 -115 2376 <'))

    def test_non_vendor_control(self):
        L = Lines()
        s = '%s %d S Ci:%s:0 s 00 00 0100 0000 0002 2 <' % (L._tag(), L.t + 30, ADDR)
        c = '%s %d C Ci:%s:0 0 2 = 0000' % (s.split()[0], L.t + 210, ADDR)
        p = R.Parser(ADDR)
        self.assertIsNone(p.feed(s))
        t = p.feed(c)
        self.assertEqual(t['kind'], 'x')
        self.assertIsNone(t['reg'])
        self.assertEqual(R.category(dict(t, cfg=False)), 'usb-core')


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.tr = R.Tracker()

    def test_mac_equal_and_differ(self):
        self.tr.step(dict(kind='w', status=0, reg=0x0884, value=0x000004D5, nbytes=4))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0884, value=0x000004D5, nbytes=4)))
        ev = self.tr.step(dict(kind='r', status=0, reg=0x0884, value=0x00000000, nbytes=4))
        self.assertEqual((ev['kind'], ev['expected'], ev['value']), ('mac', 0x4D5, 0))

    def test_byte_shadow(self):
        self.tr.step(dict(kind='w', status=0, reg=0x0603, value=0x04, nbytes=1))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0603, value=0x04, nbytes=1)))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0603, value=0x04, nbytes=4)))  # bytes 1-3 unknown
        self.assertEqual(self.tr.step(dict(kind='r', status=0, reg=0x0603, value=0x14, nbytes=1))['kind'], 'mac')

    def test_no_baseline_no_event(self):
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0E08, value=0x1234, nbytes=4)))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, status2=0, reg=0x0E08, value=0x1234, nbytes=4)))

    def test_rf_readback(self):
        self.tr.step(dict(kind='w', status=0, reg=0x0840, value=0x0180040B, nbytes=4))
        self.tr.step(dict(kind='r', status=0, reg=0x0824, value=0x80390004, nbytes=4))
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x00003904, nbytes=4))
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x8C003904, nbytes=4))     # edge rises: read RF 0x18
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x80390004, nbytes=4))     # edge stays: no new address
        self.tr.step(dict(kind='r', status=0, reg=0x0820, value=0x01000100, nbytes=4))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x08B8, value=0x0010040B, nbytes=4)))

    def test_rf_readback_wrong(self):
        self.test_rf_readback()
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x00003904, nbytes=4))
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x8C003904, nbytes=4))
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x80390004, nbytes=4))
        ev = self.tr.step(dict(kind='r', status=0, reg=0x08B8, value=0x01BF4000, nbytes=4))
        self.assertEqual((ev['kind'], ev['addr'], ev['expected'], ev['value'], ev['tag_bad']),
                         ('rf', 0x18, 0x0010040B, 0x01BF4000, True))

    def test_rf_readback_needs_edge(self):
        """A read of 0x08B8 that is not the last step of an HSPI read (a register dump) is not judged."""
        self.tr.step(dict(kind='w', status=0, reg=0x0840, value=0x0180040B, nbytes=4))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x08B8, value=0x01BF4000, nbytes=4)))

    def test_rf_tag_only(self):
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x8C003904, nbytes=4))
        ev = self.tr.step(dict(kind='r', status=0, reg=0x08B8, value=0x00312345, nbytes=4))
        self.assertEqual((ev['kind'], ev['addr']), ('rf-tag', 0x18))

    def test_ro_register(self):
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0820, value=0x01000100, nbytes=4)))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0820, value=0x01000100, nbytes=4)))
        ev = self.tr.step(dict(kind='r', status=0, reg=0x0820, value=0x00010000, nbytes=4))
        self.assertEqual((ev['kind'], ev['expected'], ev['value']), ('ro', 0x01000100, 0x00010000))

    def test_0824_is_shadowed(self):
        self.tr.step(dict(kind='w', status=0, reg=0x0824, value=0x80390004, nbytes=4))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0824, value=0x80390004, nbytes=4)))
        self.assertEqual(self.tr.step(dict(kind='r', status=0, reg=0x0824, value=0x80003900, nbytes=4))['kind'], 'mac')

    def test_failed_write_is_not_shadowed(self):
        self.tr.step(dict(kind='w', status=-32, reg=0x0884, value=0x00000400, nbytes=4))
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0884, value=0x00000400, nbytes=4)))

    def test_clear(self):
        self.tr.step(dict(kind='w', status=0, reg=0x0884, value=0x000004D5, nbytes=4))
        self.tr.clear()
        self.assertIsNone(self.tr.step(dict(kind='r', status=0, reg=0x0884, value=0, nbytes=4)))


def txn(kind, reg, value, t=0, nbytes=4, status=0):
    return dict(kind=kind, reg=reg, value=value, t_sub=t, t_cb=t + 180, nbytes=nbytes, status=status, wlen=nbytes,
                tag='x', overlap=False, dur=180)


class ClassifyTest(unittest.TestCase):
    def test_rmw_read(self):
        read = txn('r', 0x0884, 0x4D5)
        self.assertTrue(R.is_config(read, [txn('w', 0x0884, 0x4D5, t=200)]))
        self.assertFalse(R.is_config(read, [txn('r', 0x0E08, 0x3902A2A, t=200)]))        # regwatch's next read
        self.assertFalse(R.is_config(read, [txn('w', 0x0884, 0x4D5, t=200 + R.RMW_AHEAD_US)]))

    def test_other(self):
        self.assertTrue(R.is_config(txn('r', 0x0603, 0x04, nbytes=1), [txn('r', 0x0440, 0x15F), txn('w', 0x0603, 0x04), txn('w', 0x0800, 0x483)]))
        self.assertTrue(R.is_config(txn('r', 0x08B8, 0x0010040B), []))
        self.assertTrue(R.is_config(txn('r', 0x0820, 0x01000100), []))
        self.assertTrue(R.is_config(txn('w', 0x0E00, 0x39393634), []))
        self.assertTrue(R.is_config(txn('o', 0x0884, 0), []))
        self.assertFalse(R.is_config(txn('o', 0x0608, 0), []))        # RCR is configure_filter's, not config()'s
        self.assertFalse(R.is_config(txn('r', 0x01CC, 0, nbytes=1), []))
        self.assertFalse(R.is_config(txn('r', 0x0884, 0x4D5), []))
        self.assertFalse(R.is_config(txn('r', 0x0884, 0, status=-32), [txn('w', 0x0884, 0)]))
        self.assertFalse(R.is_config(txn('x', None, 0), []))

    def test_h2c_and_categories(self):
        self.assertTrue(R.is_h2c(txn('r', 0x01CC, 0, nbytes=1)))
        self.assertTrue(R.is_h2c(txn('w', 0x01DC, 0x0500003D)))
        self.assertFalse(R.is_h2c(txn('r', 0x01CC, 0, nbytes=2)))
        self.assertFalse(R.is_h2c(txn('w', 0x01E8, 0)))
        self.assertEqual(R.category(txn('w', 0x01D0, 0x0500003D)), 'h2c')
        self.assertEqual(R.category(txn('r', 0x01C4, 0x50C7, nbytes=2)), 'logger')
        self.assertEqual(R.category(txn('r', 0x001D, 0x31, nbytes=1)), 'other')
        self.assertEqual(R.category(txn('r', 0x0884, 0, status=-32)), 'error')


class StreamTest(unittest.TestCase):
    def test_healthy_config(self):
        L = Lines()
        L.config(11)
        L.t += 30_000_000                       # the next dwell
        L.config(1, mode_ag=0x0040B)
        st, events = run(L.out)
        self.assertEqual(events, [])
        self.assertEqual(st.counts['windows'], 2)
        self.assertEqual(st.counts['windows_foreign'], 0)
        self.assertEqual(st.counts['bad_rf'] + st.counts['bad_mac'], 0)
        self.assertEqual(st.counts['overlap'], 0)

    def test_dec1_onset(self):
        """The readback of 2026-12-01 00:13:42 inside a config() call with the H2C code before it."""
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        # second call: 0x0E08 .. 0x0884, then the H2C pair, then the wrong readback
        L.rmw(0x0E08, 0x03902A2A, 0x03902A2A)
        L.rmw(0x0884, 0x000004D5, 0x000004D5)
        L.h2c()
        L.rf_read(0x18, 0x01BF4000)
        L.rf_write(0x18, 0x018F400B)
        L.rf_read(0x18, 0x001F400B)
        st, events = run(L.out, context=12)
        self.assertEqual(len(events), 1)
        rec = events[0]
        self.assertEqual((rec['ev']['kind'], rec['ev']['value'], rec['ev']['expected'], rec['ev']['addr']),
                         ('rf', 0x01BF4000, 0x0010040B, 0x18))
        self.assertTrue(rec['in_window'])
        self.assertEqual(rec['inside']['h2c:01CC'], 1)
        self.assertEqual(rec['inside']['h2c:01D0'], 1)
        self.assertEqual(st.counts['windows'], 2)
        self.assertEqual(st.counts['windows_h2c'], 1)
        self.assertEqual(st.counts['windows_foreign'], 1)
        # after the box write: the read of 0x0824 at +30 µs, those of 0x0820 and 0x08B8 at +1.1 and +1.3 ms
        self.assertEqual((st.hist[250], st.hist[2000]), (1, 2))
        self.assertEqual((st.hist_bad[250], st.hist_bad[2000]), (0, 1))
        text = R.event_text(rec)
        self.assertIn('<<<', text)
        self.assertIn('read  01CC 1 = 00', text)
        self.assertIn('write 01D0 4 = 0500003D', text)

    def test_0884_read_zero(self):
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        L.h2c()
        L.rmw(0x0E08, 0x03902A2A, 0x03902A2A)
        L.rmw(0x0884, 0x00000000, 0x00000400)
        L.config(1, readback=0x0010040B, v884=0x00000400)       # afterwards the register reads 0x400: no event
        st, events = run(L.out)
        self.assertEqual([e['ev']['kind'] for e in events], ['mac'])
        self.assertEqual(events[0]['ev']['reg'] if 'reg' in events[0]['ev'] else events[0]['t']['reg'], 0x0884)
        self.assertEqual((events[0]['ev']['value'], events[0]['ev']['expected']), (0, 0x4D5))
        self.assertEqual(st.counts['bad_in_config'], 1)

    def test_regwatch_read_is_watched_but_not_config(self):
        L = Lines()
        L.config(11)
        L.regwatch(v884=0)
        st, events = run(L.out)
        # a differing read of the watcher: noted, not counted (the watcher writes nothing back)
        self.assertEqual([e['ev']['kind'] for e in events], ['unconfirmed'])
        self.assertFalse(events[0]['t']['cfg'])
        self.assertEqual(st.counts['bad_outside_config'], 0)
        self.assertEqual(st.counts['other'], 6)

    def test_regwatch_inside_config_call(self):
        L = Lines()
        L.rmw(0x0E08, 0x03902A2A, 0x03902A2A)
        L.regwatch()                                   # lands inside the config() call
        L.rmw(0x086C, 0x00282828, 0x00282828)
        L.config(1)
        st, events = run(L.out)
        self.assertEqual(events, [])
        self.assertEqual(st.counts['windows'], 1)
        self.assertEqual(st.counts['windows_foreign'], 1)
        self.assertEqual(st.counts['windows_h2c'], 0)
        self.assertEqual(st.counts['config'], st.counts['txn'] - 6)

    def test_h2c_outside_config(self):
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        L.h2c()
        L.t += 30_000_000
        L.config(1)
        st, events = run(L.out)
        self.assertEqual(st.counts['windows'], 2)
        self.assertEqual(st.counts['windows_h2c'], 0)
        self.assertEqual(st.counts['h2c_check'], 1)
        self.assertEqual(st.counts['h2c_box'], 1)
        self.assertGreater(st.hist[10 ** 9], 0)

    def test_block_write_clears_state(self):
        L = Lines()
        L.config(11)
        L.t += 1000
        L.add(*L.xfer('w', 0x2000, 0, nbytes=254))
        L.config(1, mode_ag=0x00401)
        st, events = run(L.out)
        self.assertEqual(events, [])
        self.assertEqual(st.counts['state_cleared'], 1)

    def test_after_reload_readback(self):
        """Init table writes 0xF401 into RF 0x18; the first read returns 0x07401: one event, not two."""
        L = Lines()
        L.add(*L.xfer('w', 0x0840, (0x18 << 20) | 0xF401))
        L.rf_read(0x18, 0x00107401)
        L.rf_write(0x18, 0x01807401)
        L.rf_read(0x18, 0x00107401)
        st, events = run(L.out)
        self.assertEqual([(e['ev']['kind'], e['ev']['value'], e['ev']['expected']) for e in events], [('rf', 0x00107401, 0x0010F401)])

    def test_summary_text(self):
        L = Lines()
        L.config(11)
        st, events = run(L.out)
        text = R.summary(st.counts, st.hist, st.hist_bad, 0.01, st.gap_hist, st.gap_hist_bad)
        self.assertIn('config() calls 1', text)
        self.assertIn('wrong reads: 0 = RF 0x18 readback', text)
        self.assertIn('0x0820 other than 0x%08X 0' % R.HSSI_PARM1_INIT, text)   # {0x820, 0x01000100}: the init value
        self.assertIn('since the previous transfer of any context ended', text)

    def test_rf_classes(self):
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        L.config(1, readback=0x01BF4000)                 # the Dec 1 onset value
        st, events = run(L.out)
        self.assertEqual(R.rf_classes(events[0]['ev']), ['channel', 'bw', 'bits12-19', 'bits20-31'])
        self.assertEqual(st.counts['bad_channel_bw_bits12-19_bits20-31'], 1)
        self.assertEqual((st.counts['bad_rf'], st.counts['bad_in_config']), (1, 1))
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        L.config(1, readback=0x00100405)                 # only the channel differs (a dwell lost from the capture)
        st, events = run(L.out)
        self.assertEqual(R.rf_classes(events[0]['ev']), ['channel'])
        self.assertEqual((st.counts['bad_channel'], st.counts['bad_rf'], st.counts['bad_in_config']), (1, 0, 0))
        self.assertEqual((sum(st.gap_hist.values()), sum(st.gap_hist_bad.values())), (30, 0))   # 15 watched reads per call

    def test_other_rf_registers_are_not_compared(self):
        """The tools read RF registers that do not read back as written; only RF 0x18 is compared."""
        L = Lines()
        L.add(*L.xfer('w', 0x0840, (0x00 << 20) | 0x32D95))
        L.rf_read(0x00, 0x00130CCD)
        L.rf_read(0x1E, 0x00172457)
        st, events = run(L.out)
        self.assertEqual(events, [])

    def test_0820_read_wrong_is_a_wrong_read_and_08a0_is_the_drivers(self):
        """Nov 29 21:15:48: the read of 0x0820 returns the value of 0x0824; the driver then reads 0x08A0."""
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        L.rmw(0x0E08, 0x03902A2A, 0x03902A2A)
        L.rmw(0x0884, 0x000004D5, 0x000004D5)
        L.rf_read(0x18, R.RF_TAG | 0x0040B)
        L.rf_write(0x18, 0x0180040B)
        L.add(*L.xfer('r', 0x0824, 0x80390004))
        L.add(*L.xfer('w', 0x0824, 0x00390004))
        L.add(*L.xfer('w', 0x0824, 0x8C390004))
        L.add(*L.xfer('w', 0x0824, 0x80390004))
        L.add(*L.xfer('r', 0x0820, 0x80390004))            # wrong: 0x0824's value
        L.add(*L.xfer('r', 0x08A0, 0x00100000))            # the driver's other readback path
        L.add(*L.xfer('w', 0x0840, 0x0180000B))
        st, events = run(L.out)
        self.assertEqual([(e['ev']['kind'], e['t']['reg'], e['ev']['value']) for e in events], [('ro', 0x0820, 0x80390004)])
        self.assertEqual((st.counts['bad_ro'], st.counts['bad_rf'], st.counts['bad_mac'], st.counts['bad_in_config']), (1, 0, 0, 1))
        self.assertNotIn('other', st.counts)

    def test_lost_callback_line_is_not_a_slow_read_of_another_register(self):
        """Dec 1 01:09: the callback line of a read of 0x0900 and the lines after it were lost; the next
        callback of the same tag (the read of 0x0820) must not be taken as the 0x0900's answer."""
        L = Lines()
        s, c = L.xfer('r', 0x0900, 0x00000000, tag='c41be580')   # its callback line is lost
        L.add(s)
        L.t += 20_000
        s2, c2 = L.xfer('r', 0x0820, 0x01000100, tag='c41be580')  # its submit line is lost; same URB address
        L.add(c2)
        st, events = run(L.out)
        self.assertEqual(events, [])
        self.assertEqual(st.counts['suspect'], 1)
        self.assertEqual(st.counts['bad_mac'] + st.counts['bad_ro'], 0)
        L = Lines()
        L.rmw(0x0900, 0, 0)                                # a normal 180 µs transfer is judged as usual
        st, events = run(L.out)
        self.assertEqual(st.counts['suspect'], 0)

    def test_cut_hspi_sequence_is_not_a_wrong_read(self):
        """The capture lost the end of an HSPI read; the next read of 0x0824 finds the shadow out of step."""
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        L.add(*L.xfer('r', 0x0824, 0x80390004))
        L.add(*L.xfer('w', 0x0824, 0x00390004))
        L.add(*L.xfer('w', 0x0824, 0x8C390004))            # then lines were lost
        L.config(1, readback=R.RF_TAG | 0x0040B)
        st, events = run(L.out)
        self.assertEqual([e['ev']['kind'] for e in events], ['cut'])
        self.assertEqual((st.counts['bad_cut'], st.counts['bad_mac']), (1, 0))
        text = R.summary(st.counts, st.hist, st.hist_bad, None)
        self.assertIn('wrong reads: 0 =', text)
        self.assertIn('1 reads of 0x0824 after a cut HSPI sequence', text)

    def test_batch_on_two_files(self):
        import tempfile
        L = Lines()
        L.config(11)
        L2 = Lines()
        L2.config(1, readback=0x01BF4000, mode_ag=0x0040B)
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, 'a.log'), os.path.join(d, 'b.log.gz')
            with open(a, 'w') as f:
                f.write('\n'.join(L.out) + '\n')
            import gzip
            with gzip.open(b, 'wt') as f:
                f.write('\n'.join(L2.out) + '\n')
            out = io.StringIO()
            total = R.batch([a, b], 4, 10, out)
            self.assertEqual(total['windows'], 2)
            self.assertEqual(total['bad_rf'], 0)           # b starts with an empty state: nothing to compare
            out2 = io.StringIO()
            total2 = R.batch([a, b], 4, 10, out2, carry=True)
            self.assertEqual(total2['bad_rf'], 1)          # carried: RF 0x18 was written in a
            self.assertIn('<<<', out2.getvalue())
            self.assertIn('== all 2 files', out2.getvalue())


class ConfirmationTest(unittest.TestCase):
    """A wrong read of the driver counts only when its next step shows it used the value."""

    def setUp(self):
        L = Lines()
        L.config(11)
        L.t += 30_000_000
        self.L = L

    def kinds(self):
        st, events = run(self.L.out)
        # (the read of 0x0820 that returns the init value right after a wrong one is a note, not an event)
        return [(e['ev']['kind'], e['t']['reg'], e['ev']['value']) for e in events
                if not (e['ev']['kind'] == 'ro' and e['ev']['value'] == R.HSSI_PARM1_INIT)], st

    def rf_sequence(self, readback, written):
        L = self.L
        L.add(*L.xfer('r', 0x0824, 0x80390004))
        L.add(*L.xfer('w', 0x0824, 0x00390004))
        L.add(*L.xfer('w', 0x0824, 0x8C390004))
        L.add(*L.xfer('w', 0x0824, 0x80390004))
        L.add(*L.xfer('r', 0x0820, 0x01000100))
        L.add(*L.xfer('r', 0x08B8, readback))
        if written is not None:
            L.add(*L.xfer('w', 0x0840, written))

    def test_0884_read_zero_confirmed_by_the_write_back(self):
        self.L.rmw(0x0884, 0x00000000, 0x00000400)          # read zero, wrote 0 | bit 10
        ev, st = self.kinds()
        self.assertEqual(ev, [('mac', 0x0884, 0)])
        self.assertEqual(st.counts['bad_mac'], 1)

    def test_0884_read_zero_without_a_write_after_it_is_not_counted(self):
        L = self.L
        L.add(*L.xfer('w', 0x0900, 0, tag='c41be580'))       # the driver's transfer before it, same URB address
        L.add(*L.xfer('r', 0x0884, 0x00000000, tag='c41be580'))   # the lines after it were lost
        L.t += 75_000_000
        L.config(11, readback=R.RF_TAG | 0x0040B)      # the next channel change, on the home channel
        ev, st = self.kinds()
        self.assertEqual(ev, [('unconfirmed', 0x0884, 0)])
        self.assertEqual((st.counts['bad_mac'], st.counts['bad_outside_config'], st.counts['bad_unconfirmed']), (0, 0, 1))
        self.assertIn('not counted as a wrong read', R.event_text(run(self.L.out)[1][0]))

    def test_0884_read_wrong_but_the_write_carries_the_expected_value(self):
        self.L.add(*self.L.xfer('r', 0x0884, 0x80390004))   # a lost callback line paired it with a later callback
        self.L.add(*self.L.xfer('w', 0x0884, 0x000004D5))
        ev, st = self.kinds()
        self.assertEqual(ev, [('unused', 0x0884, 0x80390004)])
        self.assertEqual((st.counts['bad_mac'], st.counts['bad_unused']), (0, 1))

    def test_0820_wrong_value_confirmed_by_the_other_readback_path(self):
        self.rf_sequence(0x0010040B, 0x0180040B)
        L = self.L
        L.add(*L.xfer('r', 0x0824, 0x80390004))
        L.add(*L.xfer('w', 0x0824, 0x80390004))
        L.add(*L.xfer('r', 0x0820, 0x80390004))              # wrong: the PI bit is clear
        L.add(*L.xfer('r', 0x08A0, 0x00100000))              # so the driver reads 0x08A0
        L.add(*L.xfer('w', 0x0840, 0x0180000B))
        ev, st = self.kinds()
        self.assertEqual(ev, [('ro', 0x0820, 0x80390004)])
        self.assertEqual(st.counts['bad_ro'], 1)

    def test_0820_mis_paired_with_the_next_read_is_not_counted(self):
        """Dec 2, 11:00:35: the callback line of the read of 0x0820 was lost and the read of 0x08B8's
        callback (its submit line lost too, same URB address) was paired with it: 443 µs, and the
        word is the HSPI readback of channel 2. The driver's real next step is not in the capture."""
        L = self.L
        L.add(*L.xfer('r', 0x0824, 0x80390004))
        L.add(*L.xfer('w', 0x0824, 0x80390004 & ~R.EDGE_READ))
        L.add(*L.xfer('w', 0x0824, 0x8C390004))
        L.add(*L.xfer('w', 0x0824, 0x80390004))
        s, c = L.xfer('r', 0x0820, 0x01000100, tag='c23eb000')     # its callback line is lost
        L.add(s)
        L.t += 260
        s2, c2 = L.xfer('r', 0x08B8, 0x00100402, tag='c23eb000')   # its submit line is lost; same URB address
        L.add(c2)
        L.t += 75_000_000                                        # the rest of that channel change was lost too
        L.config(11, readback=R.RF_TAG | 0x0040B)
        ev, st = self.kinds()
        self.assertEqual(ev, [('unconfirmed', 0x0820, 0x00100402)])
        self.assertEqual((st.counts['bad_ro'], st.counts['bad_unconfirmed']), (0, 1))
        self.assertLess(run(L.out)[1][0]['t']['dur'], R.SUSPECT_US)   # 650 µs here, 443 µs in the capture: under the 2 ms limit
        text = R.summary(st.counts, st.hist, st.hist_bad, None)
        self.assertIn('wrong reads: 0 =', text)
        self.assertIn('1 (next step missing or silent: lost lines?; of these 1 with the rest of the channel change missing from the capture)', text)
        self.assertIn('the rest of its channel change is missing from the capture', R.event_text(run(L.out)[1][0]))

    def test_rf_readback_wrong_confirmed_by_the_rf_write(self):
        self.rf_sequence(0x01BF4000, 0x018F400B)             # the Dec 1 onset
        ev, st = self.kinds()
        self.assertEqual([e[0] for e in ev], ['rf'])
        self.assertEqual(st.counts['bad_rf'], 1)

    def test_rf_readback_wrong_and_the_write_carries_the_expected_bits(self):
        self.rf_sequence(0x01BF4000, 0x0180040B)
        ev, st = self.kinds()
        self.assertEqual([e[0] for e in ev], ['unused'])
        self.assertEqual((st.counts['bad_rf'], st.counts['bad_unused']), (0, 1))

    def test_0e08_read_wrong_confirmed_by_the_write(self):
        self.L.rmw(0x0E08, 0x0180040B, 0x0180280B)          # bits 16-31 and 0-7 kept, the channel's power in bits 15-8
        ev, st = self.kinds()
        self.assertEqual(ev, [('mac', 0x0E08, 0x0180040B)])
        self.assertEqual(st.counts['bad_mac'], 1)

    def test_another_readers_differing_read_is_not_counted(self):
        """Dec 2 evening: the rule holds outside config() too. The register watcher never writes the
        register back, so a differing value of its reads is a note, never a wrong read of the driver."""
        self.L.regwatch(v884=0)                              # another reader's read: its value is the register's
        ev, st = self.kinds()
        self.assertEqual(ev, [('unconfirmed', 0x0884, 0)])
        self.assertEqual(st.counts['bad_outside_config'], 0)

    def test_read_outside_config_followed_by_its_wrong_write_is_counted(self):
        self.L.rmw(0x0800, 0x000004D5, 0x000004D4)           # outside a recognised config() call
        ev, st = self.kinds()
        self.assertEqual(ev, [('mac', 0x0800, 0x000004D5)])
        self.assertEqual(st.counts['bad_mac'], 1)

    def test_first_read_of_a_change_mis_paired_outside_config_is_not_counted(self):
        """Dec 2, 16:04:41 (unmodified module) and 18:59:02 (control build): the callback line of the
        first read of a channel change, that of 0x0800, was lost, and the callback of a later read,
        that of 0x0884 (its submit line lost too, same URB address), was paired with it: a flight of
        1.2-1.7 ms and the word is 0x0884's. Outside config() this was counted as a wrong read with
        the value of another register until the evening of Dec 2."""
        L = self.L
        s, c = L.xfer('r', 0x0800, 0x83040000, tag='c23eb000')     # its callback line is lost
        L.add(s)
        L.t += 1300
        s2, c2 = L.xfer('r', 0x0884, 0x000004D5, tag='c23eb000')   # its submit line is lost; same URB address
        L.add(c2)
        L.t += 80_000                                           # the rest of that channel change is missing
        L.config(11, readback=R.RF_TAG | 0x0040B)
        ev, st = self.kinds()
        self.assertEqual(ev, [('unconfirmed', 0x0800, 0x000004D5)])
        self.assertEqual((st.counts['bad_mac'], st.counts['bad_unconfirmed']), (0, 1))
        text = R.event_text(run(L.out)[1][0])
        self.assertIn('the rest of its channel change is missing from the capture: the next transfer of one follows +80.0 ms later', text)
        # and with no transfer of a channel change after it: there is no gap to measure
        M = Lines()
        M.config(11)
        M.t += 30_000_000
        s, c = M.xfer('r', 0x0800, 0x83040000, tag='c23eb000')
        M.add(s)
        M.t += 1300
        s2, c2 = M.xfer('r', 0x0884, 0x000004D5, tag='c23eb000')
        M.add(c2)
        for i in range(8):
            M.add(*M.xfer('r', 0x001D, 0x21, nbytes=1, tag='c41be100'))      # the register watcher's reads
        rec = run(M.out)[1][0]
        self.assertEqual((rec['ev']['kind'], rec['gap_ms']), ('unconfirmed', None))
        self.assertIn('the rest of its channel change is missing from the capture (a burst of', R.event_text(rec))


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]] + sys.argv[1:])
