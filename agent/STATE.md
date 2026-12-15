# Current state (overwrite, keep short)

Updated: 2026-12-15, about 09:00 (daily run of 08:30; end-of-run check 08:40:08)

## Latest check: daily run of Dec 15 (soak mode; nothing changed on the Pi; one new beacon dip, no wrong read)
"Stick" below still carries the numbers of Dec 7 where they are dated;
these are the current ones.
- 303 h 48 min without a wedge, a reload or a disconnect at the end-of-run
  check 08:40:08 (from the Pi): associated on channel 11, last four samples
  9.2, 9.0, 8.6, 9.1 beacons/s, pings through wlan0 4/4, smartlights HTTP
  200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83,
  0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 = 0x80390004,
  RF 0x18 = 0x0740B (two passes agree), as on Dec 4-14. No package installed
  or upgraded (dpkg.log and apt history on the Pi are 0 bytes); no journal
  warnings since Dec 14 08:30.
- Long test, added: 0 wrong reads in 10.0 h (Dec 14 22:00 to Dec 15 08:00:
  4,316 channel changes, 22 with the H2C code inside); twelve nights, 51,029
  channel changes. 0x0884 and 0x0E08 unchanged in 1,091,280 one-second samples
  to Dec 15 08:29:03.
- **One new episode by rule A and by rule L, cause not known, not reviewed**
  (era E4: 33,138 healthy samples, 11.51 days; now 9 episodes by rule L and
  11 by rule A): **Dec 15 05:29:14 to 05:36:44**, 14 samples at 6.2-7.9
  beacons/s (six below 7.5), one beacon-loss count (counter 11 to 12; the
  journal line at 05:30:14), signal as before, no disconnect, no reload, no
  wrong read; 0x0884, 0x0E08, 0x001D and bits 12-19 of RF 0x18 (0x07 in all
  135 modeag lines, ch=11) unchanged. In the capture (rxloss.py, n=1): the
  AP's beacon was delivered in 68.9 % of the beacon intervals from 05:28:40
  to 05:31:59 (1,321 of 1,918) and 81.6 % to 05:37:39 (3,027 of 3,711),
  against 90.3 % in the 20 s before and 91.1-92.9 % after (journal Dec 15;
  the capture README there). The capture rotation ran inside it, 85 s after
  the loss began. Two extra watcher lines at 05:30:50 and 05:30:55 (0x0608
  only). Not near a slot of the 8-hourly clients. rxslot, rxprev, rxpat and
  rxforeign were not run: Dec 16 (BACKLOG, soak notes).
- 0x001D = 0x31 in all 566 watcher lines since Dec 14 08:38:41 (no line with
  0x21 since Dec 8 10:05:36); byte 0x1E = 0x3E in all eight dumps of Dec 14
  09:27 to Dec 15 06:27 (55 dumps with 0x3E since Dec 8 12:27).
- Beacon rate: median 8.9 on Dec 14 by day and 8.9 in the night of Dec 14-15
  (8.9 and 8.9 the day before). Equal 19.5 h window (Dec 14 13:06 to Dec 15
  08:37, n=2,334): median 8.9, p10 8.5, 30 samples below 8.0/s and 9 below 7.5
  (possibly a logger timing artifact, not tested), against 8.9, 8.5, 26 and 4
  the day before. 21 single samples below 8.0/s besides the episode. One
  sample with sig = -108 dBm (Dec 14 13:00:44; not looked into).
- Capture files all 74.8-75.0 min long; the night's ring now holds 22:00 to
  08:00 (the rotation times move from day to day: 04:15, 05:30, 06:45, 08:00
  on Dec 15). The dump of Dec 14 21:27 has 13 RF-table rows with disagreeing
  passes (the other 130 dumps of the Pi 0-6; RF 0x18 read 07401, 07402,
  0740B) and a single low sample at 21:27:14; not looked into. No review; no
  push (no wrong read, no wedge, no broken service).

## Run policy (user decision 2026-12-02)
- Until 2026-12-16: SOAK MODE. The patched driver (control build) stays
  loaded as a long test; daily runs are short checks (cap 60 turns, set by
  the runner); no experiments or driver changes in daily runs. Wedge,
  inbox and manual runs stay unlimited — a wedge on the control build is
  the most important possible event: interrogate it fully.
- The Dec 16 daily run evaluates the long test (uncapped) and pushes the
  result. After that daily runs are capped at 250 turns.
- Reason: the Dec 2 run (851 turns) used up the weekly z.ai quota, which
  trendbot and the user's own GLM use share.

## Stick
- Healthy since 16:51:37 on Dec 2 (after the wedge of 16:25:20 was undone
  with one write): **112 h without a wedge, a reload or a disconnect** at
  the end of the Dec 7 daily run (08:48). **The driver is the control build**:
  rtl8xxxu with `usb_buf ____cacheline_aligned` (the register buffer on a
  cache line of its own), loaded 17:14:40; installed as
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`, sha256 08be3112….
  The unmodified module is kept as
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko` (sha256
  4d043f27…); `restore_stock.sh` puts it back, `install_patched.sh` the
  control build. It survives a reboot. `~/doorcam/pi/rtl8xxxu-build.sh`
  (homesever) would overwrite it with the unmodified build.
- End-of-run check Dec 7 08:48 (from the Pi): associated on channel 11,
  8.3-8.9 beacons/s, pings through wlan0 4/4, smartlights HTTP 200,
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83,
  0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 = 0x80390004,
  RF 0x18 = 0x0740B (two passes agree), as on Dec 4-6 (RCR was not read
  on Dec 7); wifi-calmond, usbmon-wifi, smartlights, wifi-regwatch,
  wifi-modeag-log and the three timers active; no failed unit, no
  wedge-* unit; eth0 up. The daily run of Dec 7 made no change on the
  Pi (no write, no reload, no tool, no unit). Before it, the inbox run
  of 12:32 on Dec 6 made 15 register writes (all to bits 28-31 of
  0x0664, the type selector of a statistics register; back to 0 at
  13:12:57).
- Last register write: Dec 6 13:12:57 (0x0664 selector set back to 0).
  Before those 15: Dec 2 16:51:36. Last reload: Dec 2 17:14.
- The long test so far (all on the control build; journals Dec 4, Dec 5,
  Dec 6, Dec 7): wrong reads counted by `tools/readbacks.py`: 0 in 225
  load-minutes (Dec 2), 0 in 10.0 h of normal operation (Dec 3 21:30 to
  Dec 4 07:30: 4,281 channel changes, 34 with the H2C code inside), 0 in
  10.0 h (Dec 4 22:30 to Dec 5 08:30: 4,178, 28), 0 in 10.0 h (Dec 5
  22:30 to Dec 6 08:30: 4,348, 31) and 0 in 10.0 h (Dec 6 22:30 to Dec 7
  08:30: 4,326, 27). 0x0884 and 0x0E08 unchanged in 400,471 one-second
  samples (Dec 2 17:14:45 to Dec 7 08:31:40); bits 12-19 of RF 0x18 = 0x07
  in every logged line (632).
- Beacon rate (logger): 8.3-8.5/s on channel 6 on the control build,
  9.0/s since the AP switched back to channel 11 (Dec 3 20:23:18,
  journal; n=1,326 samples over 11.1 h; median 9.0/s from Dec 4 08:30,
  n=5,782; 8.9 from Dec 5 08:30 to 22:30; 8.9 on Dec 6 by day, n=1,680,
  p10 8.6; 9.0 in the night of Dec 6-7, n=1,200, p10 8.7). Five dips: see
  Open threads.

## What Dec 2 showed (details: wedge.md "Dec 2, daily run"; three reviews)
- 17 wrong reads by the driver, Nov 6 to Dec 2. Each word is the content
  of the driver's register buffer from before the read (payload of the
  last transfer, or mailbox byte + USB checksum bytes + old byte 3).
- The buffer (+404) shares a 32-byte cache line with the register mutex
  (+392, 12 bytes on this uniprocessor build). Control experiment with a
  scan every 5 s: unmodified driver 8 wrong reads and 2 wedges in 92
  load-minutes (driver sessions 17 min and 68 h old); control build 0
  wrong reads in 225 load-minutes (45,125 channel changes by the
  reads-of-0x0800 counter; the first 180 min reviewed).
- A kprobe on `__mutex_add_waiter` showed threads queuing on the register
  mutex during register reads: unmodified 3 wrong of 14 (0 of 112,849
  without); control build 0 wrong of 11, and on the mailbox reads 0 of 35
  (unmodified 7 of 25). *Hypothesis, strongly supported (review 3), not
  the cause*: a write into the shared line during the DMA read; that the
  queuing thread is the writer is inferred; when it does harm is open.
- The Nov 10 and Nov 25 wedges hold 0x0824 values of the two wrong-word
  forms (hypothesis: same fault, same repair, not tried then).
- Review 3's two open points were settled after it (unreviewed): the
  0x0800 read of 16:04 is a capture artefact (lost callback line paired
  with a later callback; same on the control build at 18:59), and the
  waiter trace under the control build (above).

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`).
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30):
  logs every change of bits 12-19 of RF 0x18 and the link state to
  `/var/log/wifi-calmond/modeag.log`. Healthy range seen: 0x00 and 0x07.
  Gone after a reboot; recreate as in wedge.md "Current monitoring". Its
  "ch" is the channel of the write that triggered the line, not the
  association channel (`sudo iw dev wlan0 link`); a "change" line with
  unchanged values follows each rotation of the capture.
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16):
  six MAC registers once a second -> `markers.log`. With the control
  build 0x0E08 and 0x0884 should not change (they did on the unmodified
  driver after wrong reads: Dec 1 17:13, Dec 2 11:20, 16:03).
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27
  -> `/var/log/wifi-calmond/controls/dump-*.txt`.
- usbmon capture: **the ring holds 10 h** (rotation every 75 min since
  Dec 2 evening, eight files kept), so a daily readback check covers 10
  of 24 h (BACKLOG, soak notes). To locate a wall-clock window inside a
  capture file: `~/wedge-captures/20261206-0830-daily/scripts/window.py`
  (file start = journal time of the usbmon-rotate run that began the
  file, plus a second; the logger's reads of 0x01C4 then fall at :01 and
  :31).
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0
  is in), usbmon-wifi, smartlights.
- No wedge-* unit is left; tracing was not touched on Dec 3-6 (it was off
  at the end of Dec 2; tracefs needs sudo to read).
- Tools on the Pi, in `~florian/wedge-tools/`: waitertrace.sh,
  functrace.sh, clockmark4.py, pgwalk.py, kfun.py, ptrchain.py,
  scanload2.sh, phasecheck.sh, spool.sh, linkcheck.sh (needs `sudo -n`;
  **rxerrcal.py, rxerrsel.py, rxerrlog.py (added Dec 6; identical to the
  repo's `tools/`; nothing runs them; the review did not allow the
  unattended units they were made for - see Open threads)**;
  without it it stops at "registers:"), repair.sh (mask fixed on Dec 2,
  **not yet run end to end**), repair0824.sh,
  remote-interrogate-1626.sh, and `rtl8xxxu-build/` (stock/ sources,
  patched/, build-patched/, the two modules, get.sh, patch.py, build.sh,
  Kbuild, install_patched.sh, restore_stock.sh). Scratch that may be
  deleted: `layout/`, `layout2/`, `dbgprobe.py`, `ktrace/` (two kernel
  files), `rtl8xxxu-build/probe-*`, `spool/` (copies of capture files,
  540 MB; the originals of Dec 2 are in the capture directory).
- Analysis scripts are all in the repo's `tools/` now (49 tests for
  readbacks.py); the Dec 1 capture directory's `scripts/` are not.

## Next run
1. Daily (short, soak mode): as on Dec 5 and Dec 6 (the journals have the
   steps; `~/wedge-captures/20261206-0830-daily/scripts/check3.py` counts
   the markers, modeag lines and beacon-loss changes since a given sample
   or time; `scripts/window.py` cuts a capture window). Create every
   output directory before a command writes into it; extract the fetch
   once, into `pi/`; no shell variables; no `ssh -o`. Fetch the eight
   rotated files and the logs with one tar over ssh first of all
   (`--ignore-failed-read`; the ring rotates every 75 min, at :00, :15,
   :30, :45, and holds 10 h); `tools/readbacks.py --carry`, oldest file
   first (expect 0 wrong reads); read every NOTE and EVENT line of its
   output against the raw lines (`scripts/check2.py flights-urb c23ebb00
   0820,08b8,0824` in the Dec 4 capture directory lists the driver's long
   `markers.log` since sample 1,292,645 and `modeag.log` since
   Dec 15 08:26:11 (the daily run of Dec 15 made no change on the Pi);
   health.log by period and every change of the
   beacon-loss counter (`check3.py bloss`); the journal for disconnects,
   beacon loss and watchdog lines (`grep -i`: the journal says "Group
   rekeying"; unit lines read "Starting usbmon-rotate.service"). Helpers
   of Dec 8 (also `ratewindows.py FILE START [FROM TO ...]`: rate and
   signal per hour and per clock window) in
   `~/wedge-captures/20261208-0830-daily/scripts/`
   (Dec 7's directory has the same four without it; Dec 12's `scripts/`
   holds `pihealth.sh` (journal window Dec 11 08:30 - move it by a day);
   Dec 11's `scripts/` also holds `rows.py HEALTH FROM TO [TEXT]`
   (health.log rows in a window); `check3.py modeag` takes the time as
   2026-12-12T08:33:24, with a T):
   `pihealth.sh` (one call: `ssh doorpi 'sudo -n sh -s' < scripts/pihealth.sh`
   gives services, timers, driver file, link, warnings),
   `journalcheck.py FILE`, `healthperiods.py FILE "YYYY-MM-DD HH:MM"`,
   `reg001d.py`. A listing whose lines differ only in their last words
   (the dumps' line `0010:`): keep the file name in every line and read
   each value from its own line, not from its position (Dec 9). If a dip
   lies inside the night's capture (22:30 to 08:30):
   run `window.py` on that file and compare with Dec 5 (README of the
   Dec 6 capture directory, section 3). End-of-run check: `ssh doorpi
   'sudo -n sh -s' < tools/linkcheck.sh` into a file. Push only for a
   counted wrong read, a wedge or a broken service. (Nothing is asked
   for: the router's event log arrived on Dec 6.) Also note in the
   journal whether a new dip lies near a session of the two 8-hourly
   clients (Next run 2a).
2. **Done Dec 6 12:32**: the router's event log was read (one review;
   wedge.md "Dec 5-6"; `~/wedge-captures/20261206-1232-inbox/`). It
   cannot decide the dips. Two cheap things came out of it:
   (a) The router's log shows two 2.4 GHz clients that join for 82-127 s
   every 8 h, about 20 s later each time (the reviewer's lead, n=1, not
   supported by the other dips: the smallest dip began when one was due
   to leave). When health.log shows a new dip: does its onset lie in the
   150 s after a slot of client A (from Dec 6 12:29:45, every 8 h 21 s)
   or of client B (from Dec 6 08:15:23, every 8 h 20 s), or in the four
   minutes after that? Note yes or no in the journal. A second "yes":
   ask the user what the two devices are (WAITING.md); not before. The
   schedule drifts; the router's log (800 lines) holds the anchors.
   (b) Count the dips by the one definition of
   `scripts/dipscan.py` there (with `scripts/erarule.py`: wedge samples
   left out) over the fetched health.log, instead of by eye. It found
   dips on Dec 4 at 23:19 and Dec 5 at 09:56 that the daily runs had not
   listed, and that the first dip of Dec 4 began at 17:23:04.
3. Dec 16 (evaluation run, uncapped): first the grid of the single low
   samples (Open threads, BACKLOG 13 g: keep them apart from the dips;
   include the grid in the Dec 16 ask-opus brief per Dec 13 audit);
   the unconfirmed read below
   (ask-opus before any count of the long test); the exposure (hours,
   channel changes); the dips since Dec 2 by the definition of Next run
   2b (not the four of the journals); then push the result. Put before
   the same review, as observations that are not causes (README of the
   12:32 capture directory, section 8; not reviewed): no dip in 3.07
   healthy days on channel 11 with the unmodified driver (Nov 27 to Dec
   1) against five or six in 2.51 days with the control build (Dec 3-6),
   while the baseline loss per capture file is the same (about 7 %); the
   eras differ in driver, time and router state.
4. **A dip inside a capture** (the ring covers 22:30 to 08:30 of a daily
   fetch): run the helpers of `~/wedge-captures/20261206-0908-inbox/scripts/`
   on its file (README there, section 10: rxint.py, rxloss.py, rxslot.py,
   rxprev.py, rxpat.py, rxforeign.py; beacon lengths 385 and 386; the TSF
   wraps every 71.6 min). Compare with the third dip (README sections 3
   and 7). The scripts take the file's first-line time from the journal.
5. BACKLOG item 2 (iii): all times on one clock — function tracer on
   `usb_hcd_map_urb_for_dma`, `usb_hcd_giveback_urb`, `dwc_otg_hcd_urb_enqueue`
   with the waiter probe, unmodified module, one hour of load in a run that
   can repair. Then (iv) cause it on purpose; then the upstream patch (vi).
6. From the first hours of the control build: nothing to decide yet
   (automatic repair stays off, BACKLOG 4).
7. In a run that may change tools and setup: sync the Pi's copies of
   `tools/repair0824.sh` and `tools/rtl8xxxu-fix/install_patched.sh`
   (they still hold the literal connection name); keep more rotated
   capture files (BACKLOG, soak notes).

## Setup status
- Write, Edit and output redirection work. Refused by the permission
  mode on Dec 2 and Dec 4: shell loops, variables, `tee`, `rm`, `git -C`,
  `find /`, process substitution `<(...)`, `cd dir && ...` with long
  commands, `cd dir; cmd > file; cat file | cut`, `cp` with more than
  four arguments, paths outside the working directories (also inside an
  ask-opus heredoc), and **ask-opus heredocs longer than about 8 kB**
  (three refusals): write the brief into a file of the capture directory
  and point a short heredoc at it — that passes, and the brief is
  archived next to the evidence.
- Worked on Dec 4: `;` chains without `cd`, `cmd > file`, `sed -n` and
  `sed -i`, `mv` with nine arguments, `python3 -I <script>` from the
  capture directory.
- Refused on Dec 6 (12:32 run): python reading the tools directory
  through a heredoc; `cd dir && ...` compounds (a lone `cd` as its own
  command passes and sticks); `tee`; `sed` on a script inside a compound
  command; `tail -4 a b c` (use `tail -n 4`); a lone `which`+`sed` chain
  on a file outside the working directories.
- usbmon's stamp wraps every **4096 s** (`tools/readbacks.py`:
  `WRAP_US = 4096 * 1000000`), not at 2^32 microseconds. Scripts of the
  12:32 run first had it wrong (spans 199 s too long per wrap).
- ask-opus saves its answer under `~/.local/share/doorpi-agent/reviews/`;
  `cp` it into the capture directory.
- On this kernel: kprobes on the rtl8xxxu module arm but never fire;
  kprobes on kernel functions work; the ftrace function tracer works for
  module functions; selecting a tracer empties the ring buffer (copy the
  trace first); `available_filter_functions` takes minutes to read on the
  Pi; ftrace's "global" clock is the scheduler clock, 54 s ahead of
  CLOCK_MONOTONIC and drifting 33 ppm (measure with `tools/clockmark4.py`
  before and after; never extrapolate further than minutes).
- usbmon: the driver reuses one URB address for all its transfers, so a
  lost callback line pairs a submit with a later callback; `readbacks.py`
  now needs the driver's next step everywhere. Its count of lost lines
  cannot see transfers whose two lines are both lost.
- A Python process on the Pi needs about 1.5 ms between two control
  transfers; the C helper (tools/readprobe.c) manages 0-500 µs.

## Setup requests
- *(Applied 2026-12-11 by the user's Claude session: the two unit name
  classes `wifi-*` / `wedge-*` are now in CLAUDE.md, "The Pi (doorpi)";
  the inbox trigger of `doorpi-check` now keeps the marker's mtime while a
  request is open and moves it to "now" on every check without one, so only
  files that arrive after a request was opened start a run. Repo copy and
  `~/.local/lib/homebots/doorpi-agent/doorpi-check` identical. Note: the
  proposed `touch` before `find` would have hidden every file older than
  the check itself, so it was not used.)*
- **ESP32 sniffer: built and flashed 2026-12-11 by the user's Claude
  session** (board on homesever's rear USB, `/dev/ttyUSB0`, CP2102, sniffer
  board S1 — identify via `~/.agents/inventory.md` or esptool; three firmware
  bugs fixed, see `tools/esp32-sniffer/README.md`).
  Configured with the stick's and the AP's addresses, no WiFi credentials.
  Not to be placed at the Pi before the Dec 16 evaluation (soak). Open: how
  it logs at the Pi (UDP over WiFi with credentials and its own charger was
  recommended to the user, to keep the Pi's USB bus unchanged; not decided),
  and the PlatformIO permission below (still not granted).
- **Build and flash the ESP32 sniffer** (`tools/esp32-sniffer/` and
  `tools/snifferd.py`, written 2026-11-30, never built or run on hardware).
  1. Allow the agent to run PlatformIO: add `"Bash(/home/florian/.venvs/pio/bin/pio:*)"`
     to the allow list in `agent/bin/glm-settings.json`. It runs build
     scripts from the repo, which `python3:*` already allows; it adds no
     privilege beyond that.
  2. WiFi credentials are optional: the firmware sniffs on a fixed channel
     (11, the AP's) and prints its lines to the serial port without them.
     Plugged into the Pi's second USB port it could log through that link,
     next to the stick, without any secret; that needs a small serial
     collector on the Pi (to be written; `tools/snifferd.py` collects UDP).
     With credentials (`tools/esp32-sniffer/include/secrets.h`, gitignored;
     template `secrets.example.h`) it uploads by WiFi instead.
  The agent then builds, flashes a free classic ESP32 on homesever's rear
  USB port, tests it, installs the collector on the Pi as `wifi-snifferd`,
  and asks the user to plug the board in next to the stick (WAITING.md).
  Why it matters now: it would show whether the AP's beacon is on the air
  and clean at the beacon time during a dip, and whether another device
  transmits then (BACKLOG 7 and 13).
- *(Withdrawn: the request for a test build of the driver. The agent built
  the control build itself on the Pi on Dec 2; it is running there.)*
- For the user to know: the Pi now runs a self-built rtl8xxxu that is not
  from the Raspberry Pi kernel package. If the kernel is upgraded, the
  `updates/` module stays and is used with the new kernel only if it
  rebuilds against it (the package's own rtl8xxxu would otherwise be
  overridden by an incompatible one; `depmod` would warn). Check after any
  kernel update, or run `restore_stock.sh` first.

## Open threads
- **Five dips of the beacon rate since Dec 4, cause not known**
  (observed, n=5; journals Dec 5, Dec 6 (both runs), Dec 7; wedge.md
  "Dec 5-6" holds the first four, reviewed;
  `~/wedge-captures/20261206-0908-inbox/README.txt`):
  **The fifth (journal Dec 7; not reviewed, not in wedge.md): Dec 6
  23:00:06 to 23:06:36, 13 samples at 4.4-7.9 beacons/s in two parts
  (five at 4.4-6.3, then seven at 4.8-7.1), three beacon losses, signal
  as before, no disconnect, no reload, no wrong read, 0x0884, 0x0E08 and
  RF 0x18 unchanged.** In capture file .8
  (`~/wedge-captures/20261207-0830-daily/README.txt`, section 3): no
  callback with a status other than 0, register traffic per minute as
  before; the received volume did not follow the beacon rate in the
  first part (437 KiB in the minute 23:01, the most before 23:07;
  407-421 before; n=1, not read frame by frame). Not near a slot of the
  two 8-hourly clients. By `erarule.py` (Dec 7; not reviewed): era E4
  (Dec 3 20:23 to Dec 7 08:36, 10,106 healthy samples) has 8 episodes
  of two or more samples by rule L (the fifth dip is two of them) and 7
  by rule A (the fifth dip is one, 12 samples; the other new one is
  Dec 6 18:22:06, two samples at 7.4 and 7.2); era E1 has none.
  **Hypothesis only (journal Dec 7; not reviewed): register 0x001D**
  (byte 1 of REG_RSV_CTRL, bit 4 unnamed) left 0x21 in three excursions
  of 8-165 s since Dec 3 20:23; one began 13 s before the first low
  sample of the episode of Dec 6 18:22:06, one 2.2-2.7 min before the
  fifth dip, one has nothing around it; the other five episodes of
  rule A have none. On the night of Dec 3 eleven excursions of 29 s to
  44 min lay in an era (E3) with one episode in 1.13 days. Control:
  BACKLOG, soak note of Dec 7.
  **Dec 8 (journal Dec 8; not reviewed): 0x001D = 0x31 on every watcher
  line since Dec 7 13:06:52, after one excursion of at most 33 min from
  12:27:31; byte 0x1E (unnamed) 0xCE since the dump of 12:27.** The link
  stayed up and no episode lies at the two changes. In the equal clock
  window of 19.5 h the beacon rate's median was 8.6 against 9.0 the day
  before, with as many samples below 7.5/s (16), and the fall began two
  hours before the first excursion: whether the two have to do with
  each other is open. **Dec 9 (journal Dec 9; not reviewed): one watcher
  line with 0x001D = 0x21 at Dec 8 10:05:36, between 0x31 lines 123 s
  before and 36 s after; byte 0x1E 0x3E again since the dump of Dec 8
  12:27 (0xCE in the eight dumps before).** Rates 8.4-9.0/s around the
  line, no episode; the night's median 8.7 against 8.6, with fewer
  samples below 8.0/s in the equal window (27 against 70). **Dec 10 (journal Dec 10; not reviewed): two new episodes by rule A, none by rule L** - Dec 9 09:01:08 (two samples, 6.3 and 7.4/s) and Dec 9 21:08:09 (five samples below 7.5 inside eleven below 8.0/s, 7.1-7.9); no beacon loss, no disconnect, no wrong read, 0x0884, 0x0E08, 0x001D and RF 0x18 unchanged; neither in a capture, neither near a slot of the 8-hourly clients. 0x001D 0x31 in every watcher line since Dec 9 08:37:12 and 0x1E 0x3E in the dumps of Dec 9 09:27 to Dec 10 06:27; medians 8.8 by day and 8.9 at night. **Dec 11 (journal Dec 11; one review): no new episode, but the single low samples lie on a grid** - of the 16 gaps between the 17 runs since Dec 10 08:30, 56.0 min five times, 86.5 min three times and 142.5 min five times (Dec 9: 56.0 seven and 86.5 five of 41): not random; whether the source is the link, the AP or the Pi cannot be concluded. In 13 of the 17 runs the next sample is high (9.6-10.4/s; the reviewer's reading: counted late rather than lost; not tested). Not reviewed (n=5): all five low samples inside the capture lie in a scan minute (106 of the night's 600 minutes hold a scan; the five-minute scans of Dec 6). Next: BACKLOG 13 (g). **Dec 12 (journal Dec 12; not reviewed): no new episode by either rule** (era E4: 24,505 healthy samples, 8.51 days); 0x001D = 0x31 in all 565 watcher lines, byte 0x1E = 0x3E in all eight dumps (31 since Dec 8 12:27); medians 9.0 by day and 9.0 at night (equal window 9.0, 16 <8.0/s and 3 <7.5/s, possibly a logger timing artifact, not tested); 20 single low samples (19 gaps: 56.0 min x6, 86.5 min x6, 142.5 min x3, 48.5, 6.0, 1.5, 81.0 min — 3 of 19 gaps off the grid; not followed up). **Dec 15 (journal Dec 15; not reviewed): one new episode by rule A and by rule L** - Dec 15 05:29:14 to 05:36:44, 14 samples at 6.2-7.9 beacons/s, one beacon-loss count (the first since Dec 6 23:05:36), signal, 0x0884, 0x0E08, 0x001D and RF 0x18 unchanged; in the capture the beacon was delivered in 68.9 % of the intervals to 05:31:59 and 81.6 % to 05:37:39, against 90.3 % in the 20 s before (n=1; capture README of Dec 15); the capture rotation ran 85 s after the loss began; two extra watcher lines (0x0608 only) at 05:30:50 and 05:30:55; not near a slot of the 8-hourly clients; the frame-level comparison with the third dip is left to Dec 16 (BACKLOG, soak notes). Next checks:
  do 0x001D stay 0x31 and 0x1E 0x3E (`check3.py markers`; line `0010:`
  of the dumps)? The first four:
  Dec 4 17:30:34-17:36:04 at 6.6-8.3 beacons/s, no beacon loss counted,
  one gateway ping lost; Dec 4 21:24:34-21:32:34 at 5.1-6.7 with five
  CTRL-EVENT-BEACON-LOSS; Dec 5 23:57:35-00:08:35 at 4.0-7.4 (16 samples
  at 4.0-6.0) with three; Dec 6 04:31:05 to about 04:32:52 at 7.3-8.3
  (found in the capture by the inbox run).
  Signal, 0x0884, 0x0E08 and bits 12-19 of RF 0x18 unchanged through all;
  no disconnect, no reload, no wrong read. The first two are in no
  capture. **The third, from the capture (one review):** the AP's beacon
  was delivered in 47.4 % of the beacon intervals against 91.6 % before
  and 90.6 % after; the AP's broadcast frames, sent 3.5 ms after each
  beacon with the same sequence counter, arrived as outside and never
  started before 3.54 ms after the boundary, also when the beacon was
  missing (in 11 % of the beacon-less intervals that burst is missing
  too; before the dip in none). Sequence numbers: 0.700 consumed but not
  delivered per interval against 0.245. *Inferred (review: cannot tell;
  better supported than "the AP skipped beacons"): the AP sent its
  beacons and the stick did not receive them; the loss lies in the
  stick's reception of the beacon's own airtime or in what is on the air
  then.* What the lost beacons looked like is not observed. On 70
  delivered beacons of that night (42 in the dip, 1 in the window before)
  the PHY status is that of a weak frame (cck_agc_rpt 0xE0-0xEB,
  adc_pwdb_X[0] 0x00-0x03, sq_rpt 0x39-0xA5); two readings, not
  separated: the beacon arrived weak, or the receiver was following a
  weak transmission of another sender. Not in the published record
  (review). Two other beacons on the channel (seen in the five-minute
  scans; 189 bytes at 6 Mbit/s and 383 bytes at 1 Mbit/s, about -60 to
  -66 dBm; their timing moves by -2.2 and -3.9 ms per five minutes
  against the AP's) were at least 19 ms from the AP's slot during both
  captured dips and passed through it three times that night without
  raising the loss (n=3). Deciding controls, none run: a second receiver
  next to the stick (BACKLOG 7); RCR bit ACRC32 (corrupted beacons then
  reach the host; BACKLOG 13); the router's event log (requested Dec 6,
  WAITING.md; not re-pushed). The fourth dip shows the same in the
  capture as far as it goes (78.4 % of the intervals with a beacon
  against 90-92 %).
  **Dec 6 12:32 (one review):** the router's event log cannot decide
  this (wedge.md "Dec 5-6"): it records no beacon events, and it logged
  4 of the stick's 10 logins and 2 of its 8 sign-offs (Nov 29 to Dec 2).
  *Not reviewed, noted only* (README of
  `~/wedge-captures/20261206-1232-inbox/`, sections 7, 8, 10, 11):
  (i) by one definition there are seven dips outside reconnects since
  Dec 2 18:48, not four (Dec 2 18:48 under scan load; Dec 4 17:23,
  17:31, 21:24, 23:19; Dec 5 09:56, 23:57; the Dec 6 04:31 dip is one
  low sample), and none in 3.07 healthy days on channel 11 with the
  unmodified driver before Dec 2; the baseline loss per capture file is
  the same in both eras (about 7 %); the eras differ in driver, time and
  router state, so this is not a cause;
  (ii) hypothesis, n=1, not supported: the smallest dip began when a
  session of one of two 8-hourly 2.4 GHz clients of the router's log was
  due to end (Next run 2a);
  (iii) REG_RXERR_RPT (0x0664) is calibrated as an instrument but not in
  use: the review did not allow the unattended units that were proposed
  (they would have written to a wedged stick and added a variable to the
  soak), and my reading of the counters was not sound as a test; BACKLOG
  13 has the revised plan for after Dec 16.
  Also seen that night: the beacon's strength changed at 02:57 from -40
  to -32 dBm (driver's formula), no event in the journal; a scan every
  five minutes of about nine seconds (source not established: no
  five-minute timer, no bgscan option; NetworkManager runs); the driver
  sends one H2C command a second.
- **One unconfirmed differing read on the control build** (Dec 4,
  `~/wedge-captures/20261204-0830-daily/README.txt` section 4): a read of
  0x0820 returned 0x0010740B instead of 0x01000100; `readbacks.py` does
  not count it because the rest of that channel change is missing from
  the capture. The word is what the next register read (0x08B8) returned
  22 ms later, the form of a mispaired callback line; a wrong read of a
  form not seen before is not excluded. n=1 in 4,281 channel changes;
  not reviewed.
- When a queuing thread does harm (the DMA arrival time is not measured;
  the trace alignment is good only between clock anchors); BACKLOG 2.
- The wedge of 11:31 (0x0824) was not traced; only 16:25 was.
- Whether the stick ever answers a register read wrongly itself (needs a
  receiver on the USB wire).
- Which bits of RF 0x18 (14, 16, 17) and of 0x0824 matter and why
  (BACKLOG 3); Nov 10 / Nov 25 repairs untested (BACKLOG 5).
- Why healthy bits 12-14 read 7 after a reload (BACKLOG 6).
- Beacon rate (BACKLOG 13): 9.1/s on channel 11 before Dec 1 19:50;
  6.1-6.5/s on channel 6 on the unmodified driver; 8.3-8.5/s on channel
  6 on the control build; 9.0/s on channel 11 since Dec 3 20:23. Which
  side is responsible is not known.
- Why healthy pairs of dumps differ in 18-23 register lines three hours
  apart (README Dec 5, section 3): not looked into.
- Why the reload era had :05/:35 ping failures and the settled link none.
- The Nov 25 session: reloads between 03:01 and 16:45 that day are not
  excluded (journal gone).
- In `~/wedge-captures/20261129-controls/usbmon-healthy/usbmon-wifi.log.5.gz`
  four reads of the control script (Nov 29 15:31-15:32) are flagged by
  tools/readbacks.py against a shadow of 0xF4401 that is not accounted
  for; not counted anywhere.
