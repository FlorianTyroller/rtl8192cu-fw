#!/bin/sh
# watch.sh [SECONDS] - wait, then one status block for the scan-load experiment:
# link (logger, pings, smartlights, the registers a lost read can corrupt), the scan trigger's last
# requests, the load unit's state. Prints "WEDGE?" when the logger sees no beacons or pings fail.
W=/home/florian/wedge-tools
sleep ${1:-1}
sh $W/linkcheck.sh
echo "scanload: $(systemctl is-active wedge-scanload 2>&1); last requests: $(grep -c ' request ' /var/log/wifi-calmond/scanload.log 2>/dev/null) in total; $(tail -n 1 /var/log/wifi-calmond/scanload.log 2>/dev/null)"
b=$(tail -n 3 /var/log/wifi-calmond/health.log | awk '{sub("beacon/s=", "", $3); print $3}' | sort -n | head -n 1)
if [ -z "$b" ]; then echo "WEDGE? no logger samples"; fi
if [ "$(echo "$b < 1.0" | bc 2>/dev/null || echo 0)" = 1 ]; then echo "WEDGE? beacons $b/s"; fi
if ! ping -c 3 -W 2 -I wlan0 $(ip -4 route show default | awk '{print $3; exit}') >/dev/null 2>&1; then echo "WEDGE? pings through wlan0 fail"; fi
ls -la --time-style=+%H:%M:%S /var/log/usbmon-wifi.log* | awk '{print $5, $6, $7}' | tail -n 10
