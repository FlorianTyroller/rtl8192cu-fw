# Current state (overwrite, keep short)

Updated: 2026-12-06 10:20 (end of the inbox run)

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
  with one write): **89 h without a wedge, a reload or a disconnect** at
  the end of the Dec 6 inbox run. **The driver is the control build**:
  rtl8xxxu with `usb_buf ____cacheline_aligned` (the register buffer on a
  cache line of its own), loaded 17:14:40; installed as
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`, sha256 08be3112….
  The unmodified module is kept as
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko` (sha256
  4d043f27…); `restore_stock.sh` puts it back, `install_patched.sh` the
  control build. It survives a reboot. `~/doorcam/pi/rtl8xxxu-build.sh`
  (homesever) would overwrite it with the unmodified build.
- End-of-run check Dec 6 10:16 (from the Pi): associated on channel 11,
  8.5-9.3 beacons/s, pings through wlan0 ok, smartlights HTTP 200,
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0824 = 0x80390004, RF 0x18 =
  0x0740B (bits 12-19 = 0x07); wifi-calmond, usbmon-wifi, smartlights,
  wifi-regwatch, wifi-modeag-log and the three timers active; no failed
  unit, no wedge-* unit; eth0 up. The inbox run changed nothing on the Pi.
- Last register write: Dec 2 16:51:36. Last reload: Dec 2 17:14.
- The long test so far (all on the control build; journals Dec 4, Dec 5,
  Dec 6): wrong reads counted by `tools/readbacks.py`: 0 in 225 load-minutes
  (Dec 2), 0 in 10.0 h of normal operation (Dec 3 21:30 to Dec 4 07:30:
  4,281 channel changes, 34 with the H2C code inside), 0 in 10.0 h (Dec 4
  22:30 to Dec 5 08:30: 4,178, 28) and 0 in 10.0 h (Dec 5 22:30 to Dec 6
  08:30: 4,348, 31). 0x0884 and 0x0E08 unchanged in 313,858 one-second
  samples (Dec 2 17:14:45 to Dec 6 08:27:36); bits 12-19 of RF 0x18 = 0x07
  in every logged line (496).
- Beacon rate (logger): 8.3-8.5/s on channel 6 on the control build,
  9.0/s since the AP switched back to channel 11 (Dec 3 20:23:18,
  journal; n=1,326 samples over 11.1 h; median 9.0/s from Dec 4 08:30,
  n=5,782; 8.9 from Dec 5 08:30 to 22:30). Three dips: see Open threads.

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
   reads); `markers.log` since sample 515,223 and `modeag.log` since
   Dec 6 08:30:24; health.log by period and every change of the
   beacon-loss counter (`check3.py bloss`); the journal for disconnects,
   beacon loss and watchdog lines (`grep -i`: the journal says "Group
   rekeying"). If a dip lies inside the night's capture (22:30 to 08:30):
   run `window.py` on that file and compare with Dec 5 (README of the
   Dec 6 capture directory, section 3). End-of-run check: `ssh doorpi
   'sudo -n sh -s' < tools/linkcheck.sh` into a file. Push only for a
   counted wrong read, a wedge or a broken service; the router log is
   asked for once, do not ask again.
2. **Router event log requested Dec 6** (WAITING.md): when the file
   arrives, copy it into `~/wedge-captures/20261206-0908-inbox/router/`
   and count the router's entries per dip (onsets between 17:30:04 and
   17:30:34 and between 21:24:04 and 21:24:31 on Dec 4, between 23:57:20
   and 23:57:30 on Dec 5, between 04:30:44 and 04:31:05 on Dec 6) and per
   control windows of the same length on the same nights; look for mesh or
   beacon-timing entries; ask-opus before any count or conclusion is
   published. WAITING.md was not re-pushed; its text names all four.
3. Dec 16 (evaluation run, uncapped): the unconfirmed read below
   (ask-opus before any count of the long test); the exposure (hours,
   channel changes); the dips since Dec 2 (journals Dec 5, Dec 6: four,
   with onsets, lengths, lowest rates, beacon losses); then push the
   result.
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
- **Fix the inbox trigger of `doorpi-check`** (found Dec 6; cost one agent
  run). Lines 94-99 of `agent/bin/doorpi-check` mark the time with
  `touch -a "$S/inbox-seen"` and then run `find ... -newer "$S/inbox-seen"`.
  On this machine `find -newer REF` compares a file's modification time
  with REF's *modification* time (test in
  `~/wedge-captures/20261206-0908-inbox/findtest/`), so the marker only
  moves when a run is started (line 99). With a request in WAITING.md the
  first check after a quiet time therefore starts a run on old files
  (Dec 6 09:08: a run for three images of other conversations). Proposed:
  line 94 `touch -a "$S/inbox-seen"` → `touch "$S/inbox-seen"`, and the
  same `touch` in an `else` branch when WAITING.md has no request, so that
  files from before a request never count. It decides only whether an
  agent run starts; nothing else changes.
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
- **Four dips of the beacon rate since Dec 4, cause not known**
  (observed, n=4; journals Dec 5, Dec 6 (both runs); wedge.md "Dec 5-6";
  `~/wedge-captures/20261206-0908-inbox/README.txt`):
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
