# Current state (overwrite, keep short)

Updated: 2026-12-01 12:45 (end of the daily run)

## Stick
- Healthy since 02:03:27 on Dec 1 (associated since 02:48:37, after the
  last provoked test). Driver still the one loaded 2026-11-29 15:24:33.
- End-of-run check 12:26 (from the Pi): associated on channel 11 at
  -40 dBm, 8.7-9.2 beacons/s, beacon loss 0, pings through wlan0 3/3,
  RF 0x18 = 0x0040B, 0x0E08 = 0x0390282A, smartlights answering,
  wifi-calmond, usbmon-wifi, wifi-regwatch, wifi-regdump and
  wifi-modeag-log active, no wedge-* unit, no failed unit. No register
  was written in this run.
- **New (daily run):** the driver reads registers wrong now and then,
  inside channel changes. Six such reads are known from healthy sessions
  (Nov 6, Nov 29 21:15, Nov 30 23:12 and 23:53, Dec 1 00:13:42 = the
  wedge, Dec 1 08:35) plus one harmless (Dec 1 07:13). Each came after
  something delayed the driver's sequence: four times the mailbox read of
  the rate-adaptation work item, three times slow transfers or a pause in
  the driver's own sequence. Mechanism not known: (a) the stick answers
  with stale data, (b) the host returns the driver's register buffer from
  before the read. 54,000 user-space repetitions of the bus pattern in
  the quiet minutes: 0 wrong. Two reviews; wedge.md "Dec 1, daily run".
- The Nov 29 change of RF 0x18 from 0x0740B to 0x0040B (21:15) was one of
  these reads (wrong 0x0820 → driver clears bits 12-14; n=1).

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`). Do not provoke on the healthy stick before
BACKLOG item 4 has its 24 h of log-only `modeag.log` (ends Dec 2 02:30),
except as a planned experiment with a way back.
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30):
  follows the usbmon capture and logs every change of bits 12-19 of
  RF 0x18 (as the driver's channel writes carry them) and the link state
  to `/var/log/wifi-calmond/modeag.log`; heartbeat every 15 min. Healthy
  range of bits 12-19 so far: 0x00 only. Gone after a reboot; recreate as
  in wedge.md "Current monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16):
  six MAC registers once a second -> `markers.log`.
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0
  is in), usbmon-wifi, smartlights.
- Tools on the Pi, in `~florian/wedge-tools/`: regread.py, regwrite.py,
  rfread.py, rfwrite.py, rcrwatch.py, modeaglog.py, scanstats.py, cwtally.py,
  the experiment scripts, and since this run `readprobe` (compiled),
  `readprobe.c`, `readprobe.py` (read-only; identical to the repo's),
  `readprobe-run1.log`, `readprobe-smoke.log`; scratch that may be
  deleted: `dbgprobe.py`, `layout/` (probe_layout.c, .o, rtl8xxxu.h).
  `/usr/local/sbin/` has regread.py, rfread.py, regwatch.py, regdump.sh
  and the older exp-*.sh.

## Next run
1. A wedge run: BACKLOG item 1, with the new step 1d (run
   `tools/readbacks.py` over the capture of the last channel changes; a
   wedge with healthy bits in RF 0x18 is a different wrong read).
2. The daily run: read `modeag.log`; fetch the rotated capture files of
   the night before rotation removes them (8 files ≈ 2 h... each file is
   60-90 min, so the Pi holds about 9-12 h) into a new capture directory
   and run `tools/readbacks.py --carry` over them: count wrong reads,
   note for each what delayed the driver. Check BACKLOG 2 (i): review the
   seventh case, check the 34 "other channel" readbacks of the wedged
   hours with `tools/channelevents.py`.
3. From Dec 2 02:30 on: decide on BACKLOG item 4 with a review; then item 3.

## Setup status
- Write, Edit and output redirection work. Refused by the permission
  mode: shell loops, variables, `tee`, `git -C`, `cd dir && ...`, `sh
  script.sh`, `rm`, `gcc`, `curl`, paths outside the working directories.
  `cd dir` alone persists. Put anything beyond a pipe into a script and
  run it with `python3 -I`; `scp` then `ssh doorpi '...'` for the Pi.
- fcntl.ioctl() in this Python gives the kernel a copy of its argument;
  asynchronous usbfs URBs need ctypes' ioctl (tools/readprobe.py).
- A Python process on the Pi needs about 1.5 ms between two control
  transfers; the C helper (tools/readprobe.c) manages 0-500 µs.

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
- **A test build of the rtl8xxxu driver** (BACKLOG 2 iii): one whose
  register transfers use a separate, cache-line-aligned buffer instead of
  the 4-byte `usb_buf` in `struct rtl8xxxu_priv` (rtl8xxxu.h:1889-1894),
  with dynamic-debug lines for every transfer that returns short or
  takes more than 1 ms and for every mutex wait in a channel change.
  It would decide whether the wrong reads of Dec 1's journal come from
  the host's handling of that buffer. The kernel headers for 6.18.50 are
  on the Pi and gcc too, but the driver's sources are not; the agent
  has no network access to fetch them and may not compile on homesever
  (gcc refused by the permission mode).

## Open threads
- What produces the wrong reads: stick (stale data) or host (register
  buffer); BACKLOG 2 lists the controls, cheapest first.
- The seventh case (Dec 1 07:13, harmless) is not reviewed.
- Which of bits 14, 16, 17 of RF 0x18 matter and why (BACKLOG 3).
- The Nov 10 and Nov 25 wedges: not covered (BACKLOG 5).
- Why healthy bits 12-14 read 7 after a reload (BACKLOG 6).
- Why the reload era had :05/:35 ping failures and the settled link none.
- The Nov 25 session: reloads between 03:01 and 16:45 that day are not
  excluded (journal gone).
- In `~/wedge-captures/20261129-controls/usbmon-healthy/usbmon-wifi.log.5.gz`
  four reads of the control script (Nov 29 15:31-15:32) are flagged by
  tools/readbacks.py against a shadow of 0xF4401 that is not accounted
  for; not counted anywhere.
