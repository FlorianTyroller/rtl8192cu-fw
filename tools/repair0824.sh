#!/bin/sh
# repair0824.sh - evidence, then one repair: REG_FPGA0_XA_HSSI_PARM2 (0x0824) holds a value the driver
# wrote after a lost read (2026-12-02 11:29-11:32: 0x800004D5 instead of 0x80390004, the value of
# every healthy session: the init table's 0x00390004 plus the read-enable bit the driver sets), and
# with it the stick finds no network. Restore the healthy value with the logged write tool, ask
# NetworkManager to connect, and watch the link. Nothing else is written.
W=/home/florian/wedge-tools
STAMP=$(date +%Y%m%d-%H%M%S)
A=/var/log/wifi-calmond/agent-archive/$STAMP-wedge0824
mkdir -p $A
date +"repair start %T (archive $A)"
python3 -I $W/regread.py --dump 0000:1000 > $A/dump-before.txt 2>&1
python3 -I $W/rfread.py > $A/rf-before.txt 2>&1
python3 -I $W/regread.py 0824:4 0824:4 0884:4 0E08:4 0840:4 > $A/regs-before.txt 2>&1
journalctl --since "-15min" --no-pager -o short-iso > $A/journal-15min.txt 2>/dev/null
tail -n 600 /var/log/wifi-calmond/health.log > $A/health-tail.log
cp /var/log/wifi-calmond/markers.log /var/log/wifi-calmond/scanload.log $A/
cp -a /var/log/usbmon-wifi.log $A/usbmon-wifi.live 2>/dev/null
for f in /var/log/usbmon-wifi.log*.gz; do cp -a "$f" $A/ 2>/dev/null; done
chmod -R a+rX $A
echo "archived in $A: $(ls $A | tr '\n' ' ')"
grep -E "reg 0x" $A/regs-before.txt
echo "--- write 0x0824 = 0x80390004 (logged):"
python3 -I $W/regwrite.py --write 0824:4=80390004 --expect 800004D5 --log /var/log/wifi-regwrite.log
echo "--- connect:"
timeout 75 nmcli connection up "$(nmcli -t -f NAME,TYPE connection show | awk -F: '$2=="802-11-wireless"{print $1; exit}')" 2>&1 | tail -n 2
date +%T
sleep 10
sh $W/linkcheck.sh
python3 -I $W/regread.py 0824:4 0824:4 > $A/regs-after.txt 2>&1
grep "reg 0x" $A/regs-after.txt
journalctl --since "-2min" --no-pager -o short-iso | grep -E "send auth|authenticated|associated|deauth|disconnect|timed out|state change" | tail -n 10 | cut -c1-170
