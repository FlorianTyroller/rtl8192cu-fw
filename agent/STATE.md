# Current state (overwrite, keep short)

Updated Dec 23, 2026, by the daily run (08:30 to about 10:45 CET). **The control
build is loaded and the link is healthy**: verified at 08:36 (114 of 114 symbols,
kernel 6.18.50+rpt-rpi-v6). Its first three days, Dec 20 to 23: 0 wrong reads, no
wedge, no beacon loss. The AP is on channel 1 since Dec 22 18:15. One review
(`~/wedge-captures/20261223-0830-daily/review-1.md`): the counts hold; the
hypothesis on 0x0900 cannot tell.

**Watchdog (installed Dec 23 04:07:53): verified during this run.** The agent
published its invocation in `active-run`; the hourly check of 09:07:00 logged
"agent running (last output 0s ago)" and stayed out of the way. The run's own
line in `runs.log` is written when it ends: read it in the next run.

**Changed on the Pi by the Dec 23 run:** `/etc/logrotate.d/usbmon-wifi`,
`rotate 8` -> `rotate 32` (09:08:32). The capture ring keeps about 40 h (about
120 MB on the SD card; 11 GB free) instead of 10 h. logrotate's debug run shows
"(32 rotations)", and a forced rotation at 09:18:08 (same call as the unit, with
-f) moved every file up by one and removed none: nine rotated files kept. From
then on the files are one number higher than in the run's own fetch. The stanza
as it was is kept as
`/var/log/wifi-calmond/agent-archive/usbmon-wifi.logrotate.before-20261223`.

## Linux wireless report

Florian [sent the report](https://lore.kernel.org/linux-wireless/010201a2a08b67e7-4a732f55-fa42-4db3-8d2c-ef1c4cf793f0-000000@eu-west-1.amazonses.com/)
on Dec 23 at 01:37 UTC. Four deliveries were recorded. No resend or
new submission is needed. The [report record](../analysis/upstream.md)
tracks replies, the open 6.18.y question and a proposed hardware test.
Mainline `f7c98e720cad` applied to a temporary source copy. Only local
alignment has been tested as a mitigation on this Pi. **Replies cannot be
checked by the agent** (curl is refused; see "Setup requests").

## A/B nights (BACKLOG 14) • incomplete

- **Control build, Dec 20 08:40 to Dec 23 08:36 (counted Dec 23; one review):**
  no reload, no register write, no wrong read, no outage. Watcher, 1,688 lines:
  0x0884, 0x0E08 and 0x001D at the session's values; only RCR changed.
  health.log: 8,625 samples, beacon-loss counter 0 in all. The captured night of
  Dec 22-23 (channel 1): 0 wrong reads by `tools/readbacks.py`'s three rules in
  4,374 config() calls; 3,319 four-byte reads of 0x0800 with the stick
  associated; six registers at their session's value in every read. No episode
  by rule L or A in era E8 (channel 11, 2.40 days) or E9 (channel 1, 0.60
  days); three mild runs of 7.6-7.9 beacons/s in E8 without a beacon loss.
- Stock Dec 17 08:40:27 to Dec 20 08:39:48. Two outages, both repaired
  by one register write. Three wrong reads captured. Two additional
  events proposed from logs remain hypotheses (review inconclusive).
- [Dec 23 recount](../analysis/wedge.md#dec-23-recount) in associated
  bins, four-byte reads of 0x0800 only. Stock Dec 17–18 through onset
  1 in 3,043, Dec 19 through onset 2 in 3,186, Dec 19–20 0 in 3,179. The
  control build's night of Dec 22-23: 0 in 3,319. Do not pool.
  Fourteen earlier control nights had 44,637 four-byte requests.
- Record replacement nights separately, with actual times and gaps, and
  by channel (the review of Dec 23: eras are compared within a channel
  only). Stay on the control build. No new stock run is scheduled.
- A wrong read or a wedge in a night of the control build is evidence against the
  hypothesis (BACKLOG 1 i): keep the evidence, review, push at once. A wedge run on
  it follows playbook BACKLOG 1 as revised there (0x0824, RF 0x18, 0x0884; 0x0E08
  needs no write); while the driver may be scanning, read RF 0x18 only
  (`rfread.py --regs 18:19`); no reload before the evidence is copied.
- **`tools/readbacks.py` on a file that holds a reload** can count the first config()
  reads as events when the capture lost lines of the driver's init: on Dec 17 and Dec 20
  the first readback of RF 0x18 (BACKLOG 6), on Dec 20 also one read of 0x0800 = the IQ
  calibration's saved value, whose write-back (rtl8xxxu_core.c:3372) is missing from the
  capture (inferred; review 1: likely; the capture of Dec 17 shows that write on the
  wire). Count files that start after a reload, or set those events aside with the
  reason. Not a wrong read, as far as the files show.
- **`tools/readbacks.py` prints no NOTE line** for a 'cut' case or a
  channel-only RF readback; its summary counts them under "not wrong reads".
  To see one: `scripts/cut0824.py` or `scripts/rcontext.py` of
  20261223-0830-daily (the 'cut' read of Dec 23 returned the session's value;
  the lines of one channel change were lost before it).
- The reviewer's control for a rate without a load (not planned): stock nights from
  fresh reloads on the control nights' channel, every night counted whether or not a
  wedge happened.

## Evidence of the Dec 23 run

`~/wedge-captures/20261223-0830-daily/` (README.txt is the index): the ring of
Dec 22 22:00 to Dec 23 08:31, the logs of Dec 20-23, every dump, the journal of
the three days and of Dec 17 09:25-12:28, review-1.md. New helpers in its
`scripts/`: `modeagruns.py`, `dumptable.py`, `rcontext.py`, `wrong0820.py` (a
sweep with a process pool), `cut0824.py`, `eras4.py` (with E9), `pistate.sh`,
`ring32.sh`, `fetch-night.sh` (a glob for the rotated files).

## Kept from Dec 17-20 (swap and setup notes)
- `restore_stock.sh` (Dec 17) and `install_patched.sh` (Dec 20): reload, USB reset,
  firmware, authenticated, activated in about 15 s each; the five services stayed up
  through both; the same five journal lines of priority warning or higher (the kernel's
  "Disabling MAC timed out" and four udev lines).
- Which code is in memory: `tools/whichmodule.py` (the two builds share a srcversion;
  the control build's code is 16 bytes longer). Run:
  `ssh doorpi 'sudo -n python3 -I - /home/florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko /home/florian/wedge-tools/rtl8xxxu-build/build-patched/rtl8xxxu.ko /lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko' < tools/whichmodule.py`.
  The last line names the file(s) that agree at all 114 symbols.
- After a reload (Dec 17 and Dec 20 alike): 0x001D 0x41 twice, 0x21 once, then 0x31;
  0x0900 = 0 right after the load; MODE_AG 0x0F401 then 0x07401 at init; the health
  sample right after the load has no rate and the counters restart.
- Setup, observed: the capture is rotated by the `usbmon-rotate` unit (every 15 min
  when over 20M) and by the system's daily `logrotate.service`; both read
  `/etc/logrotate.d/usbmon-wifi` with their own state files. Take a file's time from
  the "rotated" lines of `modeag.log`. That line of the MODE_AG logger shows the last
  value it logged, not the register's value at that moment, and its "change" line after
  a rotation is not a register change (it logs changes of bits 12-19 only).

## Run policy
- Daily runs are capped at 250 turns; experiments may run again. Wedge runs stay
  unlimited.
- Keep the control build in place during follow-up monitoring.

## Stick at the Dec 23 check (08:36 and 09:03)
- Loaded: **control build since Dec 20 08:39:48** (sha256 08be3112... in
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`, checked in memory 08:36). The
  unmodified build (sha256 4d043f27...) is
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko`; `restore_stock.sh` puts it
  back.
- AP on **channel 1 since Dec 22 18:15** (between the MODE_AG logger's lines of
  18:15:20 and 18:15:32; a channel switch without a disconnect; eight kernel lines
  "cannot understand ECSA IE operating class, 4, ignoring" at 17:51:25-26). Channel
  11 from Dec 18 22:50:36 to then.
- Registers at 08:36: 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = 0x83040000,
  0x0900 = 0x00000000, 0x086C = 0x00282828, 0x0838 = 0, 0x0824 = 0x80390004,
  0x0820 = 0x01000100, 0x001D = 0x31 (in every watcher line since Dec 20), byte
  0x1E = 0xCE in the 24 dumps since Dec 20 09:27 (0x3E in the unmodified
  session's dumps), RF 0x18 = 0x07401 (two passes agree; 0x0740B on channel 11).
- Last register write Dec 19 18:08:40. Last reload Dec 20 08:39:48.
- Era table for dips: `~/wedge-captures/20261223-0830-daily/scripts/eras4.py`
  (E8: channel 11, control build, Dec 20 08:40:04 to Dec 22 18:15:26, 2.40 days: no
  episode; E9: channel 1, control build, from Dec 22 18:15:26: no episode to Dec 23
  08:32, median 9.4).
- Era E4 as it ended (channel 11, control build, Dec 3 20:23:18 to Dec 16 03:45:43;
  12.31 days): 9 episodes by rule L, 11 by rule A. E5, E6, E7: none.

## Running on the Pi at the Dec 23 check
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`; the log holds the 1 + 8 writes of Dec 18-19, nothing
since).
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30): `modeag.log`.
  Gone after a reboot; recreate as in wedge.md "Current monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16): six registers
  (0x0884, 0x0E08, 0x001D, 0x06B8, 0x0522, 0x0608) once a second, a line per change ->
  `markers.log`. Its 0x0884 line with another value than 000004D5 marks the wedge of
  the 0x0884 kind; a 0x0E08 line with another value than 0390282A needs investigation
  against the USB capture. 0x0900 is not watched: the three-hourly dumps show it.
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27 ->
  `/var/log/wifi-calmond/controls/dump-*.txt` (with the guarded `rfread.py`: no RF
  table if a scan is on at that moment). A dump's first lines name the network.
- usbmon capture: **the ring keeps 32 rotated files since Dec 23 09:08:32 (about
  40 h; before: eight files, 10 h)**, rotated by the `usbmon-rotate` unit every
  15 min when over 20M (45-81 min a file) and by the daily `logrotate.service`.
  A rotated file ends when the rotation starts. The logger's event snapshots
  copy only the live file and `.1.gz` and `.2.gz`.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is in), usbmon-wifi,
  smartlights. None restarted since November (wifi-calmond since Nov 29).
- Tools on the Pi, in `~florian/wedge-tools/` (regread.py, rfread.py with the guard,
  rfwrite.py, regwrite.py = the repo's; repair.sh, repair0824.sh, rtl8xxxu-build/ with
  `restore_stock.sh` and `install_patched.sh`). `/usr/local/sbin/` holds regread.py,
  rfread.py (the guarded one) and regdump.sh.
- NetworkManager: `nmcli device disconnect` blocks a device's autoconnect until a
  manual activation; after `nmcli connection up` it auto-connects again (probed Dec 19
  17:42).

## Next run
1. **Next daily run (cap 250 turns). Count the day on the wider ring.**
   - Ring (confirmed on Dec 23 by a forced rotation at 09:18:08: nine files kept,
     none removed): the count of rotated files in `ls -la /var/log/usbmon-wifi.log*`
     must grow to 32 and then stay. If files vanish at eight again, read
     `/etc/logrotate.d/usbmon-wifi` (it must say `rotate 32`) and the journal of
     `usbmon-rotate`.
   - Read this run's line in `~/.local/share/doorpi-agent/runs.log` (its rc): the
     last proof of the watchdog fix.
   - Fetch first of all with a copy of
     `~/wedge-captures/20261223-0830-daily/scripts/fetch-night.sh`: the files
     rotated since the last fetch (after Dec 23 08:00:12; their times from the
     "rotated" lines of `modeag.log`; `.1.gz` is the short file of 09:00:28-09:18:08),
     listed oldest first; all 32 are about
     130 MB: `ssh doorpi 'sudo -n sh -s' < script > <capture>/fetch.tgz`; tar
     warns about the live file, the archive is fine.
   - Then as on Dec 23: `tools/readbacks.py --carry` (files oldest first);
     `tools/assocsplit.py --device 1:013`; `reads0824.py` through `runlist.py` for
     0x0884 (000004D5), 0x0E08 (0390282A), 0x0824 (80390004), 0x0820 (01000100),
     0x0800 (83040000), 0x0900 (00000000); health.log (`eras4.py` with E9;
     `scanwindows.py` before quoting counts below 8.0/s; eras within a channel
     only); the watcher (`markersum.py` since sample 1,983,699); the journal
     (`journalcount.py` since Dec 23 08:38); the dumps (`dumptable.py`).
   - A wrong read or a wedge on the control build: copy the evidence first (capture,
     dumps, watcher lines, journal), ask-opus, push at once; do not reload before the
     evidence is copied.
   - Otherwise no push.
2. 0x0900: a hypothesis only (wedge.md "Dec 23, daily run"). If a dump or a read
   ever shows another value than 0: note the three-hour window, fetch the ring at
   once (it holds 40 h), find the first read that returns the new value with its
   context (`scripts/rcontext.py`), ask-opus before attributing it.
3. Other items: 2 iii (the one-clock trace: needs the unmodified module under load, in
   a run that can repair a wedge); 15 (the reviewer's controls); 16 (a) and the
   MODE_AG logger change proposed under 16 (b).
4. Upstream: cannot be checked by the agent (setup request). Record any new public
   reply or confirmed backport in `analysis/upstream.md` when it is reported.
   Leave outgoing correspondence to Florian. Review the Dec 16 router log if
   provided (WAITING.md).

## Setup status
- The permission mode (dontAsk + allowlist) refuses, each time tested:
  shell loops and variables, command substitution, process substitution,
  `tee`, `rm`, `git -C`, `xargs`, `cd dir && ...` compounds, `sh -c`,
  `sh script.sh`, `<`/`>` inside inline `python3 -c`, paths outside the
  working directories (one mistyped path refuses the whole command),
  `echo x=$?`, heredoc python that reads files, and ask-opus heredocs over
  about 8 kB (write the brief into the capture directory and point a short
  heredoc at it). Refused on Dec 19: `cd dir && for f in ...; do ...; done`,
  `X=...;` anywhere in a command, `sh -n script`. Refused on Dec 20: a chain
  of `mkdir -p ...` with a `cp` of a glob (each alone passes; `cp` with
  explicit paths passes). Refused on Dec 23: a glob in a directory part of a
  path (`.../wedge-captures/2026121[6-9]*`), curl (also Dec 1), `echo exit=$?`,
  a chain starting with `cd dir;`. The system awk is mawk (no `mktime`: time windows go
  through a Python helper).
- Works: absolute paths only (a lone `cd` persists: go back to the repo
  before git); `cmd > file`; `python3 -I script.py`; `;` chains;
  `ssh doorpi 'sudo -n ...'` on its own in a redirected command;
  `ssh doorpi 'sudo -n sh -s [ARG...]' < script` (arguments reach the
  script; the script may loop, sleep or edit a root file);
  `ssh doorpi 'sudo -n python3 -I - ARGS' < script`;
  `ssh doorpi 'cat > path' < repo/tool` (**always with the `<`: a forgotten
  one truncated `/usr/local/sbin/rfread.py` on Dec 19, rewritten within a
  minute: compare sha256 on both sides after every copy**); `ask-opus
  <<'EOF'` on its own, also with `run_in_background: true`; `sed 's/a/b/g' in >
  out`; `zcat file.gz | awk '(...) {print ...}' | cut > out`; `find DIR -name
  '...' | grep -E '/(a|b)' | sort > list`; a glob in the last part of a path;
  a process pool inside a helper (`concurrent.futures.ProcessPoolExecutor(12)`):
  537 capture files in about 8 min.
- **Never print raw health.log or journal lines unfiltered**: they hold the
  stick's and the AP's addresses. Use `healthrows.py`, `journalmask.py`
  (it takes JOURNAL START END: without them it fails), `nmsummary.py`. The
  avahi lines of a journal window carry the Pi's IPv6 addresses; the
  swap script's output and `linkcheck.sh` print the IPv4 address and the
  dmesg lines the MACs: read those files through a `sed` that masks them.
  **The first lines of a dump name the BSSID and the SSID**: print only
  lines that start with an address (`scripts/dumptable.py`).
- A command in a chain that reads a root-only file without sudo prints
  nothing and can pass for "no such entry": check the exit code.
- Long lists of paths go into a file under the capture directory and
  `scripts/runlist.py` (`runlist.py LIST SCRIPT ARGS`: the script gets the
  paths as its last arguments).
- Write a helper once, carefully: three helpers of Dec 19, four of Dec 20 and
  one of Dec 23 (a table of dumps that matched only the 16-aligned rows) failed on
  their first runs (argument order; a comment line in an event
  file; a lost callback; a row pattern); test it on a cheap call. A helper that imports the
  parser of `tools/readbacks.py` needs `sys.path.insert(0, repo/tools)`.
- `zcat` on a plain file prints nothing: look at the suffix.
- Keep raw listings small: one awk window of a few seconds can print hundreds
  of control lines; write them to a file and read the lines that matter. An
  output that may be long goes to a file first: three listings of Dec 23
  (a directory of 160 files, a sweep's file list, 67,849 lines of a helper
  with a too wide rule) were far longer than needed.
- The journals hold identifiers: nothing of them goes into the repo.
- usbmon's stamp wraps every 4096 s (`WRAP_US` in `tools/readbacks.py`): a
  raw stamp has two places in a longer file (Dec 20: I read the three-hourly
  dumps as 23:18, 03:46 and 05:52 before seeing it). Two tools count a
  file's time from origins 26 to 39 ms apart (first control transfer against
  first line): never mix their times in one bracket.
- **Count frames of the stick with a tool that filters the device**
  (`scripts/bulkcount2.py`, `tools/scanstats.py`): the Pi's USB Ethernet
  adapter is on the same bus (`bulkcount.py` of Dec 18 did not: ERRATA 25).
- **Count reads of one register with the length as a filter**: the
  three-hourly register dump reads 8 bytes a transfer.
- **A sweep over `~/wedge-captures` sees every old event up to ten times**: the
  logger's `events/` and `agent-archive/` directories are copied into each
  capture directory since Dec 5. Leave `*/wifi-calmond/` and `*/var/log/` out,
  or tell the copies apart by stamp and count (Dec 23: 184 places, 26 distinct).
- Readers of the stick's registers on the Pi, known: the driver; the
  register watcher (six registers a second); the logger (0x0DA6, 0x0DA8,
  0x01C4); the three-hourly dump (0x0000:0x1000, 8 bytes a transfer, then
  `rfread.py --passes 3`); and what a run starts. An 8-byte read of 0x0800
  in a capture is the dump, not a differing read of the register.
- On this kernel: kprobes on the rtl8xxxu module arm but never fire;
  kprobes on kernel functions and the ftrace function tracer work.
  `/proc/kcore` is not compiled in.
- ask-opus saves its answer under `~/.local/share/doorpi-agent/reviews/`;
  copy it into the capture directory. Reviews succeeded on Dec 19, 20 and
  23 despite the earlier expiry estimate. Check actual authentication
  errors before diagnosing a failed review. The reviewer had no shell on
  Dec 23: it recounts from text files only, so **re-add every total before it
  goes into a brief** (two totals of Dec 23 were 100 too high and went
  unremarked).
- Brief a review with claims and raw paths only. Take a code path from the
  source's order, not from grep hits: the review of Dec 20 found the wrong
  step in my brief (the write that restores the IQ calibration's saved
  register, not the one that enables CCK and OFDM). Where the word of a stale
  buffer comes from, name the last transfer that placed data in it (the
  review of Dec 23: the write of 0x0800 one transfer earlier, not the read
  two transfers earlier).

## Setup requests
- *(Applied 2026-12-11: the two unit name classes `wifi-*` / `wedge-*`; the
  inbox trigger of `doorpi-check`.)*
- **Web access for the upstream check (asked Dec 23).** The agent cannot read
  lore.kernel.org or the stable queue: curl is refused. Either allow read-only
  `curl -fsSL -m 40 <url>` for `https://lore.kernel.org/` and
  `https://git.kernel.org/`, or let the hourly check save the thread's page and
  the `queue-6.18` listing once a day where the agent reads them.
- **ESP32 sniffer: built and flashed 2026-12-11 by the user's Claude
  session** (board "S1"; `tools/esp32-sniffer/README.md`). Configured
  with the stick's and the AP's addresses of that day. Open: how it logs
  at the Pi (UDP over WiFi with credentials and its own charger was
  recommended, to keep the Pi's USB bus unchanged; not decided), and the
  PlatformIO permission below (still pending). The AP is on channel 1
  since Dec 22 18:15 (channel 11 on Dec 18-22). Verify the channel again
  before a field test.
- **Permission for future ESP32 builds and flashes.** PlatformIO
  (`"Bash(/home/florian/.venvs/pio/bin/pio:*)"` in
  `agent/bin/glm-settings.json`) was requested for the agent.
  On Dec 19 the host received nine frames from the adapter over USB in
  71 minutes while continuing to send frames to it. A second receiver
  could show which transmissions reached the air (BACKLOG 7 and 13).
- **The hourly check's rule delays wedge runs by 10 to 70 minutes** (it
  needs 20 bad samples = 10 min, then the next full hour: the onset of
  Dec 19 at 16:04 was found at 17:07; Dec 18 at 07:34 was found at 08:08).
  If that is to change, a second look inside the hour (at :37) would halve
  the mean delay; the reviewer of any such change comes first (it is a
  change of `agent/bin/`, which the agent must not make).
- The last verified driver was the self-built alignment module in
  `updates/`. Verify the kernel release and the loaded module after any
  upgrade. A local build may override a packaged backport. The Dec 20
  symbol check above covers the two original builds only.

## Open threads
- **The wedge of Dec 19 (0x0884; two reviews):** which single bits of the wrong
  word's upper bytes stop the reception: bits 16, 17, 18, 19, 20, 21, 23 (byte 2 =
  0xBF) and 24, 25, 31 (byte 3 = 0x83), ten to try alone (bit 14 differs too and did
  nothing with bit 10; ERRATA 26 corrects the list of Dec 19); the low byte 0xD5 with
  the upper bytes; the same with 0x0E08 at its init value (observed after the Dec 20
  reload); whether the stick still transmits (a second receiver: BACKLOG 7); why three
  authentication attempts after the write-back went unanswered in two provoked cycles.
  0x0884 is REG_FPGA0_ANALOG2. Only bit 10 is named (FPGA0_ANALOG2_20MHZ,
  rtl8xxxu_regs.h:975–976). The Dec 19 test also had 0x0900 at 0x83040000.
- **The wedge of Dec 18 (RF 0x18; one review):** the read was not traced (BACKLOG 2
  iii); why the AP drops the stick 16-40 s after the wrong write; the stick went on
  receiving after it (ERRATA 25 for the figures).
- **Three registers, one form of wrong word.** Every wedge with a captured read is a
  wrong read of word form (a) or (b) written back by the driver: RF 0x18 via 0x08B8
  (Dec 1, Dec 2, Dec 18), 0x0824 (Dec 2), 0x0884 (Dec 19). Nov 10 and Nov 25 are of
  the 0x0824 kind by their dumps (hypothesis). The mechanism of the wrong read itself is
  unchanged (BACKLOG item 2: hypothesis, strongly supported; its last step is
  inferred).
- **0x0900** (REG_FPGA1_RF_MODE): zero after each load; 0x83040000 in the 23 dumps of
  the unmodified session from Dec 17 12:27 to Dec 20 06:27 (zero at 09:27 that day);
  zero in the control session through Dec 23 06:27 (24 dumps, 3,346 captured reads).
  The driver rewrites it at every channel change with what it read
  (rtl8xxxu_gen1_config_channel, rtl8xxxu_core.c:1230-1236 of the built source).
  A stale read written back is a hypothesis (review of Dec 23: cannot tell; the
  device returning that word would give the same capture; the firmware is not
  excluded; no capture holds the change). Not counted among the wrong reads.
- **Wrong reads of 0x0820 (BACKLOG 16 b; not reviewed):** nine captured, all with the
  driver's next write to 0x0840 and the next readback of 0x08B8 at bits 12-19 = 0x00;
  the readback before was 0x07 once and 0x00 eight times. The MODE_AG logger shows the
  first of a session only. Seventeen other differing reads of 0x0820 are capture
  artefacts by the tool's rule.
- **Not judged in a night's count** (review of Dec 20, Q2): transfers longer than 2 ms
  in the capture (1,437 in the night of Dec 22-23), RF readbacks that differ in the
  channel only, reads outside config().
- **Beacon-rate dips**: nine episodes by rule L in 12.31 days on channel 11 with the
  control build (E4); none in E5, E6, E7, E8, E9 (7.10 days; E8 on channel 11,
  2.40 days). On channel 11 the single low samples are scan windows as before
  (BACKLOG 15); of the low samples without a scan none lies within 30 s of a capture
  rotation or a three-hourly dump (Dec 19-20: n=5; not re-checked for the 10 of Dec
  20-22). Seven single samples since Dec 20 with a signal below -70 dBm or 0 and a
  normal rate: not looked into.
- **0x001D and 0x1E**: what they reflect is not known. 0x001D reads 0x21 or 0x31 and
  changed at (re)associations on Dec 19 (0x21 since 18:08:43 through the night; 0x31
  after the reload of Dec 20; 0x31 through the channel switch of Dec 22). Byte 0x1E
  (unnamed) 0xCE in the dumps of the control session, 0x3E in those of the unmodified
  session of Dec 17-20 (and on Dec 8-20 before), 0xCE on Dec 7-8.
- **The first readback of RF 0x18 after a reload** gives 0x07401 against the 0x0F401
  written, with both builds (BACKLOG 6).
- **The Dec 4 differing read of 0x0820**: undecided (soak-mode note in BACKLOG). The
  sweep of Dec 23 found it in the form of the sixteen reads of Dec 2 that the tool
  sets aside (an RF readback word, no following write to 0x0840, the rest of its
  channel change missing from the capture): an artefact is the likely reading
  (n=1; not reviewed).
- **The Nov 25 wedge and the read of 20:47:19**: hypothesis, cannot tell.
- **The wedged dumps**: with a control of the unassociated healthy stick (Dec 19: two
  dumps of the same session) the wrong word is the only difference that is not state or
  time; no byte is common to the 14 wedged dumps of six events and absent from the five
  controls. Byte 0x08F4 (unnamed) read 09 in both dumps of Dec 19 against 0E-1B in 155
  healthy dumps and 1A, 1B, 14, 1A in the four of the night of Dec 19-20: a candidate
  for nothing until seen again (0x10-0x1B in the 27 dumps of Dec 20-23).
- Other sticks and hosts; whether the stick ever answers a register read wrongly
  itself.
- Why the capture's rotation times move from day to day: not looked into (the unit
  rotates only when the file is over 20M at its 15-minute check: the files of Dec 19-20
  were 74.8-75.1 min long at night and 45.1 min at 08:00-08:45; 60.0 min at 08:00-09:00
  on Dec 23).
