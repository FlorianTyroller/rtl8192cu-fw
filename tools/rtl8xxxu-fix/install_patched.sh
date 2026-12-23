#!/bin/sh
# install_patched.sh - put the control build (usb_buf aligned away from mutex) in place of the running
# module and reload the driver. The module that was running is kept next to the build as
# rtl8xxxu-stock.ko; restore_stock.sh puts it back.
set -e
KVER=$(uname -r)
D=/home/florian/wedge-tools/rtl8xxxu-build
UPD=/lib/modules/$KVER/updates/rtl8xxxu.ko
echo "== before: $(date +'%T')"
sha256sum $UPD
if [ ! -f $D/rtl8xxxu-stock.ko ]; then
    cp -a $UPD $D/rtl8xxxu-stock.ko
    echo "kept the running module as $D/rtl8xxxu-stock.ko"
fi
sha256sum $D/rtl8xxxu-stock.ko $D/build-patched/rtl8xxxu.ko
if cmp -s $UPD $D/rtl8xxxu-stock.ko; then
    echo "the running module is the stock build; installing the control build"
    install -m 644 $D/build-patched/rtl8xxxu.ko $UPD
else
    echo "the installed file is not the stock build; not overwriting anything"; exit 1
fi
depmod $KVER
sha256sum $UPD
echo "== reload: $(date +'%T')"
modprobe -r rtl8xxxu || true
sleep 2
modprobe rtl8xxxu
echo "== waiting for the link"
n=0
while [ $n -lt 90 ]; do
    if ip -4 -br addr show wlan0 2>/dev/null | grep -q -E '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/'; then
        break
    fi
    if ! ip link show wlan0 >/dev/null 2>&1 && [ $((n % 10)) = 0 ] && [ $n -gt 5 ]; then
        nmcli connection up "$(nmcli -t -f NAME,TYPE connection show | awk -F: '$2=="802-11-wireless"{print $1; exit}')" >/dev/null 2>&1 || true
    fi
    sleep 2
    n=$((n + 2))
done
echo "== link waited $n s: $(date +%T)"
readlink /sys/class/net/wlan0/device/driver/module
ip -4 -br addr show wlan0
dmesg | grep -i -E "rtl8xxxu|usb 1-1" | tail -n 8
journalctl -k --since "-3min" --no-pager -o short-iso | grep -E "send auth|authenticated|associated|firmware" | tail -n 6 | cut -c1-150
sh /home/florian/wedge-tools/linkcheck.sh
