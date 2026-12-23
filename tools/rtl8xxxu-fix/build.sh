#!/bin/sh
# build.sh BUILDDIR - build the control module (patched/ = usb_buf aligned away from mutex) with the
# kernel headers, exactly as the installed build script does, but WITHOUT installing it.
# Results: BUILDDIR/build-patched/rtl8xxxu.ko. Prints the layout probe for the patched header and
# the offsets the compiled module uses (mutex, buffer) in rtl8xxxu_read32.
set -e
B=$1
python3 -I /home/florian/wedge-tools/rtl8xxxu-build/patch.py "$B"
mkdir -p "$B/probe-patched"
cp "$B/patched/rtl8xxxu_rtl8xxxu.h" "$B/probe-patched/rtl8xxxu.h"
cp "$B/probe_src.c" "$B/probe-patched/probe_src.c"
echo 'obj-m += probe_src.o' > "$B/probe-patched/Kbuild"
( cd "$B/probe-patched" && nice make -C /lib/modules/$(uname -r)/build M="$PWD" modules 2>&1 | grep -E "CC |ERROR|error:" | head -n 4 || true )
echo "--- layout probe with the patched header (mutex, buffer, h2c mutex, size of struct, size of mutex, cache line):"
objdump -s -j .rodata "$B/probe-patched/probe_src.o" | tail -n 2
cd "$B/build-patched"
echo "--- building rtl8xxxu.ko (patched), started $(date +%T)"
nice make -C /lib/modules/$(uname -r)/build M="$PWD" modules 2>&1 | grep -E "CC |LD |ERROR|error:|warning: .*(usb_buf|cacheline)" | head -n 20
echo "--- finished $(date +%T)"
ls -la rtl8xxxu.ko
echo "--- offsets in the compiled module: rtl8xxxu_read32 / read8 / write32"
for f in rtl8xxxu_read8 rtl8xxxu_read16 rtl8xxxu_read32 rtl8xxxu_write8 rtl8xxxu_write16 rtl8xxxu_write32; do
    objdump -d --disassemble=$f rtl8xxxu.ko | grep -E "mutex_lock|mutex_unlock|#392|#404|#416|usb_control_msg" | sed "s/^/  $f: /" | awk '{printf "%s %s %s %s %s\n", $1, $2, $3, $4, $5}' | paste -sd'|'
done
strings rtl8xxxu.ko | grep -E "^srcversion=|^vermagic="
