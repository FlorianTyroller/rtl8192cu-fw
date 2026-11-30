#!/bin/sh
# regdump.sh - one snapshot of the stick for the healthy baseline: time, uptime,
# link state, a full MAC register dump (regread.py) and RF path A (rfread.py).
#
# Why: the wedged register dumps were taken 23 h to 4 days after a driver load,
# and no healthy dump was older than 17.6 h, so "differs wedged vs healthy" could
# not be separated from "differs young vs old". Run every 3 h from a transient
# timer (wifi-regdump, see agent/STATE.md) the snapshots give a healthy dump of
# the same driver session from shortly before any natural onset.
#
# Reads only, except that rfread.py writes 0x0824, the register the driver itself
# writes for every RF access. Output: /var/log/wifi-calmond/controls/dump-TIME.txt
D=/var/log/wifi-calmond/controls; mkdir -p $D
f=$D/dump-$(date +%Y%m%d-%H%M).txt
{
    date -Is; cat /proc/uptime
    /usr/sbin/iw dev wlan0 link | head -3; /usr/sbin/iw dev wlan0 info | grep channel
    python3 -I /usr/local/sbin/regread.py --dump 0000:1000
    python3 -I /usr/local/sbin/rfread.py --passes 3
    vcgencmd measure_temp
} >> $f 2>&1
echo "written $f"
