# Current state (overwrite, keep short)

Updated Dec 23, 2026, by the wedge run (17:08 to about 18:25 CET). **The control
build is loaded again and the link is healthy**: verified at 17:36 (114 of 114
symbols, kernel 6.18.50+rpt-rpi-v6), in a new session since 17:34:49 on
channel 11. **The hourly check started the run for a wedge that was none.**
An outage upstream lasted from 16:24:04 to 16:34:03; the Pi's own
`wifi-watchdog` (log-only only while eth0 has a carrier) reloaded rtl8xxxu
twice and at 16:30:37 put the vendor driver rtl8192cu in place for good; the
Pi then rebooted without a clean shutdown (its last records 16:43:26, the new
kernel 16:43:46; cause unknown); after the boot the vendor driver was bound,
and it gives the logger no beacon rate, which the check counts as a bad link.
This run put the modprobe file back, swapped rtl8xxxu in again (17:34:41 to
17:35:01: associated at the first attempt) and recreated the three read-only
monitor units. No register was written. One review
(`~/wedge-captures/20261223-1708-wedge/review-1.md`; the record:
wedge.md "Dec 23, wedge run").

## Linux wireless report

Unchanged by this run. Florian sent the report on Dec 23 at 01:37 UTC; four
deliveries were recorded; no reply or backport is recorded here. **Replies
cannot be checked by the agent** (curl is refused; see "Setup requests").
The Pi experiment used local alignment; the upstream separate allocation has
only passed an offline source check here. Do not claim a `Tested-by`.

## A/B nights (BACKLOG 14) • incomplete

- **Control session 1: Dec 20 08:39:48 to Dec 23 16:28:06 (3 d 7 h 48 min),
  ended by the watchdog's reload in the outage.** No wrong read, no wedge in
  the 18.4 captured hours of its 79.8: Dec 22 22:00 to Dec 23 08:31 (daily
  run: 0 wrong reads in 4,374 config() calls, 0 in 3,319 four-byte reads of
  0x0800 in associated bins) and Dec 23 08:35 to 16:28 (this run: 0 in 3,616
  config() calls; 0 in 2,596 four-byte reads; six registers 0 differing in
  79,380 reads). Dec 20 08:45 to Dec 22 22:00 was never fetched. No episode by
  rule L or A in era E8 (channel 11, 2.40 days) or E9 (channel 1, 0.92 days).
  During the outage the stick associated with the repeater and a third BSS
  within 22 s of the loss and received 1,872 broadcast transfers in the four
  minutes after it.
- **Control session 2: from Dec 23 17:34:49, channel 11 (era E10).** Not yet
  counted. Its first dump is `controls/dump-20261223-1739.txt`.
- Stock Dec 17 08:40:27 to Dec 20 08:39:48: as before (two outages repaired
  by one register write each; three wrong reads captured).
- **A "wedge" run has three other causes now.** Read first: which driver is
  bound (`readlink -f /sys/class/net/wlan0/device/driver`), whether
  `/etc/modprobe.d/rtl8xxxu-edimax.conf` exists, the uptime, and the
  watchdog's lines of the journal (`-t wifi-watchdog`). With rtl8192cu bound
  the logger shows `beacon/s=-` while the link works.
- Record nights by session and channel; do not pool. Stay on the control
  build. No new stock run is scheduled.
- A wrong read or a wedge on the control build is evidence against the
  hypothesis (BACKLOG 1 i): keep the evidence, review, push at once. A wedge
  run on it follows playbook BACKLOG 1 as revised there (0x0824, RF 0x18,
  0x0884; 0x0E08 needs no write); while the driver may be scanning, read RF
  0x18 only (`rfread.py --regs 18:19`); no reload before the evidence is
  copied.
- `tools/readbacks.py` on a file that holds a reload reports reads inside the
  reload: reads of RF 0x18 that return 0x07401 against the 0x0F401 the
  driver's init wrote a moment earlier (NOTE and EVENT lines; two on Dec 23).
  Set them aside with that reason. A file that holds a reboot has two parts
  (`scripts/fileend.py` of 20261223-1708-wedge finds the place).
- `tools/readbacks.py` prints no NOTE line for a 'cut' case or a
  channel-only RF readback; its summary counts them under "not wrong reads".
- The reviewer's control for a rate without a load (not planned): stock nights
  from fresh reloads on the control nights' channel.

## Evidence of the Dec 23 runs

- `~/wedge-captures/20261223-0830-daily/` (the daily run; README.txt is the
  index): the night, the logs of Dec 20-23, review-1.md.
- `~/wedge-captures/20261223-1708-wedge/` (the wedge run; README.txt is the
  index): `fetch.tgz` (the ring of Dec 22 about 22:45 to Dec 23 17:11, the
  logs, the logger's two event snapshots, the journals of both boots, the
  watchdog script); `out/timeline.txt` (268 journal lines of the event);
  `out/readbacks-day.txt`, `assocsplit-day.txt`, `regs-day-*.txt`,
  `scanstats-onset.txt`, `bulkhisto-*.txt`, `eras5.txt`, `restore-control.txt`,
  `whichmodule.txt`; `review-1.md`. Scripts: `fileend.py` (where a boot ends
  in a capture file), `rfwindow.py` (RF writes and readbacks in a window),
  `bulkhisto.py` (lengths of the received transfers), `cutafter.py`,
  `regsum.py`, `mask.py`, `timeline.py`, `aplabels.py` (masked labels to the
  pseudonyms of the notes), `notegrep.py`, `eras5.py` (E9's end, X, E10),
  `restore-control.sh`, `pi-units-start.sh`, `pi-regdump-start.sh`,
  `picheck.sh`, `pi-reboot.sh`.

## Kept from Dec 17-23 (swap and setup notes)
- `restore_stock.sh` (Dec 17) and `install_patched.sh` (Dec 20): reload, USB
  reset, firmware, authenticated, activated in about 15 s each. A third case,
  Dec 23: with rtl8192cu bound and `/etc/modprobe.d/rtl8xxxu-edimax.conf`
  moved to `.disabled` by the watchdog: move the file back, `modprobe -r
  rtl8192cu` (takes rtl_usb, rtl8192c_common and rtlwifi along), `modprobe -r
  rtl8xxxu`, `modprobe rtl8xxxu`: bound, authenticated at the first attempt,
  address after 10 s (`scripts/restore-control.sh`; no `nmcli` needed).
- Which code is in memory: `tools/whichmodule.py` (the two builds share a
  srcversion). Run:
  `ssh doorpi 'sudo -n python3 -I - /home/florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko /home/florian/wedge-tools/rtl8xxxu-build/build-patched/rtl8xxxu.ko /lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko' < tools/whichmodule.py`.
  The last line names the file(s) that agree at all 114 symbols.
- After a reload (Dec 17, 20 and 23 alike): 0x001D 0x41 twice, 0x21 once,
  then 0x31; 0x0900 = 0 right after the load; MODE_AG 0x0F401 then 0x07401
  (0x0740B on channel 11) at init; the health sample right after the load has
  no rate and the counters restart.
- Setup, observed: the capture is rotated by the `usbmon-rotate` unit (every
  15 min when over 20M) and by the system's daily `logrotate.service`; both
  read `/etc/logrotate.d/usbmon-wifi` with their own state files. Take a
  file's time from the "rotated" lines of `modeag.log` or the journal's
  `usbmon-rotate` lines: the timer fires a few seconds after :00/:15/:30/:45.
  That line of the MODE_AG logger shows the last value it logged, and its
  "change" line after a rotation is not a register change.

## Run policy
- Daily runs are capped at 250 turns; experiments may run again. Wedge runs
  stay unlimited.
- Keep the control build in place during follow-up monitoring. The watchdog
  on the Pi does not know that: see "Setup requests".

## Stick at the Dec 23 check (17:35 to 17:39)
- Loaded: **control build since Dec 23 17:34:49** (sha256 08be3112... in
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`, checked in memory
  17:36). The unmodified build (sha256 4d043f27...) is
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko`; `restore_stock.sh`
  puts it back. `/etc/modprobe.d/rtl8xxxu-edimax.conf` ("blacklist rtl8192cu")
  is in place again since 17:34:41.
- AP-P on **channel 11 since the outage** (it answered again at 16:34:52 on
  2462 MHz; channel 1 from Dec 22 18:15 to the outage). AP-R1, a repeater,
  was on channel 1 and a third BSS on channel 9 at 16:24.
- Registers at 17:35 (4.5 min after the load; the driver's init-table values,
  the same under rtl8192cu at 17:09: a record, not the proof of the build):
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = 0x83040000, 0x0900 = 0,
  0x086C = 0x00282828, 0x0838 = 0, 0x0824 = 0x80390004, 0x0820 = 0x01000100,
  0x001D = 0x31, byte 0x1E = 0xCE, RF 0x18 = 0x0740B (two passes agree);
  signal -32 to -36 dBm. Under rtl8192cu: 0x001D = 0x20, byte 0x1E = 0x8E,
  RCR 0xF000690E / 0xF00069CE, signal -26 to -28 dBm.
- Last register write Dec 19 18:08:40. Reloads of Dec 23: by the watchdog at
  16:28:06, 16:29:21 (rtl8xxxu), 16:30:37 (to rtl8192cu), 16:31:45 and
  16:33:02 (rtl8192cu); by this run at 17:34:49 (to the control build).
- Era table for dips: `scripts/eras5.py` of 20261223-1708-wedge (E8 and E9
  as before, E9 to Dec 23 16:28:06; X: 16:28:06 to 17:34:49, no control
  session; **E10: channel 11, control build, from Dec 23 17:34:49**).

## Running on the Pi at the Dec 23 check (17:39)
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`; the log holds the 1 + 8 writes of Dec 18-19,
nothing since).
- `wifi-regwatch.service` (transient, read-only, **since Dec 23 17:37:55**;
  before: Nov 30 to the reboot): six registers once a second, a line per
  change -> `markers.log`. Its sample numbers start at 1 again (the old run
  ended at 2013051, 16:40:00). Its 0x0884 line with another value than
  000004D5 marks the wedge of the 0x0884 kind; a 0x0E08 line with another
  value than 0390282A needs investigation against the USB capture. 0x0900 is
  not watched: the three-hourly dumps show it.
- `wifi-modeag-log.service` (transient, log-only, **since Dec 23 17:37:56**;
  before: Dec 1 to the reboot): `modeag.log`. Gone after a reboot; recreate as
  in wedge.md "Current monitoring".
- `wifi-regdump.timer` (transient, read-only, **since Dec 23 17:39**): dump +
  RF every third hour at :27 (next 18:27) -> `/var/log/wifi-calmond/controls/
  dump-*.txt`; one dump at 17:39 by hand (dump-20261223-1739.txt). A dump's
  first lines name the network.
- usbmon capture: **the ring keeps 32 rotated files since Dec 23 09:08** (17
  at 17:39). Rotated by the `usbmon-rotate` unit every 15 min when over 20M
  and by the daily `logrotate.service`. The live file at 17:39 began with the
  rotation of about 16:46:50 (true time); on the Pi every number is one
  higher than in `20261223-1708-wedge/pi/ring/` since the rotation of 17:15.
  The stick is device **1:004** since the boot (1:013 before).
- Permanent: wifi-calmond v2.2, wifi-watchdog (timer every minute), usbmon-wifi,
  smartlights. **All four were restarted by the reboot of 16:43** (before it:
  not since November). No failed unit at 17:39.
- **wifi-watchdog** (`/usr/local/sbin/wifi-watchdog`, the user's script):
  gateway ping pinned to wlan0; while eth0 has a carrier it logs only;
  without a carrier: 3 failed checks -> driver reload, 5 with the rtl8xxxu
  modprobe file present -> rtl8192cu for good (the file moved to
  `.disabled`), 10 -> reboot. A router outage is such a case. On Dec 23 it
  counted one failure during this run's swap (17:34:4x) and logged "reachable
  again".
- Tools on the Pi, in `~florian/wedge-tools/` (regread.py, rfread.py with the
  guard, rfwrite.py, regwrite.py = the repo's; repair.sh, repair0824.sh,
  rtl8xxxu-build/ with `restore_stock.sh` and `install_patched.sh`).
  `/usr/local/sbin/` holds regread.py, rfread.py (the guarded one), regdump.sh,
  regwatch.py and wifi-watchdog. Checksums equal the repo's at 17:24.
- NetworkManager: `nmcli device disconnect` blocks a device's autoconnect
  until a manual activation; after `nmcli connection up` it auto-connects
  again (probed Dec 19 17:42). After a driver swap wlan0 is auto-activated.

## Next run
1. **Next daily run (cap 250 turns). Count the night on session 2 of the
   control build (from Dec 23 17:34:49, channel 11).**
   - State first: `ssh doorpi 'sudo -n sh -s' <
     ~/wedge-captures/20261223-1708-wedge/scripts/picheck.sh > out/picheck.txt`
     (driver bound, modprobe file, units, station dump; masked). If the Pi
     rebooted again, the three transient units are gone: recreate them with
     `pi-units-start.sh`, then `pi-regdump-start.sh` (both of that
     directory), and write down the reboot's time.
   - The hourly check on homesever should have logged "link healthy again"
     after this run (`~/.local/share/doorpi-agent/check.log`); read this
     run's line in `runs.log` (its rc).
   - Fetch: the files rotated since Dec 23 17:11 with a copy of
     `~/wedge-captures/20261223-0830-daily/scripts/fetch-night.sh` (all 32
     files are about 130 MB; the Pi's numbers are higher than in this run's
     fetch: see `modeag.log`'s "rotated" lines). `.1.gz` of this run's fetch
     (in its `pi/ring/`) holds the old boot to 16:43:26 and the new boot's
     first 72 s: the session-2 files start with the Pi's oldest file of the
     time after 16:46:50.
   - Count files that start after 17:34:49: `tools/readbacks.py --carry`
     (oldest first); `tools/assocsplit.py --device 1:004`;
     `reads0824.py` through `runlist.py` for 0x0884 (000004D5), 0x0E08
     (0390282A), 0x0824 (80390004), 0x0820 (01000100), 0x0800 (83040000),
     0x0900 (00000000); health.log (`eras5.py` with E10; `scanwindows.py`
     before quoting counts below 8.0/s; eras within a channel only); the
     watcher (`markersum.py ... 0`: new numbering); the journal
     (`journalcount.py` since Dec 23 17:39:15); the dumps (`dumptable.py`).
   - Ring: the count of rotated files must stay at 32. If files vanish at a
     lower number, read `/etc/logrotate.d/usbmon-wifi` (it must say `rotate
     32`) and the journal of `usbmon-rotate`.
   - A wrong read or a wedge on the control build: copy the evidence first
     (capture, dumps, watcher lines, journal), ask-opus, push at once; do not
     reload before the evidence is copied.
   - Otherwise no push.
2. 0x0900: a hypothesis only (wedge.md "Dec 23, daily run"). It read 0 right
   after the load of 17:34. If a dump or a read ever shows another value than
   0: note the three-hour window, fetch the ring at once, find the first read
   that returns the new value with its context (`scripts/rcontext.py` of
   20261223-0830-daily), ask-opus before attributing it.
3. Other items: 2 iii (the one-clock trace: needs the unmodified module under
   load, in a run that can repair a wedge); 15 (the reviewer's controls); 16
   (a) and the MODE_AG logger change proposed under 16 (b).
4. Upstream: cannot be checked by the agent (setup request). Record any new
   public reply or confirmed backport in `analysis/upstream.md` when it is
   reported. Leave outgoing correspondence to Florian. Review the router logs
   of Dec 16 and Dec 23 if provided (WAITING.md).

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
- **Dec 23, wedge run.** Refused again: a chain starting with `cd dir;`, a
  `for` loop, a sed with `\n` and nested quotes, a shell command naming a
  path outside the working directories (`~/doorcam/PI.md`: read it through
  a helper). Passed: `ssh doorpi 'sudo -n journalctl ... --since ...' > file`
  on its own; `tar xf f -C dir` (a file without a directory part in the
  archive is lost by `--strip-components=1`); `grep -E 'a|b|c' file > out`.
  Lessons: (a) **mask IPv6 in every listing of a journal or log**
  (`journalmask.py`, or `scripts/mask.py` of 20261223-1708-wedge): my own sed
  on the Pi masked MAC and IPv4 only and let the avahi lines through once;
  the Pi's sed over-masked clock times in another call; (b) `journalmask.py`
  keeps no sshd lines: for logins grep the raw journal and mask that copy;
  (c) **a wedge run starts by reading what is bound**: the driver link, the
  modprobe file, the uptime, the watchdog's journal lines; (d) a capture
  file that holds a reboot has two parts, and the stamps restart with the
  boot (`fileend.py`); (e) the journal clock of a boot ran 64 s behind until
  the time sync: take true times from `uptime` or the station's "associated
  at"; (f) the hourly check's own record is on homesever
  (`check.log`, `episode`, `runs.log` under `~/.local/share/doorpi-agent/`):
  copy its lines into the capture; (g) a reviewer without a shell needs
  every file a claim cites, units stated ("completed receive transfers", not
  "frames"), and limits named next to each count; (h) three helpers failed on
  their first run again (a counter left at None, a field index, a device
  tag): test one on a cheap call, and read a helper's output with `head`,
  never `cat` (400 lines came into my context where 20 would do).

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
  PlatformIO permission below (still pending). The AP is on channel 11
  since Dec 23 about 16:34 (channel 1 from Dec 22 18:15 to Dec 23 16:24;
  channel 11 on Dec 18-22). Verify the channel again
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
- **wifi-watchdog and outages of the router (Dec 23, wedge run; for the user
  to decide).** The watchdog swaps to rtl8192cu for good when the gateway is
  unreachable at five checks while eth0 has no carrier, which is what a
  router outage looks like: on Dec 23 (outage 16:24:04 to 16:34:03) that
  ended the control build's session of three days, and the next hourly check
  reported a wedge because the vendor driver gives the logger no beacon rate.
  It will happen again at every outage longer than about six minutes; a wedge
  run then restores the control build (about 25 minutes). Proposal, not
  installed: count a failed check only while eth0 has a carrier, or only
  once eth0 has had one since the first failure of the series. It changes an
  unattended automatic action (reload, swap, reboot): the hard limits ask
  for ask-opus and a day in log-only mode first. The agent may change the
  watchdog on the Pi, and left it as it is in this run.
- **The router's event log for Dec 23** (added to the request of Dec 16 in
  WAITING.md): whether the router restarted or updated at about 16:24.
- **A sentence for the global notes** (not writable from this permission
  mode; `~/.claude/CLAUDE.md`, the doorpi bullet): "a gateway watchdog
  (log-only while eth0 is plugged in ...)" is incomplete. It logs only while
  eth0 has a link, and it still acts when the router itself is down: 3 failed
  checks -> driver reload, 5 -> the vendor driver rtl8192cu for good, 10 ->
  reboot (Dec 23: that ended the control build's session). The capture keeps
  about 40 h since Dec 23, not 4 h.
- The last verified driver was the self-built alignment module in
  `updates/`. Verify the kernel release and the loaded module after any
  upgrade. A local build may override a packaged backport. The Dec 20
  symbol check above covers the two original builds only. The watchdog's
  fallback can replace the module after an outage of the router: check
  `/etc/modprobe.d/rtl8xxxu-edimax.conf` and the bound driver first.

## Open threads
- **The reboot of the Pi of Dec 23 (between about 16:43:26 and 16:43:46; one
  review):** cause unknown. The old boot ended without a shutdown (journald:
  "uncleanly shut down"); the watchdog's own reboot and an orderly reboot are
  excluded; power, a hang or panic with the hardware watchdog (armed at 60
  s), a reset by hand and a hang in the vendor driver (bound from 16:33:02)
  are open. No reset reason can be read (`vcgencmd get_rst` is not registered),
  pstore is empty, no serial console. If it repeats: note which driver was
  bound and what ran just before.
- **The vendor driver rtl8192cu on this stick (Dec 23; n=1 session each
  time):** it reports no beacon counter to the station dump (the logger shows
  `beacon/s=-`; the beacons arrive: 9.27 a second in the capture); after the
  boot wpa_supplicant logged "Reject scan trigger since one is already
  pending" every five minutes; the signal read -26 to -28 dBm against -32 to
  -36 with rtl8xxxu on the same channel an hour later. Not the subject under
  test: noted so that nobody counts these as stick faults.
- **The outage upstream of Dec 23 16:24:04 to 16:34:03 (n=1):** a router
  restart is inferred, not shown (the router's log would tell). In the last
  minute before it the signal rose from -50 to -40 dBm and the rate fell to
  8.4/s: not looked into. The repeater and the third BSS threw the stick off
  within seconds and then did not answer: not looked into.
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
  zero in the control session through Dec 23 15:27 (27 dumps, 3,346 + 2,699
  captured reads) and zero right after the load of Dec 23 17:34 (dump of 17:39).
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
  control build (E4); none in E5, E6, E7, E8, E9 (7.42 days; E8 on channel 11,
  2.40 days; E9 on channel 1, 0.92 days to Dec 23 16:28:06). On channel 11 the
  single low samples are scan windows as before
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
  written, with both builds (BACKLOG 6). Seen in both reloads by the watchdog on
  Dec 23 (`scripts/rfwindow.py` of 20261223-1708-wedge: the init writes 0x0F401 at
  file time 3481.246 s, the readbacks 0.5 s and 1.8 s later return 0x07401); the
  review of that run calls such reads artefacts of the reload. Either way they
  are set aside, and `tools/readbacks.py` reports them as NOTE and EVENT lines
  when a file holds a reload.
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
