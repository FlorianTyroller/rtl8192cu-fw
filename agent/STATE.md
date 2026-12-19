# Current state (overwrite, keep short)

Updated: 2026-12-19, about 18:40 (wedge run of 17:07 to about 18:40; link checks 18:27:54 and 18:34)

## A/B nights (BACKLOG item 14): the schedule slipped - read this first
- **Two daily runs were missed** (Dec 18: queued behind the wedge run of that
  day; Dec 19: no hourly check was logged between 05:07 and 15:02). So the
  Pi is **still on the unmodified module**, in one driver session since
  Dec 17 08:40:17, with two wedges repaired by one register write each and
  no reload: Dec 18 07:34 (RF 0x18) and Dec 19 16:03 (0x0884).
- The stock window so far (Dec 17 08:40:27 to the second wedge): 55 h 23 min,
  five wrong reads known (three captured, two inferred from logs), two
  wedges. In the captured and counted hours: 3 wrong reads in 6,397 channel
  changes with the stick associated. The capture of Dec 18 08:45 to Dec 19
  06:00 was never fetched and is gone.
- **Schedule from here (decided in the run of Dec 19):**
  - the night Dec 19-20 is stock night 2, in the same session;
  - daily run of Dec 20: fetch and count that night, then
    `install_patched.sh` -> control build;
  - daily runs of Dec 21 and Dec 22: stay on the control build (nights
    Dec 20-21 and Dec 21-22); the run of Dec 22 counts both sides and ends
    the test with a review.
- A wedge run in a stock window: playbook BACKLOG 1 as revised there
  (0x0824, RF 0x18, **0x0884**; 0x0E08 needs no write). Do not load the
  control build in a wedge run. While the driver may be scanning, read
  RF 0x18 only (`rfread.py --regs 18:19`; the tool now refuses whole-range
  passes by itself when RCR lacks bits 6-7 in two readings a second apart).
- A wedge in a window of the control build would still be evidence against
  the hypothesis (BACKLOG 1 i).
- Count for the rate (review 1 of Dec 19, Q3): captured hours only, by
  reads of 0x0800 (`configcount.py` / `assocsplit.py`) on both sides; leave
  the inferred reads out.

## Latest: the wedge run of Dec 19 (17:07 to about 18:40)
- **The wedge (stock window; observed):** at 16:03:53.9 to 54.9 (*inferred
  from two brackets of the register watcher*) inside a five-minute scan the
  driver's read of 0x0884 (`REG_FPGA0_ANALOG2`) returned 0x83BF4000 (word
  form (b): mailbox byte, its checksum bytes, the old byte 3; bracketed by
  the mailbox code, 109 us and 572 us); it wrote 0x83BF4400 back. From that
  second the stick delivered no frame (56 in the two seconds before, 0 in
  the four after); beacon loss 16:04:00, disconnected 16:04:03; 48
  authentication attempts and 9 activations unanswered to 17:17:38; 9 frames
  delivered in 71 min.
- **Repair (playbook 1e, by hand):** `regwrite.py --write 0884:4=000004D5
  --expect 83BF4400` at 17:27:50; authenticated 17:27:53, activated 17:27:55.
  0x0E08 (0x00BF2800) and RF 0x18 (0x00401) were not written. No reload. The
  prediction was written into the script's header first.
- **Provocation on the healthy stick (review 1 asked for it; 18:03-18:09;
  n=1 per value, one session):** 0x83BF4400, 0x00BF4400 (byte 2 with
  0x4400) and 0x83004400 (byte 3 with 0x4400) written into 0x0884 stopped
  the reception each (0 to 5 frames from the stick in 33 s; beacon loss
  after 1 s, disconnected after 4 s); 0x00004400 did nothing in 30 s; the
  write-back (with `nmcli connection up`) brought the link back each time.
  Open: the single bits; the low byte 0xD5 with the upper bytes; the same
  with 0x0E08 at 0x0390282A; whether the stick still transmits.
- So 0x0884 is a third register whose wrong write-back by the driver ends
  the link (after RF 0x18 and 0x0824). The register watcher logs 0x0884 at
  every change: its line with another value marks this kind at once.
- **Two reviews** (review-1.md, review-2.md in the capture directory).
  Found by them: my frame counts came from `bulkcount.py`, which counts the
  Pi's USB Ethernet frames too (ERRATA 25; the Dec 18 figures corrected);
  a health sample of a reset station entry; two time bases mixed; "6 new
  tests" (5); the hourly check of 16:07 could not fire (20 bad samples).
- **Other things done in the run:** a control of the healthy stick
  deliberately unassociated for 75 s (two dumps; the wedged dumps differ
  from it in 56 bytes, the wrong word's four among them; no other marker:
  `REG_CAM_CMD` 0x0670 moves with the group key); the guard in
  `tools/rfread.py` (5 tests; both copies on the Pi synced, sha256
  147622a6...; the three-hourly dump of 18:27 ran with it: 64 RF rows);
  a probe that NetworkManager still auto-connects after the planned
  disconnect (yes).
- Evidence: `~/wedge-captures/20261219-1707-wedge/` (README.txt is the
  index). Helpers there in `scripts/`: `bulkcount2.py` (frames of the stick
  alone), `stickpersec.py`, `nmsummary.py`, `regvalue.py`, `regsets.py`,
  `provoke-0884.sh`, `control-unassociated.sh`.

## Kept from Dec 17-18 (swap and setup notes)
- `restore_stock.sh` (Dec 17): reload, USB reset, firmware, authenticated,
  activated in 15 s; the five services stayed up through it.
- Which code is in memory: `tools/whichmodule.py` (the two builds share a
  srcversion; the control build's code is 16 bytes longer). At 18:28 of
  Dec 19: the unmodified build in memory (`out/whichmodule-end.txt`). Run:
  `ssh doorpi 'sudo -n python3 -I - /home/florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko /home/florian/wedge-tools/rtl8xxxu-build/build-patched/rtl8xxxu.ko /lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko' < tools/whichmodule.py`.
  Expect the reverse picture with the control build.
- Setup, observed: the capture is rotated by the `usbmon-rotate` unit
  (every 15 min, size 20M) and by the system's daily `logrotate.service`:
  take a file's time from the "rotated" lines of `modeag.log` (the MODE_AG
  logger prints one after every rotation, and a "change" line at the next
  write: the lines about every 76 min are that, not register changes).

## Run policy
- Daily runs are capped at 250 turns; experiments may run again. Wedge runs
  stay unlimited.
- The module of the Pi follows the schedule above until the A/B test ends.

## Stick
- Loaded: **unmodified module** since Dec 17 08:40:17 (sha256 4d043f27... in
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`); in memory, checked
  18:28 of Dec 19. The control build (sha256 08be3112...) is
  `~florian/wedge-tools/rtl8xxxu-build/build-patched/rtl8xxxu.ko` (Dec 2
  17:14 to Dec 17 08:40: 0 wrong reads in 55,458 config() calls of fourteen
  captured nights).
- AP on channel 11 since Dec 18 22:50:36 (channel switch announcement, no
  disconnect). Registers of the session now: healthy 0x0884 = 0x000004D5
  (written back Dec 19 17:27:50 and after each provoked cycle, the last
  18:08:40); **0x0E08 = 0x00BF2800** (the driver's write after a wrong read
  of Dec 18 11:18:39, inferred: harmless, left as it is until the reload);
  RF 0x18 = 0x0040B (bits 12-19 at 0x00 since a wrong read of Dec 18
  11:28:51, inferred); 0x0824 = 0x80390004. Last register write Dec 19
  18:08:40. Last reload Dec 17 08:40:12.
- Last register write before this run: Dec 18 08:35:44 (RF 0x18).
- Era table for dips: `~/wedge-captures/20261219-1707-wedge/scripts/eras4.py`
  (E6: channel 1, unmodified, from Dec 17 08:40:27; E7: channel 11,
  unmodified, same session, from Dec 18 22:50:36; add E8: control build,
  from the reload of the daily run of Dec 20).
- Era E4 as it ended (channel 11, control build, Dec 3 20:23:18 to Dec 16
  03:45:43; 12.31 days): 9 episodes by rule L, 11 by rule A. E5 (channel 1,
  control build, 1.20 days) and E6 (channel 1, unmodified, 1.55 days) and E7
  (channel 11, unmodified, 0.72 days to the wedge): none.

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`; the log holds the 1 + 8 writes of Dec 18-19).
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30):
  `modeag.log`. Gone after a reboot; recreate as in wedge.md "Current
  monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16): six
  registers (0x0884, 0x0E08, 0x001D, 0x06B8, 0x0522, 0x0608) once a second,
  a line per change -> `markers.log`. The 0x0884 line is the marker of the
  third kind of wedge.
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27
  -> `/var/log/wifi-calmond/controls/dump-*.txt` (with the guarded
  `rfread.py`: no RF table if a scan is on at that moment).
- usbmon capture: the ring holds 10 h (eight files; rotated by the
  `usbmon-rotate` unit every 15 min when over 20M **and** by the daily
  `logrotate.service`). A rotated file ends when the rotation starts.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0 is
  in), usbmon-wifi, smartlights. None restarted since November.
- Tools on the Pi, in `~florian/wedge-tools/` (regread.py, rfread.py with
  the guard, rfwrite.py, regwrite.py = the repo's; repair.sh,
  repair0824.sh, rtl8xxxu-build/ with `restore_stock.sh` and
  `install_patched.sh`). `/usr/local/sbin/` holds regread.py, rfread.py
  (the guarded one) and regdump.sh.
- NetworkManager: `nmcli device disconnect` blocks a device's autoconnect
  until a manual activation; after `nmcli connection up` it auto-connects
  again (probed Dec 19 17:42).

## Next run
1. **Daily run of Dec 20 (cap 250 turns): stock night 2, then the control
   build.** Fetch first of all with a copy of
   `~/wedge-captures/20261219-1707-wedge/scripts/fetch-wedge.sh` (the whole
   ring and the logs; drop its `events/20261219-160418` line or name the
   night's own event directory: `ssh doorpi 'sudo -n sh -s' < script >
   <capture>/fetch.tgz`; tar warns about the live file, the archive is
   fine). Helpers: `~/wedge-captures/20261219-1707-wedge/scripts/` has
   the newest copies (healthrows.py, healthsum.py, ratewindows2.py,
   eras4.py, scanwindows.py, lowruns.py, configcount.py, assocsplit.py,
   filetime.py, nmsummary.py, bulkcount2.py, postswap.sh, fetch-controls.sh,
   pihealth.sh); `~/wedge-captures/20261217-0830-daily/scripts/` the rest
   as of Dec 16-17 (`healthperiods2.py`, `check3.py`, `rows.py` of Dec 10).
   Last markers sample 1,673,803; last modeag line 2026-12-19T18:19:15.
   - The night Dec 19 22:00 to Dec 20 08:00: `tools/readbacks.py --carry`
     over the ring; channel changes by association state; health.log
     (eras4.py: E7 goes on; dips by rule L; `scanwindows.py` before quoting
     counts below 8.0/s: on channel 11 the median is 8.9 and a scan window
     reads lower).
   - Known about that session, so that nothing is counted twice: the two
     wrong reads of Dec 18 (inferred), the harmless one of Dec 19 15:28, the
     two wedges; 0x0E08 = 0x00BF2800 and RF 0x18 = 0x0040B are the
     session's values, not wrong reads of that night.
   - If the stick wedged again in the night, the wedge run before it has
     the evidence: read its journal entry and STATE first.
   - Then **to the control build:**
     `ssh doorpi 'sudo -n sh /home/florian/wedge-tools/rtl8xxxu-build/install_patched.sh' > <capture>/out/swap-patched.txt`
     (it installs only if the installed file is the stock build), then
     `postswap.sh`, `tools/whichmodule.py` (expect 114 of 114 for the
     control build), the end-of-run check. Era E8 in `eras4.py`; STATE
     "Stick": which module, since when. After the reload 0x0E08 reads
     0x0390282A again and RF 0x18 0x0740B (bits 12-19 = 0x07 after a
     reload: BACKLOG 6).
   - Push: a wedge on the stock night is pushed by its wedge run. Otherwise
     no push until the test ends, or at once if the control build gives a
     wrong read or a wedge.
2. Daily runs of Dec 21 and Dec 22: stay on the control build. Dec 22:
   count both sides (captured hours, reads of 0x0800) and end the test
   with a review before publishing; the Pi stays on the control build.
3. BACKLOG item 3 (the bits of 0x0884: single bits, the low byte with the
   upper bytes, 0x0E08 at its init value; about one minute of link down
   per cycle; `scripts/provoke-0884.sh`); item 2 iii (the one-clock trace,
   which needs the unmodified module: the stock window ended, so it would
   need `restore_stock.sh` in a run that can repair a wedge); item 15 (the
   reviewer's controls); items 16 and 17.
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
  `X=...;` anywhere in a command, `sh -n script`. The system awk is mawk
  (no `mktime`: time windows go through a Python helper).
- Works: absolute paths only (a lone `cd` persists: go back to the repo
  before git); `cmd > file`; `python3 -I script.py`; `;` chains;
  `ssh doorpi 'sudo -n ...'` on its own in a redirected command;
  `ssh doorpi 'sudo -n sh -s [ARG...]' < script` (arguments reach the
  script); `ssh doorpi 'sudo -n python3 -I - ARGS' < script`;
  `ssh doorpi 'cat > path' < repo/tool` (**always with the `<`: a forgotten
  one truncated `/usr/local/sbin/rfread.py` on Dec 19, rewritten within a
  minute: compare sha256 on both sides after every copy**); `ask-opus
  <<'EOF'` on its own, also with `run_in_background: true`.
- **Never print raw health.log or journal lines unfiltered**: they hold the
  stick's and the AP's addresses. Use `healthrows.py`, `journalmask.py`
  (it takes JOURNAL START END: without them it fails), `nmsummary.py`. On
  Dec 19 the avahi lines of a masked journal window carried the Pi's IPv6
  addresses into my context (mask them too: they are in no file of the
  repo).
- A command in a chain that reads a root-only file without sudo prints
  nothing and can pass for "no such entry": check the exit code.
- Long lists of paths go into a file under the capture directory and
  `scripts/runlist.py`.
- Write a helper once, carefully: three helpers of Dec 19 failed on their
  first runs over variable mix-ups (a bucket key that overwrote the window
  end; a three-level dict written as two); test it on a cheap call.
- The journals hold identifiers: nothing of them goes into the repo.
- usbmon's stamp wraps every 4096 s (`WRAP_US` in `tools/readbacks.py`).
  Two tools count a file's time from two origins (first control transfer
  against first line: 26 to 39 ms): never mix their times in one bracket.
- **Count frames of the stick with a tool that filters the device**
  (`scripts/bulkcount2.py`, `tools/scanstats.py`): the Pi's USB Ethernet
  adapter is on the same bus (`bulkcount.py` of Dec 18 did not: ERRATA 25).
- On this kernel: kprobes on the rtl8xxxu module arm but never fire;
  kprobes on kernel functions and the ftrace function tracer work.
  `/proc/kcore` is not compiled in.
- ask-opus saves its answer under `~/.local/share/doorpi-agent/reviews/`;
  `cp` it into the capture directory. The sign-in it uses ends between
  Dec 16 and Dec 19 (audit of Dec 13): it worked on Dec 19 at 17:54 and
  18:12; the weekly audit will fail once it has expired unless `claude auth
  login` or `claude setup-token` is run.

## Setup requests
- *(Applied 2026-12-11: the two unit name classes `wifi-*` / `wedge-*`; the
  inbox trigger of `doorpi-check`.)*
- **ESP32 sniffer: built and flashed 2026-12-11 by the user's Claude
  session** (board "S1"; `tools/esp32-sniffer/README.md`). Configured
  with the stick's and the AP's addresses of that day. Open: how it logs
  at the Pi (UDP over WiFi with credentials and its own charger was
  recommended, to keep the Pi's USB bus unchanged; not decided), and the
  PlatformIO permission below (still not granted). The AP is on channel 11
  again since Dec 18 22:50:36: the sniffer's fixed channel (11) fits again.
- **Build and flash the ESP32 sniffer**: allow the agent to run PlatformIO
  (`"Bash(/home/florian/.venvs/pio/bin/pio:*)"` in
  `agent/bin/glm-settings.json`). Why it matters now more than before: in
  the wedge of Dec 19 (wrong 0x0884) the stick received nothing while the
  host kept handing it frames; whether those frames reach the air can only
  be told by a second receiver (BACKLOG items 7 and 13).
- **The hourly check's rule delays wedge runs by 10 to 70 minutes** (it
  needs 20 bad samples = 10 min, then the next full hour: the onset of
  Dec 19 at 16:04 was found at 17:07; Dec 18 at 07:34 was found at 08:08).
  If that is to change, a second look inside the hour (at :37) would halve
  the mean delay; the reviewer of any such change comes first (it is a
  change of `agent/bin/`, which the agent must not make).
- For the user to know: the Pi runs a self-built rtl8xxxu that is not from
  the Raspberry Pi kernel package (the control build, when it is loaded).
  If the kernel is upgraded, the `updates/` module stays and is used with
  the new kernel only if it rebuilds against it; check after any kernel
  update, or run `restore_stock.sh` first. The long test of Dec 16 is the
  reason to keep it.

## Open threads
- **The wedge of Dec 19 (0x0884; two reviews):** which single bits of bytes
  2 and 3 stop the reception (candidates 8, 9, 11, 12, 13, 15, 24, 25, 31;
  14 is not); the low byte 0xD5 with the upper bytes; the same with 0x0E08
  at its init value; whether the stick still transmits (a second receiver:
  BACKLOG 7); why three authentication attempts after the write-back went
  unanswered in two provoked cycles while the stick received again (the AP
  after repeated failed attempts is one candidate). What the bits of
  0x0884 do is not known (unnamed in the kernel sources).
- **The wedge of Dec 18 (RF 0x18; one review):** the read was not traced
  (BACKLOG 2 iii); why the AP drops the stick 16-40 s after the wrong
  write; the stick went on receiving after it (ERRATA 25 for the figures).
- **Three registers, one form of wrong word.** Every wedge with a captured
  read is a wrong read of word form (a) or (b) written back by the driver:
  RF 0x18 via 0x08B8 (Dec 1, Dec 2, Dec 18), 0x0824 (Dec 2), 0x0884
  (Dec 19). Nov 10 and Nov 25 are of the 0x0824 kind by their dumps
  (hypothesis). The mechanism of the wrong read itself is unchanged
  (BACKLOG item 2: hypothesis, strongly supported; its last step is
  inferred).
- **Beacon-rate dips**: nine episodes by rule L in 12.31 days on channel 11
  with the control build; none since (E5, E6, E7: 3.47 days). On channel 11
  again since Dec 18 22:50:36: the single low samples are scan windows as
  before (BACKLOG 15).
- **Single low samples** (Dec 17, one review): the logger's windows that
  hold one of the five-minute scans; BACKLOG 15 for the controls.
- **0x001D and 0x1E**: what they reflect is not known. 0x001D reads 0x21
  or 0x31 and changed at (re)associations on Dec 19: 0x31 -> 0x21 at
  17:42:57, 0x21 -> 0x31 at 18:04:15, -> 0x21 at 18:05:46, -> 0x31 at
  18:08:41, -> 0x21 at 18:08:43 (two associations two seconds apart gave
  different values); 0x21 since, with the stick associated to the AP
  itself (observed, n=1 day: so "0x21 with a repeater" of Dec 16 is not
  the explanation).
- **The first readback of RF 0x18 after a reload** gives 0x07401 against
  the 0x0F401 written, with both builds (BACKLOG 6).
- **The Dec 4 differing read of 0x0820** is undecided.
- **The Nov 25 wedge and the read of 20:47:19**: hypothesis, cannot tell.
- **The wedged dumps**: with a control of the unassociated healthy stick
  (Dec 19: two dumps of the same session) the wrong word is the only
  difference that is not state or time; no byte is common to the 14 wedged
  dumps of six events and absent from the five controls. Byte 0x08F4
  (unnamed) read 09 in both dumps of Dec 19 against 0E to 1B in 155
  healthy dumps: a candidate for nothing until seen again.
- Other sticks and hosts; whether the stick ever answers a register read
  wrongly itself.
- Why the capture's rotation times move from day to day: not looked into.
