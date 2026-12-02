#!/bin/sh
# repair.sh - the wedge playbook's repair for the fault the scan-load experiment can provoke
# (agent/BACKLOG.md item 1): evidence first, then, if bits 12-19 of RF 0x18 hold anything but the
# healthy values (0x00, or 0x07 right after a driver load), write the register back with those bits
# cleared (mask 0xF00FF: keeps bits 0-11 and 20-23), once, with the logged write tool; then watch
# the link for 90 s. Nothing else is written.
# NOT YET RUN END TO END: the wedge of 2026-12-02 16:25 was repaired by hand (same write) because
# the mask in this script was wrong until then. Run it with a wedged stick before trusting it.
W=/home/florian/wedge-tools
STAMP=$(date +%Y%m%d-%H%M%S)
A=/var/log/wifi-calmond/agent-archive/$STAMP
mkdir -p $A
date +"repair start %T (archive $A)"
cp /var/log/wifi-calmond/modeag.log /var/log/wifi-calmond/markers.log $A/ 2>/dev/null
tail -n 400 /var/log/wifi-calmond/health.log > $A/health-tail.log 2>/dev/null
journalctl --since "-20min" --no-pager -o short-iso > $A/journal-20min.txt 2>/dev/null
cp -a /var/log/usbmon-wifi.log $A/usbmon-wifi.live 2>/dev/null
for f in /var/log/usbmon-wifi.log*.gz; do cp -a "$f" $A/ 2>/dev/null; done
cp /var/log/wifi-calmond/scanload.log $A/ 2>/dev/null
echo "archived: $(ls $A | tr '\n' ' ')"
echo "--- link before:"
sh $W/linkcheck.sh | sed -n '1,5p'
cur=$(python3 -I $W/rfread.py --regs 18:19 2>/dev/null | awk '/RF 0x18/ {print $3}')
echo "RF 0x18 reads $cur"
if [ -z "$cur" ]; then
    echo "could not read RF 0x18 (stick not answering?)"; exit 1
fi
bits=$(( (cur >> 12) & 0xFF ))
if [ "$bits" = 0 ] || [ "$bits" = 7 ]; then
    echo "bits 12-19 of RF 0x18 are $bits (healthy): not the fault this script repairs; nothing written"
    exit 2
fi
# 2026-12-02: the mask was 0xFF00F until today (it would have kept bits 16-19 and cleared bits
# 4-11); the wedge of 16:25 was therefore repaired by hand with the playbook's value
# (current value with bits 12-19 cleared = 0x00401).
new=$(( cur & 0xF00FF ))
printf 'bits 12-19 hold 0x%02X: writing RF 0x18 = 0x%05X\n' "$bits" "$new"
python3 -I $W/rfwrite.py --write 18=$(printf '%05X' $new) --expect $(printf '%05X' $cur) --log /var/log/wifi-regwrite.log
echo "--- watching 90 s"
sleep 90
sh $W/linkcheck.sh
journalctl --since "-3min" --no-pager -o short-iso 2>/dev/null | grep -E "send auth|authenticated|associated|deauth" | tail -n 6 | cut -c1-150
