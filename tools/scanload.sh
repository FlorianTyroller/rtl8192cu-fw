#!/bin/sh
# scanload.sh [INTERVAL] [DURATION] - ask NetworkManager for a WiFi scan on wlan0 about every INTERVAL
# seconds, for DURATION seconds. A scan makes the driver change the channel 26 times (13 channels,
# there and back), i.e. 26 rtl8xxxu_config() calls with about 11 register reads each. Nothing else
# is changed. One line per request in /var/log/wifi-calmond/scanload.log (time, exit status, how
# many access points the list holds); no network identifiers are logged.
# Run as a transient unit so that it ends by itself:
#   sudo systemd-run --unit=wedge-scanload -p RuntimeMaxSec=N --collect /bin/sh scanload.sh 5 2700
INTERVAL=${1:-5}
DURATION=${2:-2700}
LOG=/var/log/wifi-calmond/scanload.log
end=$(( $(date +%s) + DURATION ))
n=0
echo "$(date +'%Y-%m-%dT%H:%M:%S%z') scanload start interval=$INTERVAL duration=$DURATION" >> $LOG
while [ $(date +%s) -lt $end ]; do
    t0=$(date +%s)
    nmcli -t -f SIGNAL dev wifi list ifname wlan0 --rescan yes > /tmp/scanload.out 2>/tmp/scanload.err
    rc=$?
    n=$((n + 1))
    echo "$(date +'%H:%M:%S') request $n rc=$rc list=$(wc -l < /tmp/scanload.out) took=$(( $(date +%s) - t0 )) s" >> $LOG
    left=$(( INTERVAL - ($(date +%s) - t0) ))
    [ "$left" -gt 0 ] && sleep "$left"
done
echo "$(date +'%Y-%m-%dT%H:%M:%S%z') scanload end requests=$n" >> $LOG
