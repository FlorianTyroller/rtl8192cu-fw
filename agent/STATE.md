# Current state (overwrite, keep short)

Updated: 2026-11-29 (handover)

## Stick
- Healthy since the driver reload on 2026-11-29 15:24.
- Three live wedges so far with the same fingerprint (Nov 10, 25, 28):
  8051 alive, RX works (scans see APs), the AP never answers auth.
  Only a driver reload recovers; `ip link down/up` did not (Nov 29, n=1).

## Running on the Pi — DO NOT DISTURB until 2026-11-30 16:00
No driver reload, reboot, WiFi disconnect or register write before then
(reads are fine): the controls measure a healthy stick at long uptime
since the 2026-11-29 15:24 reload. Exception: a real wedge (interrogate
first, then recover; note in the journal that the controls were cut short).
- `wedge-ctl-assoc.timer` (transient): `/usr/local/sbin/wedge-controls assoc`
  every 3 h at :17 until 2026-11-30 16:00, then it stops itself.
- `wedge-ctl-disc.timer` (transient): 2026-11-30 04:00, planned ~75 min WiFi
  disconnect with scanning, reads in the last 15 min, then reconnect.
  This creates an onset snapshot in /var/log/wifi-calmond/events/ — not a wedge.
- Results: `/var/log/wifi-calmond/controls/` on the Pi.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is in),
  usbmon-wifi, smartlights.

## Setup status
- Passwordless sudo on the Pi was requested from the user on 2026-11-29
  (one-liner given in chat). Check `ssh florian@192.168.2.200 sudo -n true`.
  If it still fails, push the user once with the command
  `ssh -t florian@192.168.2.200 'echo "florian ALL=(ALL) NOPASSWD: ALL" | sudo tee /etc/sudoers.d/90-florian-agents >/dev/null && sudo chmod 440 /etc/sudoers.d/90-florian-agents && sudo visudo -c'`
  and record it in WAITING.md; work read-only until then.

## Open threads
- Is 0x001D = 21 a wedge marker? 21 in all 3 wedges, 31 in every healthy dump
  so far; needs the long-uptime and long-disconnect controls above.
- RF 0x07 = 4A400 in both RF-read wedges; healthy reads so far 4C000, 2A800,
  2AC00 — reviewer: "cannot tell". Same controls decide it.
- Does the wedge start with a roam? Nov 28: briefly on a repeater 30 s
  before; Nov 25: inactivity deauth from AP-P. n=2, different.
