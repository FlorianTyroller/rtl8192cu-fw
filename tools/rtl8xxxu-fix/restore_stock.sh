#!/bin/sh
# restore_stock.sh - put the module that was running before the control build back
# (rtl8xxxu-stock.ko, kept by install_patched.sh) and reload the driver.
set -e
KVER=$(uname -r)
D=/home/florian/wedge-tools/rtl8xxxu-build
UPD=/lib/modules/$KVER/updates/rtl8xxxu.ko
echo "== before: $(date +'%T')"
sha256sum $UPD $D/rtl8xxxu-stock.ko
install -m 644 $D/rtl8xxxu-stock.ko $UPD
depmod $KVER
sha256sum $UPD
echo "== reload: $(date +'%T')"
modprobe -r rtl8xxxu || true
sleep 2
modprobe rtl8xxxu
n=0
while [ $n -lt 90 ]; do
    if ip -4 -br addr show wlan0 2>/dev/null | grep -q -E '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/'; then
        break
    fi
    sleep 2
    n=$((n + 2))
done
echo "== link waited $n s: $(date +%T)"
ip -4 -br addr show wlan0
dmesg | grep -i -E "rtl8xxxu" | tail -n 5
sh /home/florian/wedge-tools/linkcheck.sh
