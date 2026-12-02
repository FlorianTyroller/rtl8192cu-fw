#!/usr/bin/env python3
"""memscan.py - is the control build the code the kernel is running?

Scans the Pi's RAM (through /dev/mem) for a relocation-free window of rtl8xxxu_read32 that
contains the instruction computing the register buffer's address (`add r0, r4, #<offset>` at
.text offset 0x1848 in both builds: 404 in the stock module, 416 in the control build). The
window taken from the patched module file must be found in RAM (the loaded module's text); the
one from the stock file must not. Before the scan the page cache is dropped, so that copies of
the two files on disk do not count. Read-only apart from that. Module text is vmalloc'ed (not
identity-mapped), so a scan is the only way to find it through /dev/mem.

Usage: sudo python3 -I memscan.py STOCK.ko PATCHED.ko [--from 1824] [--to 185c] [--text-off 34]
  --from/--to   window, as offsets in the .text section (objdump addresses)
  --text-off    file offset of the .text section (objdump -h)
"""
import argparse
import re


def window(fn, lo, hi, text_off):
    """The bytes of the .text section from offset lo to hi, as in the file and in the loaded
    module: none of the instructions in this window carries a relocation (both `bl` of the
    function lie outside it)."""
    with open(fn, 'rb') as f:
        data = f.read()
    return data[text_off + lo:text_off + hi]


def ram_ranges():
    out = []
    with open('/proc/iomem') as f:
        for line in f:
            m = re.match(r'\s*([0-9a-f]+)-([0-9a-f]+) : System RAM', line)
            if m:
                out.append((int(m.group(1), 16), int(m.group(2), 16) + 1))
    return out


def scan(needle, ranges, chunk=8 << 20):
    """Physical addresses where needle occurs; the needle may straddle two chunks."""
    hits = []
    with open('/dev/mem', 'rb') as f:
        for lo, hi in ranges:
            pos = lo
            f.seek(lo)
            tail = b''
            tail_at = lo
            while pos < hi:
                n = min(chunk, hi - pos)
                try:
                    data = f.read(n)
                except OSError:
                    pos += n
                    f.seek(pos)
                    tail, tail_at = b'', pos
                    continue
                if not data:
                    break
                buf = tail + data
                start = 0
                while True:
                    i = buf.find(needle, start)
                    if i < 0:
                        break
                    hits.append(tail_at + i)
                    start = i + 1
                keep = min(len(needle) - 1, len(buf))
                tail = buf[len(buf) - keep:] if keep else b''
                tail_at = pos + n - len(tail)
                pos += n
    return hits


def decode_add(word):
    """`add r0, r4, #imm` (ARM data-processing immediate): the 12-bit immediate."""
    cond, rn, rd, imm12 = word >> 28, (word >> 16) & 15, (word >> 12) & 15, word & 0xFFF
    rot, imm8 = (imm12 >> 8) * 2, imm12 & 0xFF
    return cond, rn, rd, (imm8 >> rot) | (imm8 << (32 - rot) if rot else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stock')
    ap.add_argument('patched')
    ap.add_argument('--from', dest='tfrom', default='1824')
    ap.add_argument('--to', dest='tto', default='185c')
    ap.add_argument('--text-off', default='34')
    ap.add_argument('--no-drop', action='store_true')
    a = ap.parse_args()
    lo, hi, toff = int(a.tfrom, 16), int(a.tto, 16), int(a.text_off, 16)
    ws, wp = window(a.stock, lo, hi, toff), window(a.patched, lo, hi, toff)
    print('window: .text offsets %#x..%#x (%d bytes, file offset %#x); bytes that differ between the two files: %d' % (
        lo, hi, hi - lo, toff + lo, sum(1 for x, y in zip(ws, wp) if x != y)))
    for name, w in (('stock', ws), ('patched', wp)):
        k = 0x1848 - lo
        word = int.from_bytes(w[k:k + 4], 'little')
        cond, rn, rd, imm = decode_add(word)
        print('  %s: instruction at %#x is %s = add r%d, r%d, #%d (always cond=%d)' % (
            name, 0x1848, w[k:k + 4].hex(), rd, rn, imm, cond))
    if not a.no_drop:
        with open('/proc/sys/vm/drop_caches', 'w') as f:
            f.write('3\n')
        print('page cache, dentries and inodes dropped')
    ranges = ram_ranges()
    total = sum(hi2 - lo2 for lo2, hi2 in ranges)
    print('System RAM: %s (%d MiB)' % (', '.join('%#x-%#x' % r for r in ranges), total >> 20))
    hs = scan(ws, ranges)
    print('stock window found in RAM: %d time(s) at %s' % (len(hs), [hex(h) for h in hs[:8]]))
    hp = scan(wp, ranges)
    print('patched window found in RAM: %d time(s) at %s' % (len(hp), [hex(h) for h in hp[:8]]))


if __name__ == '__main__':
    main()
