#!/bin/sh
# trial.sh SECONDS - run the scan trigger for SECONDS seconds (transient unit wedge-scanload-trial,
# which ends by itself) and keep the capture lines of that period in /home/florian/wedge-tools/trial/.
S=${1:-150}
L=/var/log/usbmon-wifi.log
O=/home/florian/wedge-tools/trial
mkdir -p $O
if systemctl is-active --quiet wedge-scanload-trial 2>/dev/null; then
    echo "wedge-scanload-trial is already running"; exit 1
fi
if [ $(stat -c %s $L) -gt 18000000 ]; then
    echo "capture file is close to rotation ($(stat -c %s $L) bytes): not now"; exit 1
fi
n0=$(wc -l < $L)
cp $L $O/snap0
date +'trial start %T'
systemd-run --unit=wedge-scanload-trial -p RuntimeMaxSec=$((S + 60)) --collect /bin/sh /home/florian/wedge-tools/scanload.sh 5 $S
sleep $((S + 30))
date +'trial end   %T'
echo "unit: $(systemctl is-active wedge-scanload-trial 2>&1)"
ls -la --time-style=+%T $L
if [ $(wc -l < $L) -ge $n0 ]; then
    tail -n +$((n0 + 1)) $L > $O/trial.txt
    echo "capture lines of the trial: $(wc -l < $O/trial.txt) (from line $n0 of the live file)"
else
    echo "the live capture file was rotated during the trial; lines before the rotation:"; ls -la --time-style=+%T $L.1.gz 2>&1
fi
chmod -R a+rX $O
tail -n 12 /var/log/wifi-calmond/scanload.log
