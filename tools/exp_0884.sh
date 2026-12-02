#!/bin/sh
# exp_0884.sh - control for the beacon rate since the AP's channel switch (review 1, C9):
# the driver wrote REG_FPGA0_ANALOG2 (0x0884) = 0x00000400 at Dec 1 19:41:21 after a lost read
# (its init value is 0x000004D5). Restore the init value with the logged write tool.
# The beacon rate before and after is read from the logger's health log (healthwin.py here).
# Read-only apart from that one write.
W=/home/florian/wedge-tools
LOG=/var/log/wifi-calmond/health.log
echo "before: last 12 logger samples (time, assoc, beacon/s, rxpkt/s, blossom, sig):"
tail -n 12 $LOG | awk '{print "  " strftime("%H:%M:%S", $1), $2, $3, $4, $6, $7}'
echo "median beacon/s of the last 60 samples: $(tail -n 60 $LOG | awk '{sub("beacon/s=", "", $3); print $3}' | sort -n | awk '{a[NR] = $1} END {print (NR % 2) ? a[(NR + 1) / 2] : (a[NR / 2] + a[NR / 2 + 1]) / 2}')"
echo "last logger line before the write: $(tail -n 1 $LOG | awk '{print $1}')"
date +"%T  --- restore 0x0884 to its init value with the write tool (logged):"
python3 -I $W/regwrite.py --write 0884:4=000004D5 --expect 00000400 --log /var/log/wifi-regwrite.log
date +%"T  --- done"
