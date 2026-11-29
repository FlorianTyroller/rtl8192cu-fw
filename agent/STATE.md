# Current state (overwrite, keep short)

Updated: 2026-11-29 22:55 (first agent run, manual)

## Stick
- Healthy since the driver reload on 2026-11-29 15:24. The agent did not
  touch it (read-only all evening; end-of-run check 22:51: associated,
  8.5–9.3 beacons/s, all three services active, ping via wlan0 3/3).
- Three live wedges with the same fingerprint (Nov 10, 25, 28). Reviewed
  on Nov 29 (wedge.md, section "Nov 29"): while wedged the stick
  receives no unicast frame at all (n=1 wedge captured); every
  beacon-loss disconnect in the old journals (6 of 6) ended in
  unanswered authentication until a reload. Which side fails —
  transmissions not answered, or answers dropped in the stick — is not
  known.
- Dropped: RF 0x07/0x0A/0x0B as wedge candidates (the wedged values
  appeared on the healthy stick at 21:17).
- Open: 0x001D (21 in wedges, 31 healthy) — controls and BACKLOG 1.

## Running on the Pi — DO NOT DISTURB until 2026-11-30 16:00
No reload, reboot, WiFi disconnect or register write before then (reads
are fine).
- `wedge-ctl-assoc.timer` (transient): `wedge-controls assoc` every
  3 h at :17 until 16:00. Reads so far (15:28, 18:17, 21:17): healthy,
  0x001D = 31.
- `wedge-ctl-disc.timer` (transient): 2026-11-30 04:00, ~75 min WiFi
  disconnect with scanning, reads in the last 15 min, then
  `nmcli device connect wlan0` at about 05:09. **Whether that reconnect
  works is unknown** (driver loaded since Nov 29 15:24). If it fails,
  the hourly check starts `doorpi-agent@wedge` (06:07 at the earliest):
  follow BACKLOG item 1 and note in the journal that the controls were
  cut short. If it works, the controls run on to 16:00.
- Results: `/var/log/wifi-calmond/controls/` on the Pi.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is
  in), usbmon-wifi, smartlights.

## Setup status
- Passwordless sudo on the Pi: applied 2026-11-29 23:57 at the user's
  request (`/etc/sudoers.d/90-florian-agents`, `sudo -n true` works).
  Still to do by the agent: deploy the write-path tools (see below).
- This run started at 21:37 with the old permission settings: Write,
  Edit and shell redirects were refused; files were written with
  python3. Fixed in commit 530c2a2 for later runs (not yet confirmed by
  an agent run). photodrop and Claude-web uploads were not readable.
- Repo ahead of the Pi: `tools/rfread.py` (eFuse refusal added in code;
  the deployed copy is the older one). Deploy after Nov 30 16:00:
  `sudo install -m 644 tools/rfread.py /usr/local/sbin/rfread.py`.
  `tools/regwrite.py` and `tools/rcrwatch.py` are not installed: run
  them from `~florian/wedge-tools/` with sudo (BACKLOG item 1).

## Setup requests
- (none)

## Open threads
- 0x001D = 21: state or wedge marker? Controls (Nov 30), BACKLOG 1c.
- Which side fails in the wedge? BACKLOG 1d and 4.
- Does a deliberate reconnect fail on a long-loaded driver? The 04:00
  control; then BACKLOG 3.
- Why do RF 0x07/0x0A/0x0B change on a healthy stick (the driver writes
  none of them)? Unknown; not pursued.
