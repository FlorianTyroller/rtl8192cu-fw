import unittest

import assocsplit as A


def submit(t, register='0800', length=4, device='1:013'):
    return f'id {t} S Ci:{device}:0 s c0 05 {register} 0000 {length:04x} {length} <'


class Exposure(unittest.TestCase):
    def test_dump_and_other_device_excluded(self):
        lines = [submit(1, '01cc', 1)] * 100
        lines += [submit(2, length=8), submit(3), submit(4, device='1:012')]
        self.assertEqual(A.count(lines, '1:013')['associated'],
                         dict(mailbox=100, read4=1, other=1))

    def test_wrap_and_cutoff(self):
        lines = [submit(A.WRAP-1), submit(2), 'id 3 C Ci:1:013:0 0 4 = 0040bf83', submit(4)]
        self.assertEqual(A.count(lines, '1:013', 3)['unassociated']['read4'], 2)
        for data in (lines[:2], lines * 2):
            with self.assertRaises(ValueError):
                A.count(data, '1:013', 3)

    def test_bin_after_wrap(self):
        lines = [submit(A.WRAP-1, '01cc', 1)] * 100 + [submit(2), submit(A.BIN)]
        counts = A.count(lines, '1:013')
        self.assertEqual(counts['associated']['read4'], 1)
        self.assertEqual(counts['unassociated']['read4'], 1)
