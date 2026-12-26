#!/bin/sh
# install-bsslog.sh - add the scan-cache logger wifi-bsslog to the Pi (daily run of 2026-12-26).
# First put two files of tools/pi-units on the Pi (the < must not be forgotten), then compare the
# checksums on both sides:
#   ssh doorpi 'cat > /home/florian/wedge-tools/pi-units/bsslog.py' < tools/pi-units/bsslog.py
#   ssh doorpi 'cat > /home/florian/wedge-tools/pi-units/wifi-bsslog.service' < tools/pi-units/wifi-bsslog.service
# then, from homesever: ssh doorpi 'sudo -n sh -s' < tools/pi-units/install-bsslog.sh > out/pi-bsslog-install.txt 2>&1
# Copies the unit file to /etc/systemd/system and bsslog.py to /usr/local/sbin, reloads systemd,
# enables and starts the unit (it comes back after every reboot), waits a minute and shows whether it
# wrote its first line. The logger only reads: NetworkManager's scan cache and the station's signal.
# It leaves the five units of 2026-12-24 alone (install.sh is the complete installer).
# Prints file names, checksums, unit states and the logger's lines (labels, no addresses).
SRC=/home/florian/wedge-tools/pi-units
DST=/etc/systemd/system
set -e
for f in wifi-bsslog.service bsslog.py; do
    [ -f "$SRC/$f" ] || { echo "missing $SRC/$f"; exit 1; }
done
install -m 644 -o root -g root "$SRC/wifi-bsslog.service" "$DST/wifi-bsslog.service"
install -m 755 -o root -g root "$SRC/bsslog.py" /usr/local/sbin/bsslog.py
echo "== checksums (source, then installed)"
sha256sum "$SRC"/wifi-bsslog.service "$DST"/wifi-bsslog.service "$SRC"/bsslog.py /usr/local/sbin/bsslog.py | cut -c1-16,65-
systemctl daemon-reload
systemctl enable wifi-bsslog.service 2>&1
systemctl start wifi-bsslog.service
sleep 70
echo "== states (the nine units of the earlier checks, then wifi-bsslog)"
systemctl is-active wifi-calmond usbmon-wifi smartlights wifi-regwatch wifi-modeag-log wifi-rstslog wifi-regdump.timer wifi-watchdog.timer usbmon-rotate.timer wifi-bsslog.service 2>&1 | tr '\n' ' '; echo
echo "== failed units"; systemctl --failed --no-legend --no-pager 2>&1
echo "== the logger in the journal"; journalctl -u wifi-bsslog.service --no-pager -o short-iso 2>&1 | tail -n 5 | cut -c1-160
echo "== bss.log (all lines)"; cat /var/log/wifi-calmond/bss.log 2>&1 | cut -c1-240 | tail -n 8
echo "== wanted by"; ls -la /etc/systemd/system/multi-user.target.wants/ 2>&1 | grep wifi- | cut -c1-140
echo "== date"; date -Is
