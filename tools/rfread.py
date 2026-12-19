#!/usr/bin/env python3
"""Read RTL8188CU/8192CU RF (radio) registers over USB, path A.

RF registers are not memory-mapped; the chip exposes them through the
baseband's 3-wire interface. This tool repeats exactly the sequence the
kernel driver uses (rtl8xxxu_read_rfreg in rtl8xxxu_core.c):

  1. read REG_FPGA0_XA_HSSI_PARM2 (0x0824)
  2. write it back with EDGE_READ (bit 31) cleared
  3. write it with the RF address in bits 23..30 and EDGE_READ set
  4. write the step-2 value with EDGE_READ set again
  5. read the result from 0x08B8 (HSPI readback) if 0x0820 bit 8 (PI
     mode) is set, else from 0x08A0 (LSSI readback); low 20 bits

so it writes 0x0824 only, the same values the driver writes thousands
of times a minute while scanning, and restores the original 0x0824
value at the end. It can race the driver's own RF reads; run --passes 2
and compare. Needs root.

More than one register is refused while the driver may be scanning
(2026-12-19, after the wedge run of Dec 18): the sequences of this tool
and the driver's then interleave, the driver reads the readback of
another RF register and writes what it read into RF6052_REG_MODE_AG
(0xF4401 -> 0xFFC01, 0xFF701, 0xF7401 on Dec 18;
~/wedge-captures/20261218-0808-wedge/README.txt, "Slip"). The tool reads
REG_RCR (0x0608) twice, a second apart, and goes on only when both
readings have bits 6-7 set (RCR_CHECK_BSSID_MATCH, RCR_CHECK_BSSID_BEACON:
the driver clears them around every scan, rtl8xxxu_configure_filter,
rtl8xxxu_core.c:6965-6968). One register (--regs N:N+1) is always read:
a racing read of one register changes 0x0824 only, which the driver
rewrites. A scan that begins right after the check is not caught.

Usage: sudo python3 -I rfread.py [--passes N] [--regs 00:40]
"""
import argparse
import ctypes
import fcntl
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regread                                   # noqa: E402

HSSI_PARM1, HSSI_PARM2 = 0x0820, 0x0824
LSSI_READBACK, HSPI_READBACK = 0x08A0, 0x08B8
EDGE_READ = 1 << 31
ADDR_SHIFT, ADDR_MASK = 23, 0x7F800000
PI_MODE = 1 << 8


def read32(fd, reg):
    d = regread.ctrl_read(fd, reg, 4)
    if len(d) != 4:
        raise OSError(f'short read at 0x{reg:04X}')
    return int.from_bytes(d, 'little')


# Hard limit (project rules): the eFuse / EEPROM registers are never written by any tool.
# REG_EFUSE_CTRL 0x0030 and REG_EFUSE_TEST 0x0034, REG_EFUSE_ACCESS 0x00cf (rtl8xxxu_regs.h).
NEVER_WRITE = tuple(range(0x0030, 0x0038)) + (0x00cf,)

# The scan guard: REG_RCR (rtl8xxxu_regs.h:748), bits 6-7 = RCR_CHECK_BSSID_MATCH BIT(6) and
# RCR_CHECK_BSSID_BEACON BIT(7) (rtl8xxxu_regs.h:757-758). The driver clears them around every scan
# and sets them again at its end (rtl8xxxu_configure_filter, rtl8xxxu_core.c:6965-6968): without
# them the driver may be in a scan. Readings that must all show the bits, and the pause between them.
REG_RCR = 0x0608
RCR_BSSID_FILTER = 0xC0
IDLE_READS = 2
IDLE_GAP = 1.0


def write32(fd, reg, val):
    """One 32-bit MAC register write. Refuses the eFuse/EEPROM registers."""
    if any(reg <= a < reg + 4 for a in NEVER_WRITE):
        raise PermissionError('rfread never writes 0x0030-0x0037 or 0x00cf (eFuse/EEPROM)')
    data = ctypes.create_string_buffer(val.to_bytes(4, 'little'), 4)
    ct = regread.CtrlTransfer(0x40, 0x05, reg, 0, 4, 2000, ctypes.addressof(data))
    fcntl.ioctl(fd, regread.REQ_NEW, ct)


def rf_read(fd, reg):
    hssia = read32(fd, HSSI_PARM2)
    val = (hssia & ~ADDR_MASK) | (reg << ADDR_SHIFT) | EDGE_READ
    hssia &= ~EDGE_READ
    write32(fd, HSSI_PARM2, hssia)
    time.sleep(0.00001)
    write32(fd, HSSI_PARM2, val)
    time.sleep(0.0001)
    write32(fd, HSSI_PARM2, hssia | EDGE_READ)
    time.sleep(0.00001)
    pi = read32(fd, HSSI_PARM1) & PI_MODE
    return read32(fd, HSPI_READBACK if pi else LSSI_READBACK) & 0xFFFFF, bool(pi)


def driver_idle(fd):
    """(idle, last RCR): RCR read IDLE_READS times IDLE_GAP s apart; idle when every reading has
    bits 6-7 set. Stops at the first reading without them."""
    last = None
    for n in range(IDLE_READS):
        if n:
            time.sleep(IDLE_GAP)
        last = read32(fd, REG_RCR)
        if last & RCR_BSSID_FILTER != RCR_BSSID_FILTER:
            return False, last
    return True, last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--passes', type=int, default=2)
    ap.add_argument('--regs', default='00:40', help='HEX start:end (end exclusive)')
    a = ap.parse_args()
    start, end = (int(x, 16) for x in a.regs.split(':'))
    path, v, p = regread.find_device(None, None)
    if not path:
        sys.exit('no stick found')
    fd = os.open(path, os.O_RDWR)
    if end - start > 1:
        idle, rcr = driver_idle(fd)
        if not idle:
            os.close(fd)
            sys.exit('refused: %d RF registers while the driver may be scanning (REG_RCR reads 0x%08X: '
                     'bits 6-7 not set in %d readings %d s apart). Read one register at a time '
                     '(--regs N:N+1), or wait until the driver is idle.'
                     % (end - start, rcr, IDLE_READS, IDLE_GAP))
    orig = read32(fd, HSSI_PARM2)
    print(f'device {path} {v}:{p}  HSSI_PARM2 at start = 0x{orig:08X}')
    try:
        results = []
        for n in range(a.passes):
            row = {}
            for reg in range(start, end):
                row[reg], pi = rf_read(fd, reg)
            results.append(row)
            print(f'pass {n + 1} done (readback via {"HSPI" if pi else "LSSI"})')
    finally:
        write32(fd, HSSI_PARM2, orig)
        os.close(fd)
    print('RF path A   ' + '  '.join(f'pass{n + 1}' for n in range(a.passes)) + '   agree')
    for reg in range(start, end):
        vals = [r[reg] for r in results]
        print(f'  RF 0x{reg:02X}  ' + '  '.join(f'{x:05X}' for x in vals)
              + ('   yes' if len(set(vals)) == 1 else '   NO'))


if __name__ == '__main__':
    main()
