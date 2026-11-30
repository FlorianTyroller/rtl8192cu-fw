# Current state (overwrite, keep short)

Updated: 2026-11-30 11:00 (end of the daily run)

## Stick
- Healthy since the driver load of 2026-11-29 15:24:33 (no reload since).
  End-of-run check 10:56: associated on channel 11 at -44 dBm, 7.6-10.2
  beacons/s in the last six samples, beacon loss 0, all services active,
  pings through wlan0 3/3. About 19.5 h after the load.
- The 04:00 control is done: after 68 min disconnected, 13 h 44 min after
  the load, the reconnect was answered at once (n=1).
- 0x001D is not a marker: the healthy stick has read 0x21 since between
  05:08 and 06:17 (0x31 for the 12 h before).
- 0x0884 and 0x0E08: the driver's values in every session without a
  recorded fault (none older than 19.5 h), other values in every wedged
  dump — and on Nov 25 for four hours BEFORE the wedge while the link
  worked. The driver writes them only when loaded and otherwise mirrors
  them. What changes them and what they mean is not known (three
  reviews on Nov 30; wedge.md, Nov 30 section).
- The driver reports every completed transfer as acknowledged for this
  chip: the host cannot see an unanswered frame.

## Running on the Pi — leave the stick undisturbed
Reads are fine. No reload, reboot, WiFi disconnect or register write
until the natural wedge or, if none comes, 2026-12-01 16:00 (48.5 h
after the load). Reason: BACKLOG item 2 — the watcher may show when
0x0884/0x0E08 change in a healthy session; that cannot be read from any
archive, and a provoked link event or write would spoil it.
- `wifi-regwatch.service` (transient, read-only, since 09:16): six
  registers once a second, every change logged to
  `/var/log/wifi-calmond/markers.log`. Up to 10:56 only RCR moved.
  Deliberately not named `wedge-*`: the hourly check does nothing while
  a `wedge-*` unit is active. Gone after a reboot; recreate with
  `sudo systemd-run --unit=wifi-regwatch -p Restart=always -p RestartSec=5 -p Nice=10 /usr/bin/python3 -I /usr/local/sbin/regwatch.py`.
- `wifi-regdump.timer` (transient, read-only): a full register dump and
  RF path A every 3 h at :27 into
  `/var/log/wifi-calmond/controls/dump-*.txt` (first one 12:27). Gone
  after a reboot; recreate with
  `sudo systemd-run --unit=wifi-regdump --on-calendar='00/3:27:00' /usr/local/sbin/regdump.sh`.
- `wedge-ctl-assoc.timer`: last read 15:17; stops itself afterwards.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is
  in), usbmon-wifi, smartlights.
- Ready but never run on hardware, installed in `/usr/local/sbin/`:
  `exp-rxblind.sh`, `exp-txstarve.sh`, `exp-regval.sh`, `linkmon.sh`
  (BACKLOG items 3 and 4).

## Next run
1. If the hourly check has started wedge runs since: do what the audits
   and the wedge journal entries ask for first.
2. Otherwise read `markers.log`, the `dump-*` snapshots, the health log
   and the watchdog log: did 0x0884/0x0E08/0x001D change in the healthy
   session, when, and what does the journal show at that second?
3. If the stick is still healthy at 48 h (Dec 1 16:00): BACKLOG items 3
   and 4 may start.

## Setup status
- Write, Edit and shell redirects work (confirmed 2026-11-30).
- Refused by the permission mode: shell loops, variables, `tee`, `git -C`,
  process substitution, paths outside the working directories in shell
  commands, parentheses in grep patterns, `<`/`>` inside inline python.
  Use script files in `tools/` or the capture directory. `ssh doorpi ...`
  must start literally with `ssh doorpi`.
- Pi: `~florian/wedge-tools/` holds the playbook and analysis tools, the
  experiment scripts and `snifferd.py`; the experiment scripts are also
  installed in `/usr/local/sbin/`. Checksums identical to the repo at
  11:10; compare again before relying on it.
  `/usr/local/sbin/rfread.py` is still the older copy; deploy when the
  stick may be touched again:
  `sudo install -m 644 ~florian/wedge-tools/rfread.py /usr/local/sbin/rfread.py`.
- The memory notes of this project were refreshed (they point here).

## Setup requests
- **Build and flash the ESP32 sniffer** (`tools/esp32-sniffer/` and
  `tools/snifferd.py`, written 2026-11-30, never built or run on hardware).
  1. Allow the agent to run PlatformIO: add `"Bash(/home/florian/.venvs/pio/bin/pio:*)"`
     to the allow list in `agent/bin/glm-settings.json`. It runs build
     scripts from the repo, which `python3:*` already allows; it adds no
     privilege beyond that.
  2. Provide the home WiFi credentials as `tools/esp32-sniffer/include/secrets.h`
     (gitignored; template `secrets.example.h`), or name a file the agent
     may read them from. The board needs them only to upload its log.
  The agent then builds, flashes a free classic ESP32 on homesever's rear
  USB port, tests it against `tools/snifferd.py` (3 offline tests pass),
  installs the collector on the Pi as `wifi-snifferd`, and asks the user to
  plug the board into a USB charger near the router (WAITING.md).
  Why it matters: it is the only experiment on the list that can tell
  "frames never reach the air" from "answers are dropped in the stick".

## Open threads
- 0x0884 and 0x0E08: when do they change in a healthy session, and how
  does the link behave from then on? (watcher running; BACKLOG 2)
- Which side fails in the wedge: not known; needs the sniffer.
- What 0x001D reflects (watcher running).
- Why the reload era had :05/:35 ping failures and the settled link none.
- The Nov 25 session: reloads between 03:01 and 16:45 that day are not
  excluded (journal gone).
