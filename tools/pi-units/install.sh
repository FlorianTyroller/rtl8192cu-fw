#!/bin/sh
# install.sh - the Pi's monitor units from tools/pi-units (daily runs of 2026-12-24 and 2026-12-26).
# First put the eight files of tools/pi-units on the Pi, one command each (the < must not be forgotten):
#   ssh doorpi 'mkdir -p /home/florian/wedge-tools/pi-units'
#   ssh doorpi 'cat > /home/florian/wedge-tools/pi-units/NAME' < tools/pi-units/NAME
# then, from homesever: ssh doorpi 'sudo -n sh -s' < tools/pi-units/install.sh > out/pi-units-install.txt 2>&1
# Copies the six unit files to /etc/systemd/system and the two scripts to /usr/local/sbin, reloads
# systemd, enables the units (they come back after every reboot) and starts them. All of them only
# read, with one exception: the RF part of the register dump (regdump.sh runs rfread.py --passes 3,
# which writes 0x0824 three times per RF register and restores it; 577 writes in each dump). So
# wifi-regdump is not read-only although its name is of the wifi-* class: see agent/STATE.md (the
# weekly audit of Dec 27 asked that this be said here and that the user decide on the unit).
# To add the scan-cache logger alone (as on 2026-12-26) use install-bsslog.sh.
# Prints file names and checksums, unit states and the reset log (nothing that names a network).
SRC=/home/florian/wedge-tools/pi-units
DST=/etc/systemd/system
UNITS="wifi-rstslog.service wifi-regwatch.service wifi-modeag-log.service wifi-regdump.service wifi-regdump.timer wifi-bsslog.service"
set -e
for f in $UNITS rstslog.py bsslog.py; do
    [ -f "$SRC/$f" ] || { echo "missing $SRC/$f"; exit 1; }
done
for f in $UNITS; do
    install -m 644 -o root -g root "$SRC/$f" "$DST/$f"
done
install -m 755 -o root -g root "$SRC/rstslog.py" /usr/local/sbin/rstslog.py
install -m 755 -o root -g root "$SRC/bsslog.py" /usr/local/sbin/bsslog.py
echo "== checksums (source, then installed)"
sha256sum "$SRC"/rstslog.py /usr/local/sbin/rstslog.py "$SRC"/bsslog.py /usr/local/sbin/bsslog.py | cut -c1-16,65-
for f in $UNITS; do
    a=$(sha256sum "$SRC/$f" | cut -c1-16); b=$(sha256sum "$DST/$f" | cut -c1-16)
    echo "$f $a $b"
done
systemctl daemon-reload
systemctl enable $UNITS 2>&1
systemctl start wifi-rstslog.service wifi-regwatch.service wifi-modeag-log.service wifi-regdump.timer wifi-bsslog.service 2>&1
sleep 4
echo "== states (wifi-rstslog wifi-regwatch wifi-modeag-log wifi-regdump.timer wifi-bsslog)"
systemctl is-active $UNITS 2>&1 | tr '\n' ' '; echo
echo "== failed units"; systemctl --failed --no-legend --no-pager 2>&1
echo "== reset log"; cat /var/log/wifi-calmond/rsts.log 2>&1
echo "== wanted by"
ls -la /etc/systemd/system/local-fs.target.wants/ /etc/systemd/system/multi-user.target.wants/ 2>&1 | grep wifi- | cut -c1-140
ls -la /etc/systemd/system/timers.target.wants/ 2>&1 | grep -E 'wifi-|usbmon' | cut -c1-140
echo "== wifi-* units"
systemctl list-units --all --no-legend --no-pager 'wifi-*' 2>&1 | cut -c1-150
echo "== date"; date -Is
