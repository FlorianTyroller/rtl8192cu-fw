#!/bin/sh
# remote-interrogate-1626.sh - read-only interrogation of the stick wedged on 2026-12-02 at about
# 16:26:00 (during the second scan-load hour, on the unmodified driver).
# From ~/wedge-captures/20261201-0107-wedge/remote-interrogate.sh, shortened (two register dumps
# 30 s apart, 30 s of netdev counters) because the repair is to follow at once; journal window =
# this onset (16:20 .. 16:36). No bss_flush. rfread.py / regread.py refuse the eFuse registers.
# Writes no register except 0x0824 by rfread.py (the register every RF access writes).
# 2026-12-18 (wedge of 07:34): the step "rfread.py --passes 3" reads the whole RF range in three
# passes and takes about 8 s on the Pi 1. With the driver scanning at the same time (a wedged
# stick in its reconnect attempts changes the channel every 330 ms) the tool's 0x0824 sequences
# interleave with the driver's own RF reads: the driver read the readback of other RF registers
# and wrote what it read into MODE_AG (0xF4401 -> 0xFFC01, 0xFF701, 0xF7401; modeag.log 08:10:49
# to 08:10:52 of that day; ~/wedge-captures/20261218-0808-wedge/README.txt, "Slip"). While the
# driver may be scanning, read RF 0x18 only (rfread.py --regs 18:19); a pass over the whole range
# only when the driver is idle (RCR 700060CE over several seconds, or no channel writes).
# 2026-12-19: rfread.py now refuses more than one register unless REG_RCR shows bits 6-7 in two
# readings a second apart (tools/test_rfread.py); the step below can stay: on a scanning driver it
# writes its refusal into 17-rf-wedged.txt instead of a pass.
# Prints a gzipped tar of /tmp/wedge-int on stdout.
s(){ sudo -n "$@"; }
R=/tmp/wedge-int; rm -rf $R; mkdir -p $R
REG=/usr/local/sbin/regread.py
date -Is > $R/00-time.txt
s python3 -I $REG 01C4:2 01CC 0130:4 0134:4 0136 013C:4 0522 0608:4 06A0:2 06A2:2 06A4:2 0284:4 0100:2 0004:4 0011 0015 0024:4 0028:4 0080:4 00F0:4 0884:4 0E08:4 04E8:2 0484 001D 0610:6 0618:6 06A0:6 > $R/01-priority-regs-A.txt 2>&1
s python3 -I /home/florian/wedge-tools/rfread.py --passes 3 > $R/17-rf-wedged.txt 2>&1
/usr/sbin/iw dev wlan0 link >> $R/17-rf-wedged.txt 2>&1
for n in 1 2; do s python3 -I $REG --dump 0000:1000 > $R/02-dump-wedged-$n.txt 2>&1; date -Is >> $R/02-dump-times.txt; [ $n -lt 2 ] && sleep 30; done
s python3 -I $REG 01C4:2 01CC 0134:4 0136 0284:4 0884:4 0E08:4 0824:4 0820:4 > $R/03-priority-regs-B.txt 2>&1
for i in 1 2 3 4 5 6 7 8 9 10; do s python3 -I $REG 01C4:2 | grep reg; sleep 0.5; done > $R/04-heartbeat-samples.txt 2>&1
{ cat /sys/class/net/wlan0/statistics/{rx_packets,tx_packets,rx_errors,tx_errors,rx_dropped,tx_dropped}; sleep 30; echo ---30s; cat /sys/class/net/wlan0/statistics/{rx_packets,tx_packets,rx_errors,tx_errors,rx_dropped,tx_dropped}; } > $R/05-netdev-stats.txt 2>&1
/usr/sbin/iw dev wlan0 info > $R/06-iw-info.txt 2>&1; /usr/sbin/iw dev wlan0 station dump >> $R/06-iw-info.txt 2>&1
/usr/sbin/iw dev wlan0 scan dump > $R/07-scan-dump.txt 2>&1
s sh -c 'ls -R /sys/kernel/debug/ieee80211/ 2>/dev/null | head -80; for f in /sys/kernel/debug/ieee80211/phy*/statistics/* /sys/kernel/debug/ieee80211/phy*/queues /sys/kernel/debug/ieee80211/phy*/netdev:wlan0/*; do [ -f "$f" ] && echo "== $f" && head -c 2000 "$f"; done' > $R/09-debugfs.txt 2>&1
s dmesg -T > $R/10-dmesg.txt 2>&1
lsusb -t > $R/11-usb.txt 2>&1; cat /sys/bus/usb/devices/1-1.3/power/{control,runtime_status} >> $R/11-usb.txt 2>&1
cat /proc/net/wireless > $R/12-proc-wireless.txt 2>&1
s wpa_cli -i wlan0 status > $R/13-wpa.txt 2>&1
vcgencmd get_throttled > $R/15-pi.txt; vcgencmd measure_temp >> $R/15-pi.txt; uptime >> $R/15-pi.txt
lsmod | grep -E "rtl|mac80211|cfg80211" > $R/16-modules.txt; cat /sys/module/rtl8xxxu/parameters/* >> $R/16-modules.txt 2>&1
sha256sum /lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko >> $R/16-modules.txt 2>&1
date -Is >> $R/00-time.txt
s python3 -I $REG 06B8 001D 0403 040B 013C 0126 0884:4 0E08:4 0608:4 0610:6 0618:6 06A0:6 0522 0100:2 0824:4 08B8:4 > $R/18-candidates.txt 2>&1
s journalctl --no-pager -o short-iso --since "2026-12-02 16:20" --until "2026-12-02 16:36" > $R/19-journal-onset.txt 2>&1
s sh -c 'ls -la --time-style=full-iso /var/log/wifi-calmond/events/ /var/log/wifi-calmond/events/20261202-162600/ /var/log/usbmon-wifi.log*; cat /var/log/wifi-calmond/events/20261202-162600/done.txt' > $R/22-file-list.txt 2>&1
cat /var/log/wifi-calmond/scanload.log | tail -n 40 > $R/23-scanload-tail.txt 2>&1
cp /var/log/wifi-calmond/modeag.log /var/log/wifi-calmond/markers.log $R/ 2>/dev/null
date -Is >> $R/00-time.txt
tar czf - -C /tmp wedge-int
s rm -rf $R
