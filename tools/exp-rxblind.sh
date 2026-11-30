#!/bin/sh
# exp-rxblind.sh - provoke a beacon loss on purpose: blind the MAC's receive
# filters for SECONDS, then open them again.
#
# Why: six of the natural onsets began with "associated, then beacons stop,
# then authentication is never answered again". A local nmcli disconnect (the
# control of 2026-11-30 04:00) did not reproduce that. This makes the host see
# the first two steps without touching the AP: with RXFLTMAP0 and RXFLTMAP2 at 0
# the MAC passes no management and no data frame (exactly what the driver writes
# in rtl8xxxu_stop), mac80211 reports beacon loss, wpa_supplicant scans and
# finds nothing, and disconnects. The filters are then written back to 0xFFFF,
# what rtl8xxxu_start writes, if the driver has not done so already.
#
# Register writes go through regwrite.py (refuses eFuse/EEPROM in code, logs
# every write to --log). Run linkmon.sh alongside. Nothing here reloads the
# driver: if the stick does not reconnect, it is wedged and the playbook applies.
#
# Usage (as root): exp-rxblind.sh [SECONDS=10] [LOG=/var/log/wifi-regwrite.log]
S=${1:-10}; LOG=${2:-/var/log/wifi-regwrite.log}
RW="python3 -I /home/florian/wedge-tools/regwrite.py --log $LOG"
open_filters() {
    # 0xFFFF is the driver's own value (rtl8xxxu_start); no --expect, so this
    # also runs after a failed first write or a driver stop/start in between.
    $RW --write 06A0:2=FFFF --write 06A4:2=FFFF
}
echo "$(date -Is) exp-rxblind: closing RX filters for $S s (reg 0x06A0, 0x06A4 = 0)"
logger -t wedge-exp "planned RX filter outage for an experiment (${S}s, not a wedge)"
trap 'open_filters' EXIT INT TERM HUP
$RW --write 06A0:2=0000 --write 06A4:2=0000 --expect FFFF --expect FFFF || { echo "$(date -Is) exp-rxblind: filters not closed, nothing changed"; exit 1; }
sleep "$S"
open_filters
trap - EXIT INT TERM HUP
echo "$(date -Is) exp-rxblind: filters written back; uptime $(cut -d' ' -f1 /proc/uptime) s"
