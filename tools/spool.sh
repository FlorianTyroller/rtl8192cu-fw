#!/bin/sh
# spool.sh TAG - copy the rotated capture files (named by their rotation time) and a snapshot of the
# live one into /home/florian/wedge-tools/spool/TAG/ (to be fetched from homesever). Copies only.
T=${1:-misc}
O=/home/florian/wedge-tools/spool/$T
mkdir -p $O
for f in /var/log/usbmon-wifi.log*.gz; do
    b=$(basename "$f")
    case "$b" in *backup*) continue;; esac
    n=usbmon-wifi.log.$(date -r "$f" +%Y%m%d-%H%M%S).gz
    if [ ! -f "$O/$n" ]; then
        cp -a "$f" "$O/$n"
    fi
done
cp /var/log/usbmon-wifi.log "$O/usbmon-wifi.live-$(date +%H:%M:%S | tr -d :)"
cp /var/log/wifi-calmond/scanload.log $O/scanload.log 2>/dev/null
chmod -R a+rX $O
ls -la --time-style=+%H:%M:%S $O | awk '{print $5, $6, $7}'
