# Current state (overwrite, keep short)

Updated: 2026-11-30 10:15 (daily run, in progress; experiments follow
after 16:00 — the journal entry of Nov 30 has their outcome)

## Stick
- Healthy since the driver load of 2026-11-29 15:24:33 (no reload since).
  10:14: associated, about 9 beacons/s, all three services active.
- The 04:00 control is done: after 68 min disconnected, 13 h 44 min after
  the load, the reconnect was answered at once (n=1). In the healthy
  unassociated state the stick gets unicast answers to its probes.
- 0x001D is not a marker: the healthy stick has read 0x21 since between
  05:08 and 06:17 (it read 0x31 for 12 h before).
- 0x0884 and 0x0E08: they read the driver's init values in all 13 healthy
  dumps and other values in all 7 wedged dumps. The driver writes them
  only when loaded and otherwise mirrors them. What changes them, when,
  and whether it matters is not known (reviewed, wedge.md Nov 30 section).
- The driver reports every completed transfer as acknowledged for this
  chip: the host cannot see an unanswered frame.

## Running on the Pi — DO NOT DISTURB until 2026-11-30 16:00
No reload, reboot, WiFi disconnect or register write before then (reads
are fine).
- `wedge-ctl-assoc.timer` (transient): reads at :17 every 3 h, last read
  15:17; stops itself at its next trigger.
- `wifi-regwatch.service` (transient, read-only, since 09:16): six
  registers once a second, every change logged to
  `/var/log/wifi-calmond/markers.log`. Deliberately not named `wedge-*`:
  the hourly check does nothing while a `wedge-*` unit is active. Gone
  after a reboot; recreate with
  `sudo systemd-run --unit=wifi-regwatch -p Restart=always -p RestartSec=5 -p Nice=10 /usr/bin/python3 -I /usr/local/sbin/regwatch.py`.
- Results: `/var/log/wifi-calmond/controls/` and `markers.log`.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is
  in), usbmon-wifi, smartlights.

## Planned in this run after 16:00, in this order
1. Healthy stick: write 0x0884 = 0x00000400 (wedged value), watch the
   traffic for 2 min, write 0x000004D5 back; then the same with 0x0E08.
2. Provoke a beacon loss (RX filter blind for 10 s) and, separately, a
   deauth from the AP (host transmissions blackholed until it comes).
3. Healthy full register dumps every 3 h (read-only).
If the stick is wedged when the next run starts and this run's journal
says these were started: it may be an experiment's doing. The playbook
still applies (evidence first).

## Setup status
- Write, Edit and shell redirects work (confirmed 2026-11-30).
- Refused by the permission mode: shell loops, variables, `tee`, `git -C`,
  parentheses in grep patterns, `<`/`>` inside inline python. Use script
  files in `tools/` or the capture directory. `ssh doorpi ...` must start
  literally with `ssh doorpi`.
- Pi: `~florian/wedge-tools/` holds the playbook and analysis tools
  (checksums compared 09:14; compare again after tool changes).
  `/usr/local/sbin/rfread.py` is still the older copy; deploy after
  16:00: `sudo install -m 644 ~florian/wedge-tools/rfread.py /usr/local/sbin/rfread.py`.

## Setup requests
- (none)

## Open threads
- 0x0884 and 0x0E08: changer, timing, relevance (watcher running).
- Which side fails in the wedge: still not known; needs the sniffer.
- What 0x001D reflects (watcher running).
- Why the reload era had :05/:35 ping failures and the settled link none.
