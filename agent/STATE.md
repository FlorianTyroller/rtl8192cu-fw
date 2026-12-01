# Current state (overwrite, keep short)

Updated: 2026-12-01 03:25 (end of the wedge run)

## Stick
- Healthy since 02:03:27 on Dec 1, when the wedge was undone WITHOUT a
  reload by writing RF register 0x18 (`RF6052_REG_MODE_AG`) back with
  bits 12-19 cleared. Driver still the one loaded 2026-11-29 15:24:33.
- End-of-run check 03:03 (from the Pi): associated on channel 11 at
  -40 dBm, MCS 7 both ways, 8.7-9.0 beacons/s, beacon loss 0, pings
  through wlan0 3/3, 0x0884 = D5, RF 0x18 = 0x0040B, smartlights
  answering, wifi-calmond, usbmon-wifi, wifi-regwatch, wifi-regdump
  and wifi-modeag-log active, no wedge-* unit, no watchdog failure in
  10 min.
- The wedge of Dec 1 (00:13:58-02:03:27) and the Nov 28 one: a wrong
  readback of RF 0x18 in the driver's read-modify-write left bits 14,
  16, 17 set (0xF44xx). On the healthy stick, three values with those
  bits set made every transmission go unanswered; clearing them
  restored the link each time (n=3, one stick, one evening; two
  reviews). Hypothesis: those bits stop the AP from receiving the
  stick. Open: what produces the wrong readback; why the bits matter;
  the Nov 10 and Nov 25 wedges (clean values there).
- 0x0884 = 0x00000400 is the driver's own write after a read that
  returned zero (seen at 23:53:21, 20 min before the wedge, link
  working). Not a marker. 0x0E08 did not change in the Dec 1 wedge.
- Four provoked wedges on the healthy stick in this run (02:09-02:50),
  each restored in seconds; the last one with 0x0884 left at 0x400.
  They cost about 3 minutes of link time; the natural wedge lasted
  1 h 49 min.

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`). Do not provoke on the healthy stick
before BACKLOG item 2 has its base rate (the log-only followers need
an undisturbed session), unless a run plans it as in BACKLOG 3.
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30):
  follows the usbmon capture and logs every change of bits 12-19 of
  RF 0x18 (as the driver's channel writes carry them) and the link state
  to `/var/log/wifi-calmond/modeag.log`; heartbeat every 15 min. First
  log-only period for BACKLOG item 4 ends Dec 2 02:30. Gone after a
  reboot; recreate as in wedge.md "Current monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16):
  six MAC registers once a second -> `markers.log` (it recorded the
  0x0884 change of 23:53:21 and the write of 02:01:21).
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0
  is in), usbmon-wifi, smartlights.
- Tools on the Pi, in `~florian/wedge-tools/` (identical to the repo):
  regread.py, regwrite.py (fixed Dec 1), rfread.py, rfwrite.py, rcrwatch.py,
  modeaglog.py, scanstats.py, cwtally.py; plus the experiment scripts
  wedge_exp.py, exp_modeag.py, exp_roundd.py, exp_cfo.py (sources in the
  Dec 1 capture directory). `/usr/local/sbin/` has regread.py, rfread.py
  (the newer copy since Dec 1), regwatch.py, regdump.sh and the older
  exp-*.sh (exp-regval.sh is superseded).

## Next run
1. A wedge run: BACKLOG item 1 (evidence, read RF 0x18, write it back).
2. The daily run: read `modeag.log` (healthy range of bits 12-19 so
   far 0x00 only), run `loggerglitch.py` over the archived captures for
   wrong readbacks (BACKLOG 2), check the Pi is healthy.
3. From Dec 2 02:30 on: decide on BACKLOG 4 with a review; then item 3.

## Setup status
- Write, Edit and output redirection work. Refused by the permission
  mode: shell loops, variables, `tee`, `git -C`, `cd dir && ...`, `sh
  script.sh`, `rm`, paths outside the working directories. `cd dir`
  alone persists. Put anything beyond a pipe into a script and run it
  with `python3 -I`; `scp` then `ssh doorpi '...'` for the Pi.
- regwrite.py had never written on hardware before this run; its first
  write failed with EFAULT (old buffer sent with a new-layout request
  whenever a read had come before). Fixed, 4 tests added, 30 pass.
- `tools/cwtally.py` counted from the first write, not the file start;
  docstring and message corrected.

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
- What produces the wrong readbacks (three in 3.3 h, all in channel
  switches with the driver's H2C code running: BACKLOG 2).
- Which of bits 14, 16, 17 of RF 0x18 matter and why (BACKLOG 3).
- The Nov 10 and Nov 25 wedges: not covered (BACKLOG 5).
- Why healthy bits 12-14 read 7 after a reload and 0 later (BACKLOG 6).
- Why the reload era had :05/:35 ping failures and the settled link none.
- The Nov 25 session: reloads between 03:01 and 16:45 that day are not
  excluded (journal gone).
