# Current state (overwrite, keep short)

Updated: 2026-12-16, about 10:10 (daily run of 08:30, the evaluation of the
long test; end-of-run check 09:48:02)

## Latest check: daily run of Dec 16 (evaluation run; nothing changed on the Pi)
- **The long test is over and published** (README; wedge.md top block and
  section "Dec 16: the long test of the control build"; ERRATA #23; three
  reviews in `~/wedge-captures/20261216-0830-daily/review-{1,2,3}.md`).
  What holds: the control build ran Dec 2 17:14:40 to Dec 16 08:36 in one
  driver session (13 d 15 h 21 min); `readbacks.py` counted 0 wrong reads
  in 55,458 channel changes (13 nights x 10 h) and 0 in 52,488 under the
  load of Dec 2; 0 wedges, 0 reloads, 1 disconnect (the router event).
  The archives of the unmodified driver hold ten wrong reads without a
  load, all while associated: seven in 13,649 channel changes of files that
  lie wholly inside an association (one per 1,950; 28 expected in the
  control build's nights), three in partly associated files. The old reads
  cluster and the old driver's wedge rate is uncertain, so the load
  experiment of Dec 2 stays the decisive comparison.
- **Event of Dec 16 03:45:34-03:46:46** (observed; "the router restarted"
  is inferred, n=1): the Ethernet link to the router dropped four times;
  the AP's beacons stopped at 03:45:36 and were back at 03:46:38; the stick
  sent probe requests and received unicast frames in between and
  authenticated with the AP on **channel 1** at 03:46:40 (channel 11 from
  Dec 3 to then), activated 03:46:46, with no reload and no write. Not a
  wedge. Era E5 (channel 1, control build) begins at 03:46:46: beacon rate
  9.6-9.7/s (573 samples to 08:33) against 8.9/s on channel 11.
  0x001D = 0x21 for 28 s while the stick was with a repeater; byte 0x1E =
  0xCE since the dump of 06:27 (0x3E in the 62 dumps before).
- End-of-run check 09:48:02 (from the Pi): associated on channel 1, last
  four samples 9.7, 9.7, 9.6, 9.6 beacons/s, pings through wlan0 4/4,
  smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 =
  bytes 00 00 04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0,
  0x0824 = 0x80390004, **RF 0x18 = 0x07401** (two passes agree).
- **New in the archives** (not in the list of seventeen; published as
  observations): Nov 25 20:47:19 a wrong read of 0x0824 (0x00BF4000, word
  form b) whose written value 0x80BF4000 is that of the wedged dumps; the
  AP dropped the stick 28 s later. *Hypothesis, review: cannot tell:* the
  Nov 25 wedge began with it. Nov 30 03:01:26 and 03:52:20: wrong reads of
  0x0820 (form a) after 3.4-3.6 ms pauses; the link went on.

## Run policy
- The soak is over (user decision of Dec 2). Daily runs are capped at 250
  turns; experiments may run again. The control build stays the driver.
- Wedge runs stay unlimited: a wedge on the control build would be
  evidence against the hypothesis (BACKLOG 1 i).

## Stick
- Control build loaded Dec 2 17:14:40 (rtl8xxxu with `usb_buf
  ____cacheline_aligned`; `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`,
  sha256 08be3112...; the unmodified module is
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko`, sha256 4d043f27...;
  `restore_stock.sh` and `install_patched.sh` there). Last register write:
  Dec 6 13:12:57. Last reload: Dec 2 17:14.
- Healthy on channel 1 since Dec 16 03:46:46: RF 0x18 = 0x07401, bits 12-19
  (modeag "cap") 0x07, MODE_AG lines ch=1. The era table for dips is in
  `~/wedge-captures/20261216-0830-daily/scripts/eras3.py` (E5 added).
- Era E4 final (channel 11, control build, Dec 3 20:23:18 to Dec 16
  03:45:43; 35,445 healthy samples, 12.31 days): 9 episodes by rule L, 11
  by rule A, median 8.9; era E1 (unmodified, channel 11, 3.07 days): none
  (2.2 expected at E4's rate: not a difference, review 1).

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
- usbmon capture: the ring holds 10 h (rotation every 75 min, eight files
  kept; the unit runs every 15 min and rotates when the file is over
  20 MB). The rotation times move from day to day (Dec 16: 22:45, 00:00,
  ... 07:30; the eight files held Dec 15 21:30 to Dec 16 07:30). **A
  rotated file ends when the rotation unit starts** (its gzip time is
  about 25 s later); file N+1 starts at that second. Find the times in the
  journal (lines with "Finished usbmon-rotate").
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is
  in), usbmon-wifi, smartlights.
- Tools on the Pi, in `~florian/wedge-tools/` (repair.sh, repair0824.sh,
  regread.py, regwrite.py, rfread.py, rfwrite.py, remote-interrogate-1626.sh,
  rxerr*.py, rtl8xxxu-build/ ...: as before). Analysis scripts are in the
  repo's `tools/`; the daily helpers are in the capture directories (below).

## Next run
1. **Daily (cap 250 turns).** Fetch the eight rotated files and the logs
   with one tar first of all (`--ignore-failed-read`), then the dumps.
   Helpers of Dec 16 in `~/wedge-captures/20261216-0830-daily/scripts/`:
   `pihealth.sh` (move the journal window by a day), `healthperiods2.py`
   and `ratewindows2.py` (they tolerate samples without a number),
   `eras3.py HEALTH` (eras and episodes), `longtest.py SINCE JOURNAL...
   -- MODEAG HEALTH...` (the whole period in journal, modeag.log,
   health.log), `lowruns.py`, `configcount.py`, `runlist.py LIST SCRIPT
   ARGS` (runs a script over the paths of a list), `filetime.py FILE
   [BIN]` (a capture file's time structure), `eventframes.py FILE START A
   B` (frames and transfers per second by capture stamps),
   `healthrows.py` (health rows without the association field),
   `clockalign.py`, `bssids.py`. Older helpers: `check3.py` (Dec 6),
   `erarule.py`, `journalcheck.py`, `reg001d.py` (Dec 8), `rows.py` (Dec
   10), the rx helpers (Dec 6 0908). Steps as in the journals of Dec 14
   and Dec 15. Health samples now carry "beacon/s=-" after a reconnect
   (the old helpers crash on it). Expect: 0 wrong reads, 0x0884 and 0x0E08
   unchanged, cap 0x07, RF 0x18 = 0x07401, 0x0824 = 0x80390004, about
   9.6 beacons/s on channel 1.
   Push only for a counted wrong read, a wedge or a broken service.
2. **A/B nights with the unmodified module** (the reviewers' control for
   the rate without a load; BACKLOG item 14). Announced to the user in the
   push of Dec 16 as an opt-out (WAITING.md): if no "no" has come, start in
   the daily run of Dec 17 after writing the plan into BACKLOG item 14
   (expected counts from the reviews: about one wrong read per 2,000
   channel changes while associated; stop rule; which module is loaded on
   which night goes here under "Stick"; `restore_stock.sh`, then
   `install_patched.sh` the next morning; a wedge on a stock night is
   expected: playbook BACKLOG 1, and the end-of-run check must pass with
   WiFi and smartlights up).
3. The logger's timing against the Pi's periodic jobs (single low samples
   on a 56.0/86.5/142.5-min grid in both eras): BACKLOG item 15.
4. Nov 25 file .3 (`20261125-2047-wedge`, 19:45:05-21:15:03): what the
   stick sent and received before 20:47:19; BACKLOG item 16.
5. The router's event log for Dec 16 was asked for in the push of Dec 16
   (WAITING.md): read it when it arrives (why the router restarted).

## Setup status
- The permission mode (dontAsk + allowlist) refuses, each time tested:
  shell loops and variables, command substitution, process substitution,
  `tee`, `rm`, `git -C`, `xargs`, `cd dir && ...` compounds, `sh -c`,
  `<`/`>` inside inline `python3 -c`, paths outside the working
  directories (one mistyped path refuses the whole command), `echo x=$?`,
  `cmp` on `~/.local/lib/homebots/...`, heredoc python that reads files,
  and ask-opus heredocs over about 8 kB (write the brief into the capture
  directory and point a short heredoc at it). Refused on Dec 16: a
  compound starting with `cd`, a `while read` loop, `xargs -a`.
- Works: absolute paths only (a lone `cd` persists: go back to the repo
  before git); `cmd > file`; `python3 -I script.py`; `;` chains;
  `ssh doorpi 'sudo -n ...'` on its own in a redirected command;
  `ssh doorpi 'sudo -n sh -s' < script`; `ask-opus <<'EOF'` on its own.
- **Never print raw health.log or journal lines unfiltered**: they hold the
  stick's and the AP's addresses (cut windows that reach them showed one
  twice on Dec 16). Use `rows.py`/`healthrows.py`/`bssids.py`.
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
  (details: journals of Dec 2).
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
  rule L in 12.31 days on channel 11 with the control build (Dec 4 17:23,
  17:31, 21:24, 23:19; Dec 5 09:56, 23:57; Dec 6 23:00 and 23:04; Dec 15
  05:29). In the captured ones the AP's beacon was delivered in 47-82 % of
  the intervals against about 90 % around; nothing else in the beacon's
  slot; cause not known. The dip of Dec 15 in the capture (n=1): the weak
  PHY status of the third dip's beacons (42) has no counterpart (1); the
  AP's burst after the beacon was missing more often than in the third
  dip. Next: BACKLOG 13 (the sniffer is item 7; ACRC32 and the MAC counters
  now on channel 1 as well.
- **Single low samples** lie on a grid (gaps of 56.0, 86.5, 142.5 min) in
  the eras of both drivers: probably the logger or a periodic job
  measuring itself (reviews 1 and 3). Check that first (BACKLOG 15); a
  sample below 8.0/s may be a logger timing artifact (not tested).
- **0x001D and 0x1E**: what they reflect is not known. 0x001D = 0x21 for
  28 s while the stick was with a repeater (Dec 16 03:45:59-03:46:26; the
  first excursion with both ends at associations) and 0x31 otherwise since
  Dec 7 (one line Dec 8 10:05:36); 0x1E 0x3E -> 0xCE between the dumps of
  Dec 16 03:27 and 06:27 (earlier changes: Dec 3, Dec 7 15:27, Dec 8 12:27).
- **The Dec 4 differing read of 0x0820** is undecided (the rest of its
  channel change is missing from the capture); a rule that tells it from a
  lost capture line would need a capture with no lost lines around such a
  read.
- **The Nov 25 wedge and the read of 20:47:19**: hypothesis, cannot tell
  (review 3). What would decide: a second receiver (sniffer) and the AP's
  inactivity timeout; neither exists for Nov 25.
- The mechanism's last step (BACKLOG item 2): a write into the shared line
  during the DMA read is inferred; the queuing thread as the writer is
  inferred; all times on one clock and causing it on purpose are open.
- Other sticks and hosts; whether the stick ever answers a register read
  wrongly itself.
- Era E1 vs E4 (dips: none in 3.07 days against 9 in 12.31 days) is not a
  difference (2.2 expected; chance of none 0.11).
