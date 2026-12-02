#!/bin/sh
# scanload2.sh [INTERVAL] [DURATION] - like scanload.sh (a WiFi scan request about every INTERVAL
# seconds), and: when wlan0 has no IPv4 address (the supplicant dropped the link after a beacon loss
# and did not get it back, as at Dec 2 11:32), ask NetworkManager to activate the connection.
# Nothing else is changed: no reload, no reboot, no register write. One line per request and per
# reconnect in /var/log/wifi-calmond/scanload.log; no network identifiers are logged.
#   sudo systemd-run --unit=wedge-scanload -p RuntimeMaxSec=N --collect /bin/sh scanload2.sh 5 10800
INTERVAL=${1:-5}
DURATION=${2:-10800}
LOG=/var/log/wifi-calmond/scanload.log
CON=$(nmcli -t -f NAME,TYPE connection show | awk -F: '$2 == "802-11-wireless" {print $1; exit}')   # the WiFi connection, by name lookup
end=$(( $(date +%s) + DURATION ))
n=0
r=0
echo "$(date +'%Y-%m-%dT%H:%M:%S%z') scanload start interval=$INTERVAL duration=$DURATION (with reconnect)" >> $LOG
while [ $(date +%s) -lt $end ]; do
    if ! ip -4 -br addr show wlan0 2>/dev/null | grep -q -E '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/'; then
        r=$((r + 1))
        t0=$(date +%s)
        nmcli connection up "$CON" > /dev/null 2>&1
        echo "$(date +'%H:%M:%S') reconnect $r rc=$? took=$(( $(date +%s) - t0 )) s" >> $LOG
        sleep 3
    fi
    t0=$(date +%s)
    nmcli -t -f SIGNAL dev wifi list ifname wlan0 --rescan yes > /tmp/scanload.out 2>/tmp/scanload.err
    rc=$?
    n=$((n + 1))
    echo "$(date +'%H:%M:%S') request $n rc=$rc list=$(wc -l < /tmp/scanload.out) took=$(( $(date +%s) - t0 )) s" >> $LOG
    left=$(( INTERVAL - ($(date +%s) - t0) ))
    [ "$left" -gt 0 ] && sleep "$left"
done
echo "$(date +'%Y-%m-%dT%H:%M:%S%z') scanload end requests=$n reconnects=$r" >> $LOG
