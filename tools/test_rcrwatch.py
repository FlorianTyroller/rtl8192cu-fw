#!/usr/bin/env python3
"""Offline tests for rcrwatch.py (no root, no USB, no files). Run: python3 -I tools/test_rcrwatch.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rcrwatch as W                  # noqa: E402
import test_regwrite as T            # noqa: E402  (FakeDev)


class RcrWatch(unittest.TestCase):

    class Scripted:
        """Scripted RCR values for consecutive reads. One loop iteration of watch() reads
        three times: the poll, the old value inside write_register, and the read-back."""

        def __init__(self, reads):
            self.reads = list(reads)
            self.writes = []

        def read(self, addr, width):
            return self.reads.pop(0).to_bytes(4, 'little')

        def write(self, addr, data):
            self.writes.append(int.from_bytes(data, 'little'))

    def clocks(self):
        t = [0.0]

        def now():
            return t[0]

        def sleep(s):
            t[0] += s
        return now, sleep

    def test_sets_bit_after_each_driver_write(self):
        a, b, c = 0x7000600e, 0x700060ce, 0x7000600f
        dev = self.Scripted([a, a, c, b, b, b + 1, a, a, c, b, b, b + 1, a, a, c])
        now, sleep = self.clocks()
        logged = []
        n = W.watch(dev, 0.5, logged.append, 0.1, now, sleep)     # loops at t = 0, .1, .2, .3, .4
        self.assertEqual(n, 5)
        self.assertEqual(dev.writes, [0x7000600f, 0x700060cf, 0x7000600f, 0x700060cf, 0x7000600f])
        self.assertEqual(dev.reads, [])
        self.assertEqual(len(logged), 10)                           # a WRITE and a DONE line per write

    def test_leaves_a_set_bit_alone(self):
        dev = T.FakeDev()                                           # every register reads 0xff
        now, sleep = self.clocks()
        n = W.watch(dev, 0.3, lambda text: None, 0.1, now, sleep)
        self.assertEqual(n, 0)
        self.assertEqual(dev.writes, [])

    def test_only_bit_0_is_changed_and_the_write_is_logged(self):
        dev = T.FakeDev()
        dev.mem[0x608:0x60c] = (0x700060ce).to_bytes(4, 'little')
        logged = []
        now, sleep = self.clocks()
        n = W.watch(dev, 0.05, logged.append, 0.1, now, sleep)      # exactly one read
        self.assertEqual(n, 1)
        self.assertEqual(dev.writes, [(0x608, (0x700060cf).to_bytes(4, 'little'))])
        self.assertTrue(any('old=0x700060ce new=0x700060cf' in line for line in logged), logged)

    def test_unreadable_register_is_left_alone(self):
        class Blind:
            writes = 0

            def read(self, addr, width):
                return b''
            def write(self, addr, data):
                Blind.writes += 1
        now, sleep = self.clocks()
        n = W.watch(Blind(), 0.2, lambda text: None, 0.1, now, sleep)
        self.assertEqual(n, 0)
        self.assertEqual(Blind.writes, 0)


if __name__ == '__main__':
    unittest.main()
