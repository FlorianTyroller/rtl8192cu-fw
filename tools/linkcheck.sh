#!/bin/sh
# linkcheck.sh - is the stick still serving its link, and do the registers a lost read can corrupt
# still hold sane values? Read-only (the read tools only). For watching the scan-load experiment.
W=/home/florian/wedge-tools
H=/var/log/wifi-calmond/health.log
GW=$(ip -4 route show default | awk '{print $3; exit}')
date +'%T'
echo "logger (last 4): "
tail -n 4 $H | awk '{print "  " strftime("%H:%M:%S", $1), $2 ? "assoc " : "NOASSOC", $3, $6, $7}'
up=$(cat /sys/class/net/wlan0/operstate)
echo "wlan0 operstate: $up   address: $(ip -4 -br addr show wlan0 | awk '{print $3}')"
if ping -c 4 -W 2 -I wlan0 $GW >/dev/null 2>&1; then echo "pings through wlan0: ok (4 of 4)"; else echo "pings through wlan0: FAILED ($(ping -c 4 -W 2 -I wlan0 $GW 2>/dev/null | grep -o '[0-9]* received'))"; fi
echo "smartlights: HTTP $(curl -s -o /dev/null -m 5 -w '%{http_code}' http://127.0.0.1:8080/ 2>/dev/null)"
echo "registers:"
python3 -I $W/regread.py 0884:4 0E08:4 0800:4 0900:4 086C:4 0838:4 0824:4 2>/dev/null | grep 'reg 0x'
python3 -I $W/rfread.py --regs 18:19 2>/dev/null | tail -n 2
echo "journal, wlan0 events of the last 12 minutes:"
journalctl --since "-12min" --no-pager -o short-iso 2>/dev/null | grep -E "wlan0" | grep -v "ECSA IE" | tail -n 6 | cut -c1-140
