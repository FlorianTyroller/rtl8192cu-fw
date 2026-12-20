# Current state (overwrite, keep short)

Updated: 2026-12-20, about 09:20 (daily run of 08:30 to about 09:20; link checks 08:58:47 and 09:15:27)

## A/B nights (BACKLOG item 14): both unmodified nights are counted; the Pi is on the control build again
- **Loaded: the control build since Dec 20 08:39:48** (the reload of the daily run; link
  08:40:04; in memory: `tools/whichmodule.py` 114 of 114 at 08:41).
- **The unmodified build ran Dec 17 08:40:27 to Dec 20 08:39:48** (71 h 59 min, one
  session): two wedges, each repaired with one register write (Dec 18 07:34, RF 0x18;
  Dec 19 16:03, 0x0884); five wrong reads known (three captured, two inferred from logs).
  Its captured blocks, each for itself (review of Dec 20: not a rate):
  - night Dec 17-18, channel 1: 1 wrong read in 3,046 reads of 0x0800 with the stick
    associated (the wedge's own read);
  - Dec 19 06:00-17:13, channel 11: 2 in 3,351 (one harmless, one the wedge's own);
  - **stock night 2, Dec 19 22:00:12 to Dec 20 08:00:11, channel 11: 0 in 3,182; no
    wedge, no disconnect, no beacon loss**;
  - the 39.6 min before the reload: 0.
  Sum 3 in 9,579 is arithmetic only: the blocks differ in channel, register state and
  time of day, the first ends at its wedge read, about 21 uncaptured hours with the two
  inferred reads are left out (review of Dec 20, Q3).
- Exposure of the control build: fourteen captured nights Dec 3-4 to Dec 16-17 hold
  44,679 reads of 0x0800 with the stick associated (recounted Dec 20); 0 wrong reads by
  the long test's count of Dec 16 (not recounted).
- **What is left:** the nights Dec 20-21 and Dec 21-22 on the control build. The run of
  Dec 21 stays on it. The run of Dec 22 counts both sides and ends the test with a review
  before anything about the test's result is published. The Pi stays on the control build.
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
- The reviewer's control for a rate without a load (not planned): stock nights from
  fresh reloads on the control nights' channel, every night counted whether or not a
  wedge happened.

## Latest: the daily run of Dec 20
- Stock night 2 counted (above): `readbacks.py --carry` 0 wrong reads in 4,323 config()
  calls; no 4-byte read of 0x0824, 0x0884, 0x0E08, 0x0820, 0x0800, 0x0900 differed from
  the session's value; 118 scans; 14 samples below 8.0/s (9 with a scan in the window,
  5 without), no episode by rule L or A. Since the repair of Dec 19 17:28 no beacon loss.
- Then `install_patched.sh`: installed 08:39:16, reload 08:39:48, authenticated
  08:39:58, activated 08:40:03; the five services stayed up; 0x0E08 = 0x0390282A and
  RF 0x18 = 0x0740B again. No register write.
- One review (review-1.md in the capture directory): the counts hold; the sum of the
  three stock blocks is not a rate; my explanation of the 0x0800 event named the wrong
  code step (corrected from the source); the candidate bits for the 0x0884 single-bit test
  were listed wrong on Dec 19 (ERRATA 26; BACKLOG 3 corrected).
- The control build's fourteen nights recounted by reads of 0x0800 (44,679).
- Evidence: `~/wedge-captures/20261220-0830-daily/` (README.txt is the index). Helpers
  in its `scripts/`: `longlist.py`, `reads0824.py` (reads of one register of 4 bytes
  against a value), `ctlwindow.py`, `eras4.py` (with E8), `postswap-day.sh`.
- Nothing new in the inboxes for this project (photodrop holds photos of a set-top box's
  circuit board and audio clips of Dec 18-19: other projects).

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
  when over 20M) and by the system's daily `logrotate.service`. Take a file's time from
  the "rotated" lines of `modeag.log`. That line of the MODE_AG logger shows the last
  value it logged, not the register's value at that moment, and its "change" line after
  a rotation is not a register change (it logs changes of bits 12-19 only).

## Run policy
- Daily runs are capped at 250 turns; experiments may run again. Wedge runs stay
  unlimited.
- The module of the Pi follows the schedule above until the A/B test ends; then the
  control build stays.

## Stick
- Loaded: **control build since Dec 20 08:39:48** (sha256 08be3112... in
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`); in memory, checked 08:41. The
  unmodified build (sha256 4d043f27...) is
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko`; `restore_stock.sh` puts it
  back.
- AP on channel 11 since Dec 18 22:50:36. Registers of the session at 08:58:47:
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = 0x83040000, 0x0900 = 0x00000000,
  0x086C = 0x00282800, 0x0838 = 0, 0x0824 = 0x80390004, RF 0x18 = 0x0740B, 0x001D =
  0x31 since 08:40:00.
- Last register write Dec 19 18:08:40. Last reload Dec 20 08:39:48.
- Era table for dips: `~/wedge-captures/20261220-0830-daily/scripts/eras4.py` (E7:
  channel 11, unmodified, Dec 18 22:50:36 to Dec 20 08:40:04, 1.35 days: no episode;
  E8: channel 11, control build, from Dec 20 08:40:04).
- Era E4 as it ended (channel 11, control build, Dec 3 20:23:18 to Dec 16 03:45:43;
  12.31 days): 9 episodes by rule L, 11 by rule A. E5, E6, E7: none.

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`; the log holds the 1 + 8 writes of Dec 18-19, nothing
since).
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30): `modeag.log`.
  Gone after a reboot; recreate as in wedge.md "Current monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16): six registers
  (0x0884, 0x0E08, 0x001D, 0x06B8, 0x0522, 0x0608) once a second, a line per change ->
  `markers.log`. Its 0x0884 line with another value than 000004D5 marks the wedge of
  the 0x0884 kind; a 0x0E08 line with another value than 0390282A is a wrong read on
  the control build.
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27 ->
  `/var/log/wifi-calmond/controls/dump-*.txt` (with the guarded `rfread.py`: no RF
  table if a scan is on at that moment).
- usbmon capture: the ring holds 10 h (eight files; rotated by the `usbmon-rotate` unit
  every 15 min when over 20M and by the daily `logrotate.service`). A rotated file ends
  when the rotation starts.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is in), usbmon-wifi,
  smartlights. None restarted since November.
- Tools on the Pi, in `~florian/wedge-tools/` (regread.py, rfread.py with the guard,
  rfwrite.py, regwrite.py = the repo's; repair.sh, repair0824.sh, rtl8xxxu-build/ with
  `restore_stock.sh` and `install_patched.sh`). `/usr/local/sbin/` holds regread.py,
  rfread.py (the guarded one) and regdump.sh.
- NetworkManager: `nmcli device disconnect` blocks a device's autoconnect until a
  manual activation; after `nmcli connection up` it auto-connects again (probed Dec 19
  17:42).

## Next run
1. **Daily run of Dec 21 (cap 250 turns): stay on the control build.** Fetch first of
   all with a copy of `~/wedge-captures/20261220-0830-daily/scripts/fetch-night.sh`
   (drop `wifi-calmond/events` from its list unless a wedge is suspected: it made the
   archive 102 MB): `ssh doorpi 'sudo -n sh -s' < script > <capture>/fetch.tgz`; tar
   warns about the live file, the archive is fine.
   - The night Dec 20 22:00 to Dec 21 08:00: `tools/readbacks.py --carry` over the ring
     (files oldest first); `assocsplit.py` (reads of 0x0800 by association);
     `reads0824.py` through `runlist.py` for 0x0884 (000004D5), 0x0E08 (0390282A),
     0x0824 (80390004), 0x0820 (01000100), 0x0800 (83040000); health.log (`eras4.py`:
     E8 goes on; dips by rule L; `scanwindows.py` before quoting counts below 8.0/s);
     the watcher (every line: 0x0884 and 0x0E08 must keep those values); the dumps.
   - Helpers: `~/wedge-captures/20261220-0830-daily/scripts/` has the newest copies
     (healthsum.py, healthperiods2.py, ratewindows2.py, eras4.py, scanwindows.py,
     lowruns.py, configcount.py, assocsplit.py, filetime.py, nmsummary.py,
     journalcount.py, journalmask.py, bulkcount2.py, postswap.sh, pihealth.sh,
     runlist.py, longlist.py, reads0824.py, ctlwindow.py, fetch-controls.sh). A file
     longer than 4096 s holds every raw stamp twice: use the tools' file time, never
     a raw stamp, for a clock time. Last watcher line before this run ended: sample
     1,726,059 at 08:55:15.
   - A wrong read or a wedge on the control build: copy the evidence first (capture,
     dumps, watcher lines, journal), ask-opus, push at once; do not reload before the
     evidence is copied.
   - Otherwise no push.
2. **Daily run of Dec 22: the end of the test.** Fetch and count the night Dec 21-22 as
   above; then both sides by reads of 0x0800 with the stick associated (unmodified: the
   four blocks of Dec 17-20; control: the fourteen nights + the nights of Dec 20-21 and
   Dec 21-22) and the wedges against the exposure; the stock blocks each for itself; one
   review before anything about the result goes into wedge.md or the README; the Pi
   stays on the control build. Then, in that run if turns are left or in the next:
   BACKLOG item 3 (the single bits of 0x0884: the plan is written there).
3. Other items: 2 iii (the one-clock trace: needs the unmodified module under load, in a
   run that can repair a wedge); 15 (the reviewer's controls); 16 and 17.
4. The router's event log for Dec 16 (WAITING.md): read it when it arrives.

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
  explicit paths passes). The system awk is mawk (no `mktime`: time windows go
  through a Python helper).
- Works: absolute paths only (a lone `cd` persists: go back to the repo
  before git); `cmd > file`; `python3 -I script.py`; `;` chains;
  `ssh doorpi 'sudo -n ...'` on its own in a redirected command;
  `ssh doorpi 'sudo -n sh -s [ARG...]' < script` (arguments reach the
  script); `ssh doorpi 'sudo -n python3 -I - ARGS' < script`;
  `ssh doorpi 'cat > path' < repo/tool` (**always with the `<`: a forgotten
  one truncated `/usr/local/sbin/rfread.py` on Dec 19, rewritten within a
  minute: compare sha256 on both sides after every copy**); `ask-opus
  <<'EOF'` on its own, also with `run_in_background: true`; `sed 's/a/b/g' in >
  out`; `zcat file.gz | awk '(...) {print ...}' | cut > out`.
- **Never print raw health.log or journal lines unfiltered**: they hold the
  stick's and the AP's addresses. Use `healthrows.py`, `journalmask.py`
  (it takes JOURNAL START END: without them it fails), `nmsummary.py`. The
  avahi lines of a journal window carry the Pi's IPv6 addresses; the swap
  script's output and `linkcheck.sh` print the IPv4 address and the dmesg
  lines the MACs: read those files through a `sed` that masks them.
- A command in a chain that reads a root-only file without sudo prints
  nothing and can pass for "no such entry": check the exit code.
- Long lists of paths go into a file under the capture directory and
  `scripts/runlist.py` (`runlist.py LIST SCRIPT ARGS`: the script gets the
  paths as its last arguments).
- Write a helper once, carefully: three helpers of Dec 19 and four of Dec 20
  failed on their first runs (argument order; a comment line in an event
  file; a lost callback); test it on a cheap call. A helper that imports the
  parser of `tools/readbacks.py` needs `sys.path.insert(0, repo/tools)`.
- `zcat` on a plain file prints nothing: look at the suffix.
- Keep raw listings small: one awk window of a few seconds can print hundreds
  of control lines; write them to a file and read the lines that matter.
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
- Readers of the stick's registers on the Pi, known: the driver; the
  register watcher (six registers a second); the logger (0x0DA6, 0x0DA8,
  0x01C4); the three-hourly dump (0x0000:0x1000, 8 bytes a transfer, then
  `rfread.py --passes 3`); and what a run starts. An 8-byte read of 0x0800
  in a capture is the dump, not a differing read of the register.
- On this kernel: kprobes on the rtl8xxxu module arm but never fire;
  kprobes on kernel functions and the ftrace function tracer work.
  `/proc/kcore` is not compiled in.
- ask-opus saves its answer under `~/.local/share/doorpi-agent/reviews/`;
  `cp` it into the capture directory. The sign-in it uses ends between
  Dec 16 and Dec 19 (audit of Dec 13): it worked on Dec 19 at 17:54 and
  18:12 and on Dec 20 at 08:58; the weekly audit will fail once it has
  expired unless `claude auth login` or `claude setup-token` is run.
- Brief a review with claims and raw paths only. Take a code path from the
  source's order, not from grep hits: the review of Dec 20 found the wrong
  step in my brief (the write that restores the IQ calibration's saved
  register, not the one that enables CCK and OFDM).

## Setup requests
- *(Applied 2026-12-11: the two unit name classes `wifi-*` / `wedge-*`; the
  inbox trigger of `doorpi-check`.)*
- **ESP32 sniffer: built and flashed 2026-12-11 by the user's Claude
  session** (board "S1"; `tools/esp32-sniffer/README.md`). Configured
  with the stick's and the AP's addresses of that day. Open: how it logs
  at the Pi (UDP over WiFi with credentials and its own charger was
  recommended, to keep the Pi's USB bus unchanged; not decided), and the
  PlatformIO permission below (still not granted). The AP is on channel 11
  since Dec 18 22:50:36: the sniffer's fixed channel (11) fits.
- **Build and flash the ESP32 sniffer**: allow the agent to run PlatformIO
  (`"Bash(/home/florian/.venvs/pio/bin/pio:*)"` in
  `agent/bin/glm-settings.json`). Why it matters: in the wedge of Dec 19
  (wrong 0x0884) the stick received nothing while the host kept handing it
  frames; whether those frames reach the air can only be told by a second
  receiver (BACKLOG items 7 and 13).
- **The hourly check's rule delays wedge runs by 10 to 70 minutes** (it
  needs 20 bad samples = 10 min, then the next full hour: the onset of
  Dec 19 at 16:04 was found at 17:07; Dec 18 at 07:34 was found at 08:08).
  If that is to change, a second look inside the hour (at :37) would halve
  the mean delay; the reviewer of any such change comes first (it is a
  change of `agent/bin/`, which the agent must not make).
- For the user to know: the Pi runs a self-built rtl8xxxu that is not from
  the Raspberry Pi kernel package (the control build, which is loaded now).
  If the kernel is upgraded, the `updates/` module stays and is used with
  the new kernel only if it rebuilds against it; check after any kernel
  update, or run `restore_stock.sh` first. The long test of Dec 16 is the
  reason to keep it.

## Open threads
- **The wedge of Dec 19 (0x0884; two reviews):** which single bits of the wrong
  word's upper bytes stop the reception: bits 16, 17, 18, 19, 20, 21, 23 (byte 2 =
  0xBF) and 24, 25, 31 (byte 3 = 0x83), ten to try alone (bit 14 differs too and did
  nothing with bit 10; ERRATA 26 corrects the list of Dec 19); the low byte 0xD5 with
  the upper bytes; the same with 0x0E08 at its init value (it is, since the reload of
  Dec 20); whether the stick still transmits (a second receiver: BACKLOG 7); why three
  authentication attempts after the write-back went unanswered in two provoked cycles.
  What the bits of 0x0884 do is not known (unnamed in the kernel sources).
- **The wedge of Dec 18 (RF 0x18; one review):** the read was not traced (BACKLOG 2
  iii); why the AP drops the stick 16-40 s after the wrong write; the stick went on
  receiving after it (ERRATA 25 for the figures).
- **Three registers, one form of wrong word.** Every wedge with a captured read is a
  wrong read of word form (a) or (b) written back by the driver: RF 0x18 via 0x08B8
  (Dec 1, Dec 2, Dec 18), 0x0824 (Dec 2), 0x0884 (Dec 19). Nov 10 and Nov 25 are of the
  0x0824 kind by their dumps (hypothesis). The mechanism of the wrong read itself is
  unchanged (BACKLOG item 2: hypothesis, strongly supported; its last step is
  inferred).
- **0x0900 after a reload** reads 0 for at least the first 19 minutes (Dec 17 and Dec
  20) and 0x83040000 in the stock session's last night (3,341 reads): when and by what
  it changes is not looked into.
- **Not judged in a night's count** (review of Dec 20, Q2): transfers longer than 2 ms
  in the capture (1,407 in ten hours), RF readbacks that differ in the channel only,
  reads outside config().
- **Beacon-rate dips**: nine episodes by rule L in 12.31 days on channel 11 with the
  control build (E4); none in E5, E6, E7 (4.10 days). On channel 11 the single low
  samples are scan windows as before (BACKLOG 15); of five without a scan on Dec 19-20
  none lies within 30 s of a capture rotation or a three-hourly dump (n=5).
- **0x001D and 0x1E**: what they reflect is not known. 0x001D reads 0x21 or 0x31 and
  changed at (re)associations on Dec 19 (0x21 since 18:08:43 through the night; 0x31
  after the reload of Dec 20). With the stick associated to the AP itself: "0x21 with
  a repeater" of Dec 16 is not the explanation.
- **The first readback of RF 0x18 after a reload** gives 0x07401 against the 0x0F401
  written, with both builds (BACKLOG 6).
- **The Dec 4 differing read of 0x0820** is undecided.
- **The Nov 25 wedge and the read of 20:47:19**: hypothesis, cannot tell.
- **The wedged dumps**: with a control of the unassociated healthy stick (Dec 19: two
  dumps of the same session) the wrong word is the only difference that is not state or
  time; no byte is common to the 14 wedged dumps of six events and absent from the five
  controls. Byte 0x08F4 (unnamed) read 09 in both dumps of Dec 19 against 0E-1B in 155
  healthy dumps and 1A, 1B, 14, 1A in the four of the night of Dec 19-20: a candidate
  for nothing until seen again.
- Other sticks and hosts; whether the stick ever answers a register read wrongly
  itself.
- Why the capture's rotation times move from day to day: not looked into (the unit
  rotates only when the file is over 20M at its 15-minute check: the files of Dec 19-20
  were 74.8-75.1 min long at night and 45.1 min at 08:00-08:45).
