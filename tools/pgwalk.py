#!/usr/bin/env python3
"""pgwalk.py - read the bytes of a kernel function's text as the kernel is running it.

For a virtual address (e.g. a module function's address from /proc/kallsyms; module text is
vmalloc'ed, not identity-mapped) walk the kernel's page tables through /dev/mem and read the
physical page. 32-bit ARM without LPAE, two levels: first-level descriptor at va >> 20 in the kernel's
table (init_mm->pgd), then - if it is a coarse table - the second-level entry at (va >> 12) & 0xff
in that 1 KiB table; physical page = pte & 0xfffff000. Read-only.

Usage: sudo python3 -I pgwalk.py SYMBOL [--offset 0x64] [--length 32]
"""
import argparse
import re
import struct


def kallsyms():
    out = {}
    with open('/proc/kallsyms') as f:
        for line in f:
            p = line.split()
            if len(p) >= 3:
                out.setdefault(p[2], int(p[0], 16))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('symbol')
    ap.add_argument('--offset', default='0')
    ap.add_argument('--length', type=int, default=32)
    ap.add_argument('--page-offset', default='0xc0000000', help='PAGE_OFFSET, to map swapper_pg_dir to a physical address')
    a = ap.parse_args()
    ks = kallsyms()
    if a.symbol not in ks:
        raise SystemExit('symbol %s not in kallsyms' % a.symbol)
    va = ks[a.symbol] + int(a.offset, 16)
    po = int(a.page_offset, 16)
    with open('/dev/mem', 'rb') as m:
        def rd32(phys):
            m.seek(phys)
            return struct.unpack('<I', m.read(4))[0]
        if 'swapper_pg_dir' in ks:
            pgd_phys = ks['swapper_pg_dir'] - po
            pgd_src = 'swapper_pg_dir'
        elif 'init_mm' in ks:
            # init_mm is the kernel's own mm (identity-mapped data). Its pgd pointer is not the first member
            # on this kernel (Dec 2: the 7th word, 0xc0004000); take the first word in its head that is a
            # 16 KiB-aligned kernel address.
            pgd_phys = None
            for i in range(64 // 4):
                w = rd32(ks['init_mm'] - po + i * 4)
                if po <= w < po + (64 << 20) and w & 0x3fff == 0:
                    pgd_phys = w - po
                    break
            if pgd_phys is None:
                raise SystemExit('no page-table pointer found in init_mm')
            pgd_src = 'init_mm->pgd'
        else:
            raise SystemExit('neither swapper_pg_dir nor init_mm is in kallsyms')
        # classic two-level format: the first-level descriptor is at index va >> 20 (2048 of 2 MiB);
        # a coarse table (bit 0) has 256 four-byte entries of 4 KiB pages each
        pgd = 0
        desc1 = rd32(pgd_phys + (va >> 20) * 4)
        if desc1 & 2:                       # a 1 MiB section
            pte = 0
            page = desc1 & 0xfff00000
        elif desc1 & 1:                     # a coarse page table
            pte = rd32((desc1 & ~0x3ff) + ((va >> 12) & 0xff) * 4)
            if not pte & 2:
                raise SystemExit('pte %#x is not a valid page entry' % pte)
            page = pte & 0xfffff000
        else:
            raise SystemExit('first-level descriptor %#x is neither a section nor a page table' % desc1)
        pmd = desc1
        phys = page | (va & 0xfff)
        m.seek(phys)
        data = m.read(a.length)
    print('%s at virtual %#x (+%#x): pgd %#x, pmd %#x, pte %#x' % (a.symbol, ks[a.symbol], int(a.offset, 16), pgd, pmd, pte))
    print('physical address of the text: %#x (page %#x); page-table base from %s: %#x' % (phys, page, pgd_src, pgd_phys))
    print('bytes: ' + data.hex(' '))
    for i in range(0, min(a.length, len(data) - 3), 4):
        w = int.from_bytes(data[i:i + 4], 'little')
        note = ''
        if w & 0x0fe0f000 == 0x02800000:
            imm12 = w & 0xfff
            imm = (imm12 & 0xff) >> ((imm12 >> 8) * 2) | ((imm12 & 0xff) << (32 - (imm12 >> 8) * 2) if imm12 >> 8 else 0)
            note = 'add r%d, r%d, #%d' % ((w >> 12) & 15, (w >> 16) & 15, imm)
        print('  +%#05x  %08x  %s' % (int(a.offset, 16) + i, w, note))


if __name__ == '__main__':
    main()
