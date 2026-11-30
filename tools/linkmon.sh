#!/bin/sh
# linkmon.sh - timestamped link health of the Pi's WiFi stick, for experiments.
#
# Every INTERVAL seconds: one ping through wlan0 to the gateway (what the
# watchdog does), the station's beacon counter with its rate, and whether
# wlan0 is associated. At the end the kernel's wlan0 and rtl8xxxu lines
# since the start. Reads only. A ping that fails says the data path is
# broken; it does not say which side failed (this driver reports every
# frame as acknowledged).
#
# Usage: linkmon.sh [SECONDS=60] [INTERVAL=5]
# (journalctl -k needs root or membership of systemd-journal)
D=${1:-60}; I=${2:-5}
IW=/usr/sbin/iw
gw=$(ip -4 route show default 2>/dev/null | awk '/default/ {print $3; exit}')
[ -n "$gw" ] || gw=192.168.2.1
t0=$(date +%s); since=$(date -Is); prev=""; prevt=$t0; fails=0; n=0
echo "$(date -Is) linkmon start seconds=$D interval=$I"
while [ $(( $(date +%s) - t0 )) -lt $D ]; do
    now=$(date +%s)
    if ping -c 1 -W 2 -I wlan0 "$gw" >/dev/null 2>&1; then p=ok; else p=FAIL; fails=$((fails + 1)); fi
    n=$((n + 1))
    b=$($IW dev wlan0 station dump 2>/dev/null | awk '/beacon rx/ {print $3; exit}')
    case "$($IW dev wlan0 link 2>/dev/null | sed -n '1p')" in
        Connected*) a=associated;;
        "Not connected"*) a=none;;
        *) a=?;;
    esac
    if [ -n "$b" ] && [ -n "$prev" ]; then
        r=$(awk -v a="$b" -v p="$prev" -v dt="$(( now - prevt ))" 'BEGIN { if (dt > 0) printf "%.1f", (a - p) / dt; else print "-" }')
    else
        r=-
    fi
    echo "$(date -Is) ping=$p assoc=$a beacon_rx=${b:--} beacon/s=$r"
    prev=$b; prevt=$now
    s=$(( I - ( $(date +%s) - now ) )); [ "$s" -gt 0 ] && sleep "$s"
done
echo "$(date -Is) linkmon end: $fails of $n pings failed; kernel wlan0/rtl8xxxu lines since start:"
journalctl -k --since "$since" --no-pager -o short-iso 2>/dev/null | grep -E "wlan0:|rtl8xxxu" | sed -E 's/ doorpi kernel: / /'
