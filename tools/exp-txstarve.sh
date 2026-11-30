#!/bin/sh
# exp-txstarve.sh - make the AP deauthenticate the stick, by silencing the host.
#
# Why: the onset of 2026-11-25 was a deauth from the AP ("inactivity") 82 s
# after the stick's last answered ping. Two things are unknown: after how long
# the AP drops a silent station, and whether a stick that is re-authenticated
# after such a deauth on a long-loaded driver answers. Both can be measured
# without the AP's help: all IP traffic sourced from wlan0's addresses is sent
# to a blackhole rule, so the stick transmits nothing the AP counts (the driver
# has no power save; only the watchdog pings, which are dropped too). The 802.11
# frames wpa_supplicant injects (authentication, association, EAPOL) do not go
# through IP routing and still go out. The rules are removed as soon as the
# kernel logs a deauth, or after MAXSECONDS.
#
# Changes only policy routing; no register, no driver action. Eth0 is not
# affected (different addresses). Run linkmon.sh alongside.
#
# Usage (as root): exp-txstarve.sh [MAXSECONDS=600]
MAX=${1:-600}
IF=wlan0
rules=""
cleanup() {
    for r in $rules; do
        set -- $r
        ip "$1" rule del priority "$2" from "$3" blackhole 2>/dev/null
    done
    rules=""
    echo "$(date -Is) exp-txstarve: rules removed"
}
echo "$(date -Is) exp-txstarve: blackholing traffic from $IF for up to $MAX s"
logger -t wedge-exp "planned transmission pause for an experiment (up to ${MAX}s, not a wedge)"
since=$(date -Is)
trap 'cleanup' EXIT INT TERM HUP
prio=100
for a in $(ip -4 -o addr show dev $IF scope global | awk '{split($4, s, "/"); print s[1]}') \
         $(ip -6 -o addr show dev $IF scope global | awk '{split($4, s, "/"); print s[1]}') \
         $(ip -6 -o addr show dev $IF scope link | awk '{split($4, s, "/"); print s[1]}'); do
    case "$a" in
        *:*) fam=-6;;
        *) fam=-4;;
    esac
    ip $fam rule add priority $prio from "$a" blackhole && rules="$rules $fam $prio $a"
    prio=$((prio + 1))
done
[ -n "$rules" ] || { echo "$(date -Is) exp-txstarve: no address on $IF, nothing to do"; exit 1; }
t0=$(date +%s)
while [ $(( $(date +%s) - t0 )) -lt $MAX ]; do
    if journalctl -k --since "$since" --no-pager 2>/dev/null | grep -q "wlan0: deauthenticated from"; then break; fi
    sleep 1
done
echo "$(date -Is) exp-txstarve: $(( $(date +%s) - t0 )) s after the rules went in; kernel lines since then:"
journalctl -k --since "$since" --no-pager -o short-iso 2>/dev/null | grep -E "wlan0:" | sed -E 's/ doorpi kernel: / /'
cleanup
trap - EXIT INT TERM HUP
