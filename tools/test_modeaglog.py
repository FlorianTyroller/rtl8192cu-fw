#!/usr/bin/env python3
"""Offline tests for modeaglog.py: no root, no stick, no system files. Run: python3 -I tools/test_modeaglog.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modeaglog as M                 # noqa: E402


def sub(tag, ts, word):
    """A usbmon control-out submit line as mon_text prints it (data in memory order)."""
    b = word.to_bytes(4, 'little').hex()
    return '%s %d S Co:1:013:0  s 40 05 0840 0000 0004 4 = %s\n' % (tag, ts, b)


class Parse(unittest.TestCase):

    def test_channel_write_is_decoded_little_endian(self):
        self.assertEqual(M.parse_write(sub('c41be580', 3161111459, 0x0180040B)), 0x0040B)
        self.assertEqual(M.parse_write(sub('c41be580', 286408647, 0x018F440B)), 0xF440B)

    def test_other_rf_registers_and_other_transfers_are_ignored(self):
        self.assertIsNone(M.parse_write(sub('c41be580', 1, 0x01048001)))       # RF 0x10 (IQK)
        self.assertIsNone(M.parse_write(sub('c41be580', 1, 0x01448F01)))       # RF 0x14
        # a completion, a read submit, a control-out to 0x0824, a bulk transfer
        for line in ('c41be580 3161111490 C Co:1:013:0 0 4 >\n',
                     'c41be580 3161307623 S Ci:1:013:0 s c0 05 0884 0000 0004 4 <\n',
                     'c41be580 3160580464 S Co:1:013:0 s 40 05 0e08 0000 0004 4 = 2a289003\n',
                     'c41be580 3160582238 S Co:1:013:0 s 40 05 0840 0000 0004 4 = zzzzzzzz\n',
                     'c1ed59c0 3171526634 C Bi:1:013:1 0 441 = 81010484\n'):
            self.assertIsNone(M.parse_write(line), line)

    def test_describe(self):
        self.assertEqual(M.describe(0x0040B), 'MODE_AG=0x0040B ch=11 bw=1 cap=0x00')
        self.assertEqual(M.describe(0xF440B), 'MODE_AG=0xF440B ch=11 bw=1 cap=0xF4')
        self.assertEqual(M.describe(0x0740B), 'MODE_AG=0x0740B ch=11 bw=1 cap=0x07')


class FakeFollower:
    """Hands out the lines of each `read()` call; None marks a rotation."""

    def __init__(self, batches, rotations=()):
        self.batches = [list(b) for b in batches]
        self.rotations = 0

    def read(self, start=None):
        batch = self.batches.pop(0) if self.batches else []
        if None in batch:
            self.rotations += 1
        for item in batch:
            yield item


class Run(unittest.TestCase):

    def test_changes_are_logged_once_and_heartbeats_come_every_interval(self):
        lines = []
        t = [0.0]
        batches = [
            [sub('a', 1, 0x01800401), sub('a', 2, 0x0180040B), sub('a', 3, 0x0180040B), sub('a', 4, 0x01048001)],
            [sub('a', 5, 0x018F440C), sub('a', 6, 0x018F440B)],
            [],
            [sub('a', 7, 0x01800401), sub('a', 8, 0x01800402)],
        ]
        fol = FakeFollower(batches)
        calls = []

        def sleep(s):
            t[0] += s
            calls.append(s)
            if len(calls) > 4:
                raise KeyboardInterrupt

        def clock():
            return t[0]

        with self.assertRaises(KeyboardInterrupt):
            M.run('/dev/null', lines.append, 5, 12, sleep=sleep, clock=clock, follower=fol,
                  link=lambda: 'Not connected.')
        text = '\n'.join(lines)
        self.assertIn('MODE_AG=0x00401 ch=1 bw=1 cap=0x00  link=Not connected.  start  (1 writes seen)', text)
        self.assertNotIn('0x0040B', text)                                     # a channel change alone is not logged
        self.assertEqual(text.count('cap=0xF4'), 1)                                              # 0xF440C then 0xF440B: one line
        self.assertIn('MODE_AG=0xF440C ch=12 bw=1 cap=0xF4  link=Not connected.  change  (4 writes seen)', text)
        self.assertEqual(text.count('  change  ('), 2)                                          # to 0xF4 (ch 12) and back to 0x00 (ch 1)
        self.assertEqual(text.count('  hb  ('), 1)                                              # at t=15 (one heartbeat before 4 sleeps)

    def test_rotation_is_logged(self):
        lines = []
        calls = []

        def sleep(s):
            calls.append(s)
            if len(calls) > 1:
                raise KeyboardInterrupt

        fol = FakeFollower([[sub('a', 1, 0x0180040B)], [None, sub('b', 2, 0x0180040D)]])
        with self.assertRaises(KeyboardInterrupt):
            M.run('/dev/null', lines.append, 5, 10 ** 9, sleep=sleep, clock=lambda: 0.0, follower=fol, link=lambda: 'Connected')
        self.assertEqual(len(lines), 3)
        self.assertIn('  start  (', lines[0])
        self.assertIn('  rotated 1  (', lines[1])
        self.assertIn('MODE_AG=0x0040D', lines[2])


class Source(unittest.TestCase):

    def test_the_tool_never_opens_the_stick(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modeaglog.py')) as f:
            src = f.read()
        body = src.split('"""')[2]
        for word in ('usbfs', 'ioctl', 'usbmon', '/dev/bus', 'fcntl'):
            if word == 'usbmon':
                continue                                               # the capture file's name
            self.assertNotIn(word, body, word)


if __name__ == '__main__':
    unittest.main()
