#!/bin/sh
# phasecheck.sh [SECONDS] - one short status line after waiting SECONDS (for long experiments):
# time, link (pings through wlan0, smartlights), the three registers a lost read can corrupt,
# RF 0x18, the number of active wedge-* units and the load's request count, the rotated capture files.
W=/home/florian/wedge-tools
GW=$(ip -4 route show default | awk '{print $3; exit}')
sleep ${1:-1}
ok=1
ping -c 3 -W 2 -I wlan0 $GW >/dev/null 2>&1 || ok=0
sl=$(curl -s -o /dev/null -m 5 -w '%{http_code}' http://127.0.0.1:8080/ 2>/dev/null)
r=$(python3 -I $W/regread.py 0884:4 0E08:4 0824:4 2>/dev/null | grep 'reg 0x' | awk '{printf "%s=%s ", $2, $4 $5 $6 $7}')
f=$(python3 -I $W/rfread.py --regs 18:19 2>/dev/null | awk '/RF 0x18/ {print "RF18="$3 $4}')
b=$(tail -n 2 /var/log/wifi-calmond/health.log | awk '{sub("beacon/s=", "", $3); printf "%s ", $3}')
printf '%s pings=%s smartlights=%s beacons/s=%s %s%s wedge-units=%s req=%s reconnects=%s ip=%s\n' "$(date +%T)" "$ok" "$sl" "$b" "$r" "$f" \
    "$(systemctl list-units --state=active --no-legend 'wedge-*' 2>/dev/null | wc -l)" "$(grep -c ' request ' /var/log/wifi-calmond/scanload.log 2>/dev/null)" \
    "$(grep -c ' reconnect ' /var/log/wifi-calmond/scanload.log 2>/dev/null)" "$(ip -4 -br addr show wlan0 | awk '{print $3}')"
ls /var/log/usbmon-wifi.log*.gz | sed 's/.*log\.//' | tr '\n' ' '
echo
