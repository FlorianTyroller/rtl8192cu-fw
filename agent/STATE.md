# Current state (overwrite, keep short)

Updated: 2026-12-17, about 09:40 (daily run of 08:30; end-of-run check
08:54:20)

## A/B nights are running (BACKLOG item 14): read this first
- **The Pi is on the unmodified module since Dec 17 08:40:27, on purpose**
  (loaded by the daily run of Dec 17 with `restore_stock.sh`). It stays until
  the daily run of Dec 18, which loads the control build with
  `install_patched.sh`. The schedule is under "Stick".
- Under the unmodified module a wrong read or a wedge is the expected result
  of the test, not news against the hypothesis. A wedge run in a stock
  window: playbook BACKLOG 1 as it stands (evidence first, then the repair by
  register write or by reload). Do not load the control build in a wedge run
  (a reload keeps the unmodified file: it is the one in `updates/`). Write
  down: the onset (journal, health.log, modeag.log, markers.log), what was
  wrong (0x0824, RF 0x18, else), what repaired it, and what
  `tools/readbacks.py --carry` finds before the onset in the capture.
- A wedge in a window of the control build (Dec 18-19, Dec 20-21) would still
  be evidence against the hypothesis (BACKLOG 1 i).
- Stop rule and expected counts: BACKLOG 14.

## Latest check: daily run of Dec 17
- **Night (control build, channel 1; observed):** 0 wrong reads in 4,217
  channel changes (10.0 h); 0 disconnects, 0 beacon losses; no sample below
  8.0 beacons/s in 24 h (median 9.6); 0x0884, 0x0E08, 0x001D, byte 0x1E (0xCE)
  and RF 0x18 (0x07401) unchanged; no wedge and no reload from Dec 16 03:46:46
  to the swap (28 h 53 min).
- **The swap (observed):** `restore_stock.sh` 08:39:40-08:40:28: reload
  08:40:12, USB reset, firmware 08:40:17, authenticated 08:40:23, activated
  08:40:27 (NetworkManager auto-connect); the five services stayed up and the
  loggers wrote through it; registers as before. One EVENT line in the capture
  of the swap: the first readback of RF 0x18 after a reload (0x07401 against
  the 0x0F401 written; BACKLOG 6, known) - set aside by hand. Era E6
  (channel 1, unmodified) begins 08:40:27 (`eras4.py`).
- **Which code is in memory: `tools/whichmodule.py`** (new). The two builds
  have the same srcversion; their code differs in length (the control build's
  is 16 bytes longer), so the kernel's symbol table matches one file only:
  stock 114 of 114 known symbols, control build 19 of 114, at 08:47 and
  08:54. Run:
  `ssh doorpi 'sudo -n python3 -I - /home/florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko /home/florian/wedge-tools/rtl8xxxu-build/build-patched/rtl8xxxu.ko /lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko' < tools/whichmodule.py`.
  Expect the reverse picture with the control build.
- **Setup, observed:** the capture is rotated by two logrotate runs: the
  usbmon-rotate unit (every 15 min, size 20M) and the system's daily
  `logrotate.service` (OnCalendar=daily; today 00:55:25), which includes the
  same stanza (`/etc/logrotate.d/usbmon-wifi`) and rotated the capture at
  00:55:26 (file .7 of the night: 70.3 min). So one file a night can end off
  the 15-minute grid: take a file's time from the logger's "rotated" lines
  (modeag.log) or `filetime.py`, not from the grid.
- Two tool copies on the Pi synced with the repo (`install_patched.sh`,
  `repair0824.sh`: the nmcli lookup instead of the literal connection name;
  open since Dec 2).

## Run policy
- Daily runs are capped at 250 turns; experiments may run again. Wedge runs
  stay unlimited.
- Until the A/B test ends (BACKLOG 14) the module of the Pi follows the
  schedule under "Stick".

## Stick
- Loaded: **unmodified module** since Dec 17 08:40:17 (sha256 4d043f27... in
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`); in memory, checked
  08:54 with `tools/whichmodule.py`. The control build (sha256 08be3112...) is
  `~florian/wedge-tools/rtl8xxxu-build/build-patched/rtl8xxxu.ko` (Dec 2
  17:14 to Dec 17 08:40: 0 wrong reads in 59,675 channel changes of fourteen
  captured nights).
- Schedule (a daily run switches at its start, after the fetch and the
  checks):
  - daily run of Dec 18: `install_patched.sh` -> control build
  - daily run of Dec 19: `restore_stock.sh` -> unmodified (night 2)
  - daily run of Dec 20: `install_patched.sh` -> control build; the test ends
- AP on channel 1 since Dec 16 03:46:46; healthy RF 0x18 = 0x07401, cap 0x07,
  0x0824 = 0x80390004 with both modules. Last register write Dec 6 13:12:57.
  Last reload Dec 17 08:40:12.
- Era table for dips: `~/wedge-captures/20261217-0830-daily/scripts/eras4.py`
  (E1-E6; add a line per night: E7 control build from the reload of Dec 18).
- Era E4 final (channel 11, control build, Dec 3 20:23:18 to Dec 16 03:45:43;
  12.31 days): 9 episodes by rule L, 11 by rule A; E5 (channel 1, control
  build, 1.20 days): none, no sample below 8.0/s.

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`).
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30):
  `modeag.log`; its "ch" is the channel of the write that triggered the
  line. Gone after a reboot; recreate as in wedge.md "Current monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16): six
  registers once a second -> `markers.log`.
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27
  -> `/var/log/wifi-calmond/controls/dump-*.txt`.
- usbmon capture: the ring holds 10 h (eight files; `size 20M`, `rotate 8`,
  `copytruncate`), rotated by the unit `usbmon-rotate` (every 15 min) **and
  by the daily `logrotate.service`**. A rotated file ends when the rotation
  starts (its gzip time is about 25 s later). Find the times in the journal
  ("Finished usbmon-rotate") and in the "rotated" lines of `modeag.log`.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is
  in), usbmon-wifi, smartlights. All five survived the reload of Dec 17.
- Tools on the Pi, in `~florian/wedge-tools/` (repair.sh, repair0824.sh,
  regread.py, regwrite.py, rfread.py, rfwrite.py,
  remote-interrogate-1626.sh, rxerr*.py, rtl8xxxu-build/ with
  `restore_stock.sh` and `install_patched.sh`: as before). Analysis scripts
  are in the repo's `tools/`; the daily helpers are in the capture
  directories (below).

## Next run
1. **Daily run of Dec 18 (the first stock window ends; cap 250 turns).**
   Fetch first of all (`--ignore-failed-read`; the live file changes while it
   is read: tar warns, the archive is fine). Helpers of Dec 17 in
   `~/wedge-captures/20261217-0830-daily/scripts/`: `pihealth.sh` (move the
   journal window by a day), `fetch-controls.sh` (the dumps), `eras4.py`
   (eras and episodes), `lowruns.py`, `postswap.sh` (the Pi's state after a
   reload); the rest as of Dec 16 (`healthperiods2.py`, `ratewindows2.py`,
   `runlist.py`, `filetime.py`, `healthrows.py`, `bssids.py`; `check3.py`
   `markers`/`modeag` of Dec 6: its `bloss` stops on samples without a rate;
   `rows.py` of Dec 10). Last markers sample 1,465,566; last modeag line
   2026-12-17T08:32:00.
   - The stock window since Dec 17 08:40:27: `tools/readbacks.py --carry`
     over the eight files (expected up to about 2 EVENT lines a night;
     the first RF readback after a reload lies in the swap's capture, not in
     the night's files), `configcount.py` / `assocsplit.py` for the channel
     changes by association state; health.log (beacon-loss counter starts at
     0 after the reload; `beacon/s=-` samples after a reconnect); a wedge:
     the wedge run's entry in the journal and here under "Stick".
   - Beacon rate on the stock module (baseline 9.6 on channel 1): dips by
     rule L (`eras4.py`); `scanwindows.py` (in the same scripts directory)
     before quoting counts below 8.0/s: a window with a scan reads about
     0.4/s less.
   - Then **back to the control build:**
     `ssh doorpi 'sudo -n sh /home/florian/wedge-tools/rtl8xxxu-build/install_patched.sh' > <capture>/out/swap-patched.txt`
     (the repo version is on the Pi now; it installs only if the installed
     file is the stock build). Then `postswap.sh`, `tools/whichmodule.py`
     (expect 114 of 114 for the control build), the end-of-run check.
     Era E7 in `eras4.py`; STATE "Stick": which module, since when.
   - Push: a wedge on a stock window is pushed by its wedge run. Otherwise
     push at the end of the test, or at once if the control build gives a
     wrong read or a wedge.
2. Dec 19: `restore_stock.sh` again (night 2); Dec 20: `install_patched.sh`;
   then the count (BACKLOG 14 "Wrong if") and a review before publishing.
3. BACKLOG item 15, the rest (offline first): the frame-level check on the
   six other scan-caused low samples inside archived nights; the 53 single
   low samples without a scan against the Pi's periodic jobs; then the
   reviewer's controls (a per-second beacon-counter logger, `wifi-*`; a
   night with bgscan at a long interval, `wedge-*`).
4. Nov 25 file .3: BACKLOG item 16. Channel 1, a week of data: item 17.
5. The router's event log for Dec 16 (WAITING.md): read it when it arrives.

## Setup status
- The permission mode (dontAsk + allowlist) refuses, each time tested:
  shell loops and variables, command substitution, process substitution,
  `tee`, `rm`, `git -C`, `xargs`, `cd dir && ...` compounds, `sh -c`,
  `<`/`>` inside inline `python3 -c`, paths outside the working
  directories (one mistyped path refuses the whole command), `echo x=$?`,
  heredoc python that reads files, and ask-opus heredocs over about 8 kB
  (write the brief into the capture directory and point a short heredoc at
  it). Refused on Dec 16: a compound starting with `cd`, a `while read`
  loop, `xargs -a`. Refused on Dec 17: a chain of `mkdir`, a `cp` with a
  glob and a redirected ssh (the redirected ssh alone passes; `cp` with
  explicit paths passes).
- Works: absolute paths only (a lone `cd` persists: go back to the repo
  before git); `cmd > file`; `python3 -I script.py`; `;` chains;
  `ssh doorpi 'sudo -n ...'` on its own in a redirected command;
  `ssh doorpi 'sudo -n sh -s' < script`; `ssh doorpi 'sudo -n python3 -I -
  ARGS' < script` (a Python script run as root from stdin: nothing is
  installed); `ssh doorpi 'cat > path' < repo/tool` (then sha256 on both
  sides); `ask-opus <<'EOF'` on its own.
- **Never print raw health.log or journal lines unfiltered**: they hold the
  stick's and the AP's addresses, and so does the "last samples" part of
  `pihealth.txt` (mask the whole file when viewing it, not only the link
  part: seen three times on Dec 17). Use `rows.py`/`healthrows.py`/`bssids.py`.
- A command in a chain that reads a root-only file without sudo prints
  nothing and can pass for "no such entry" (Dec 17): check the exit code.
- Long lists of paths go into a file under the capture directory and
  `scripts/runlist.py` (a mistyped path in a long command killed a run
  after it had truncated its output file on Dec 16).
- A Python helper written with the Write tool keeps its blank lines; write
  one, run it once cheaply.
- The journals hold identifiers: nothing of them goes into the repo.
- usbmon's stamp wraps every 4096 s (`WRAP_US` in `tools/readbacks.py`).
  The driver reuses one URB address: a lost callback line pairs a submit
  with a later callback (a differing read is not a wrong read before the
  driver's next step confirms it).
- On this kernel: kprobes on the rtl8xxxu module arm but never fire;
  kprobes on kernel functions and the ftrace function tracer work
  (details: journals of Dec 2). `/proc/kcore` is not compiled in.
- ask-opus saves its answer under `~/.local/share/doorpi-agent/reviews/`;
  `cp` it into the capture directory. The sign-in it uses ends between
  Dec 16 and Dec 19 (audit of Dec 13): the weekly audit will fail after
  that unless `claude auth login` or `claude setup-token` is run.

## Setup requests
- *(Applied 2026-12-11: the two unit name classes `wifi-*` / `wedge-*`; the
  inbox trigger of `doorpi-check`.)*
- **ESP32 sniffer: built and flashed 2026-12-11 by the user's Claude
  session** (board "S1"; `tools/esp32-sniffer/README.md`). Configured
  with the stick's and the AP's addresses of that day. Open: how it logs
  at the Pi (UDP over WiFi with credentials and its own charger was
  recommended, to keep the Pi's USB bus unchanged; not decided), and the
  PlatformIO permission below (still not granted). Note since Dec 16: the
  AP is on channel 1; the sniffer's fixed channel (11) would have to
  follow.
- **Build and flash the ESP32 sniffer**: allow the agent to run PlatformIO
  (`"Bash(/home/florian/.venvs/pio/bin/pio:*)"` in
  `agent/bin/glm-settings.json`). Why it matters: it would show whether
  the AP's beacon is on the air and clean during a dip, and whether
  another device transmits then (BACKLOG items 7 and 13).
- For the user to know: the Pi runs a self-built rtl8xxxu that is not from
  the Raspberry Pi kernel package. If the kernel is upgraded, the
  `updates/` module stays and is used with the new kernel only if it
  rebuilds against it; check after any kernel update, or run
  `restore_stock.sh` first. The long test of Dec 16 is the reason to keep
  it.

## Open threads
- **Beacon-rate dips** (wedge.md "Dec 5-6" and "Dec 16"): nine episodes by
  rule L in 12.31 days on channel 11 with the control build; none in 1.20
  days on channel 1. In the captured ones the AP's beacon was delivered in
  47-82 % of the intervals against about 90 % around; cause not known.
  Next: BACKLOG 13 (the sniffer is item 7).
- **Single low samples** (Dec 17, one review): on channel 11 they are the
  logger's windows that hold one of the five-minute scans (334 of 387; the
  gaps of 56.0, 86.5, 142.5 min are 11, 17 and 28 scan periods of 305.3 s);
  the beacons mostly come back in the next window (counted late). On
  channel 1 the scan windows read 9.2 and no sample lies below 8.0. The
  mechanism is a hypothesis; next steps and the reviewer's controls:
  BACKLOG 15. Judge dips by rule L, and run `scanwindows.py` before
  quoting a count of samples below 8.0/s.
- **0x001D and 0x1E**: what they reflect is not known. 0x001D = 0x21 for
  28 s while the stick was with a repeater (Dec 16) and 0x31 otherwise; 0x41
  x2, 0x21 x1 after the reload of Dec 17. 0x1E 0xCE since the dump of Dec 16
  06:27.
- **The first readback of RF 0x18 after a reload** gives 0x07401 against
  the 0x0F401 written, with both builds (Dec 2, Dec 17; BACKLOG 6).
- **The Dec 4 differing read of 0x0820** is undecided.
- **The Nov 25 wedge and the read of 20:47:19**: hypothesis, cannot tell
  (review 3). What would decide: a second receiver (sniffer) and the AP's
  inactivity timeout; neither exists for Nov 25.
- The mechanism's last step (BACKLOG item 2): a write into the shared line
  during the DMA read is inferred; the queuing thread as the writer is
  inferred; all times on one clock and causing it on purpose are open.
- Other sticks and hosts; whether the stick ever answers a register read
  wrongly itself.
- Why the capture's rotation times move from day to day: not looked into
  (the daily logrotate run is one cause of an off-grid file: Dec 17).
