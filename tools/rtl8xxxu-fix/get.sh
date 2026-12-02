#!/bin/sh
# get.sh - fetch the rtl8xxxu sources of the running kernel's version, exactly as the Pi's
# installed build script (doorcam pi/rtl8xxxu-build.sh) does, into two new directories:
#   stock/    unchanged
#   patched/  a copy, for the one-line change of the control build (done by patch.py)
# Usage: sh get.sh DESTDIR
set -e
DEST=$1
KVER=$(uname -r)
TAG=v${KVER%%+*}
SRC=https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git/plain/drivers/net/wireless/realtek/rtl8xxxu
mkdir -p "$DEST/stock" "$DEST/patched"
for f in core.c 8188e.c 8188f.c 8192c.c 8192e.c 8192f.c 8710b.c 8723a.c 8723b.c regs.h rtl8xxxu.h; do
    if [ ! -s "$DEST/stock/rtl8xxxu_$f" ] || ! head -c 200 "$DEST/stock/rtl8xxxu_$f" | grep -q -v '^<!DOCTYPE'; then
        curl -fsS -o "$DEST/stock/rtl8xxxu_$f" "$SRC/$f?h=$TAG"
    fi
done
cp "$DEST"/stock/* "$DEST/patched/"
sha256sum "$DEST"/stock/* > "$DEST/stock.sha256"
ls -la "$DEST/stock"
head -n 3 "$DEST/stock/rtl8xxxu_core.c"
