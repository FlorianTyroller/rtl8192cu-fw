#!/usr/bin/env python3
"""patch.py - the control build's one change, applied to a copy of the kernel.org header.

In rtl8xxxu.h the driver's 4-byte register buffer usb_buf follows usb_buf_mutex at a distance of
12 bytes, so that (structure on a 32-byte boundary: mutex +392, buffer +404) both lie in the cache
line +384..+415. The change puts the buffer on the next cache-line boundary, its own line. Nothing
else changes.

Usage: python3 -I patch.py BUILDDIR
  BUILDDIR/stock/rtl8xxxu_*          the fetched files (get.sh)
  BUILDDIR/patched/rtl8xxxu_*        the same with the changed header
  BUILDDIR/build-patched/            the files under the names the Kbuild file expects + Kbuild
Prints the difference and the header line to expect in the compiled module (usb_buf at +416).
"""
import os
import shutil
import sys

OLD = """	struct mutex usb_buf_mutex;
	union {
		__le32 val32;
		__le16 val16;
		u8 val8;
	} usb_buf;
"""
NEW = """	struct mutex usb_buf_mutex;
	/*
	 * rtl8192cu-fw control build (2026-12-02): on a host without coherent DMA (ARMv6 here)
	 * a thread waiting for usb_buf_mutex writes into the cache line of usb_buf, and the
	 * kernel's DMA unmap cleans that line before it invalidates it, so a register read
	 * that is in flight while another thread waits returns the buffer's old content.
	 * Give the buffer a cache line of its own.
	 */
	union {
		__le32 val32;
		__le16 val16;
		u8 val8;
	} usb_buf ____cacheline_aligned;
"""


def main():
    base = sys.argv[1]
    src = os.path.join(base, 'stock', 'rtl8xxxu_rtl8xxxu.h')
    dst = os.path.join(base, 'patched', 'rtl8xxxu_rtl8xxxu.h')
    text = open(src).read()
    if text.count(OLD) != 1:
        raise SystemExit('expected the usb_buf block exactly once in %s, found %d' % (src, text.count(OLD)))
    if '____cacheline_aligned' not in text:
        print('note: the stock header does not use ____cacheline_aligned elsewhere; it comes from <linux/cache.h>')
    new = text.replace(OLD, NEW)
    with open(dst, 'w') as f:
        f.write(new)
    bdir = os.path.join(base, 'build-patched')
    if os.path.isdir(bdir):
        shutil.rmtree(bdir)
    os.makedirs(bdir)
    for fn in os.listdir(os.path.join(base, 'patched')):
        if fn.startswith('rtl8xxxu_'):
            shutil.copy(os.path.join(base, 'patched', fn), os.path.join(bdir, fn[len('rtl8xxxu_'):]))
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Kbuild'), os.path.join(bdir, 'Kbuild'))
    print('patched header written: %s' % dst)
    print('build directory: %s: %s' % (bdir, ' '.join(sorted(os.listdir(bdir)))))
    a = [l for l in text.splitlines()]
    b = [l for l in new.splitlines()]
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    print('first differing line: %d' % (i + 1))
    for l in b[i:i + 15]:
        print('  ' + l)


if __name__ == '__main__':
    main()
