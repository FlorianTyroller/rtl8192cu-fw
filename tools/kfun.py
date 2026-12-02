#!/usr/bin/env python3
"""kfun.py - disassemble kernel functions of the running kernel, read through /proc/kcore or /dev/mem.

Read-only: it reads the symbol table (/proc/kallsyms) and the bytes of the named functions from
/proc/kcore (ELF core of kernel memory) or, when that does not exist, from /dev/mem at the
physical address (virtual address - PAGE_OFFSET, the identity mapping of low memory on 32-bit ARM),
writes them under OUTDIR and disassembles them with the system's objdump (ARM). Branch targets
are annotated with the nearest symbol below them, taken from the symbol table, so that calls of
library functions can be read off.

Needs root (kallsyms, kcore and /dev/mem are root-only). Run on the machine whose kernel is wanted.

Usage: sudo python3 -I kfun.py --out DIR [--list REGEX] [--slack 64] [--page-offset C0000000] NAME [NAME ...]
"""
import argparse
import bisect
import os
import re
import struct
import subprocess
import sys


def load_symbols():
    syms = []
    with open('/proc/kallsyms') as f:
        for line in f:
            p = line.split()
            if len(p) >= 3:
                try:
                    syms.append((int(p[0], 16), p[1], p[2]))
                except ValueError:
                    pass
    syms.sort()
    return syms


class Kcore:
    def __init__(self, path):
        self.f = open(path, 'rb')
        ident = self.f.read(16)
        if ident[:4] != b'\x7fELF':
            raise SystemExit('kcore is not ELF')
        self.is64 = ident[4] == 2
        self.le = ident[5] == 1
        e = '<' if self.le else '>'
        self.f.seek(0)
        hdr = self.f.read(64 if self.is64 else 52)
        if self.is64:
            e_type, e_machine = struct.unpack(e + 'HH', hdr[16:20])
            e_phoff = struct.unpack(e + 'Q', hdr[32:40])[0]
            e_phentsize, e_phnum = struct.unpack(e + 'HH', hdr[54:58])
        else:
            e_type, e_machine = struct.unpack(e + 'HH', hdr[16:20])
            e_phoff = struct.unpack(e + 'I', hdr[28:32])[0]
            e_phentsize, e_phnum = struct.unpack(e + 'HH', hdr[42:46])
        self.segs = []
        for i in range(e_phnum):
            self.f.seek(e_phoff + i * e_phentsize)
            ph = self.f.read(e_phentsize)
            if self.is64:
                p_type, p_flags = struct.unpack(e + 'II', ph[0:8])
                p_offset, p_vaddr, p_paddr, p_filesz = struct.unpack(e + 'QQQQ', ph[8:40])
            else:
                p_type, p_offset, p_vaddr, p_paddr, p_filesz = struct.unpack(e + 'IIIII', ph[0:20])
            if p_type == 1:
                self.segs.append((p_vaddr, p_filesz, p_offset))
        self.fmt = e
        self.e_machine = e_machine

    def read(self, addr, size):
        for vaddr, filesz, offset in self.segs:
            if vaddr <= addr and addr + size <= vaddr + filesz:
                self.f.seek(offset + (addr - vaddr))
                return self.f.read(size)
        return None


class DevMem:
    """Kernel low memory through /dev/mem: virtual - PAGE_OFFSET = physical."""

    def __init__(self, page_offset):
        self.f = open('/dev/mem', 'rb')
        self.page_offset = page_offset
        self.segs = [(page_offset, 0x40000000, 0)]
        self.is64 = False
        self.e_machine = 40

    def read(self, addr, size):
        if addr < self.page_offset:
            return None
        self.f.seek(addr - self.page_offset)
        return self.f.read(size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--list', help='only list symbols matching this regular expression')
    ap.add_argument('--slack', type=int, default=64)
    ap.add_argument('--page-offset', default='c0000000', help='PAGE_OFFSET for the /dev/mem fallback (hex)')
    ap.add_argument('names', nargs='*')
    a = ap.parse_args()
    syms = load_symbols()
    addrs = [s[0] for s in syms]
    if a.list:
        rx = re.compile(a.list)
        for ad, typ, name in syms:
            if rx.search(name) and typ in 'tTwW':
                i = bisect.bisect_right(addrs, ad)
                nxt = addrs[i] if i < len(addrs) else ad
                print('%08x %s %6d %s' % (ad, typ, nxt - ad, name))
        return
    os.makedirs(a.out, exist_ok=True)
    byname = {}
    for ad, typ, name in syms:
        if typ in 'tTwW' and name not in byname:
            byname[name] = ad
    import glob
    if os.path.exists('/proc/kcore'):
        kc = Kcore('/proc/kcore')
        src = 'kcore: %d-bit, machine %d, %d load segments' % (64 if kc.is64 else 32, kc.e_machine, len(kc.segs))
    else:
        po = int(a.page_offset, 16)
        if byname.get('_text', 0) < po:
            raise SystemExit('_text (%08x) is not above PAGE_OFFSET %08x: wrong --page-offset' % (byname.get('_text', 0), po))
        kc = DevMem(po)
        head = kc.read(byname['_text'], 64)
        if head is None or len(head) < 64 or head[:8] == b'\x00' * 8:
            raise SystemExit('cannot read the kernel image at _text through /dev/mem')
        src = '/dev/mem (PAGE_OFFSET %08x); first bytes at _text: %s ..' % (po, head[:16].hex())
    print('source:', src, '; %d symbols' % len(syms))

    def nearest(target):
        i = bisect.bisect_right(addrs, target) - 1
        if i < 0:
            return '%08x' % target
        ad, typ, name = syms[i]
        return '%s+0x%x' % (name, target - ad) if target != ad else name

    for name in a.names:
        if name not in byname:
            print('## %s: no such text symbol' % name)
            continue
        ad = byname[name]
        i = bisect.bisect_right(addrs, ad)
        size = (addrs[i] if i < len(addrs) else ad + 4096) - ad
        data = kc.read(ad, size + a.slack)
        if data is None:
            print('## %s at %08x: not in kcore' % (name, ad))
            continue
        fn = os.path.join(a.out, '%08x-%s.bin' % (ad, name))
        with open(fn, 'wb') as f:
            f.write(data)
        cmd = ['objdump', '-D', '-b', 'binary', '-m', 'arm', '--adjust-vma=0x%x' % ad,
               '--start-address=0x%x' % ad, '--stop-address=0x%x' % (ad + size), fn]
        p = subprocess.run(cmd, capture_output=True, text=True)
        out = ['## %s at %08x, %d bytes' % (name, ad, size)]
        for line in p.stdout.splitlines():
            m = re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{8}\s)+)\s*(.*)', line)
            if not m:
                continue
            ins = m.group(3)
            mb = re.match(r'(\S+)(\.\w+)?\s*(.*)', ins)
            txt = '  %8s  %-28s  %s' % (m.group(1) + ':', m.group(2).strip(), ins)
            mt = re.search(r'\b(?:bl|b|blx|bw|bls)?x?\s+(?:\.w\s+)?([0-9a-f]{7,8})\b\s*<', ins) or \
                re.search(r'^\s*(\S+)\s+0x([0-9a-f]{7,8})', ins)
            tm = re.search(r'<([0-9a-f]+)>', ins) or re.search(r'^[a-z.]*\s+0x([0-9a-f]+)\s*$', ins)
            if tm and (mb.group(1).startswith('b') or mb.group(1) in ('bl', 'blx', 'cbz', 'cbnz') or 'pc' in ins):
                try:
                    txt += '    ; ' + nearest(int(tm.group(1), 16))
                except ValueError:
                    pass
            lm = re.search(r'\[pc, #-0x([0-9a-f]+)\]', ins)
            out.append(txt)
        if p.stderr.strip():
            out.append('## objdump: ' + p.stderr.strip()[:300])
        text = '\n'.join(out)
        with open(os.path.join(a.out, '%08x-%s.asm' % (ad, name)), 'w') as f:
            f.write(text + '\n')
        print('wrote %08x-%s.asm (%d bytes)' % (ad, name, size))
    # a compact symbol list for reference
    with open(os.path.join(a.out, 'kallsyms-text.txt'), 'w') as f:
        for ad, typ, name in syms:
            if typ in 'tTwW':
                f.write('%08x %s %s\n' % (ad, typ, name))


if __name__ == '__main__':
    main()
