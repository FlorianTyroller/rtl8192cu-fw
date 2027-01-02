# Agent journal (append-only, newest last)

## 2026-11-29 — handover from the supervised sessions (Claude Opus)
- Third live wedge (Nov 28 00:51) interrogated after 62 h; down/up did not
  recover it, driver reload did. See `analysis/wedge.md`, Nov 28 section.
- wifi-calmond v2.2 deployed (onset snapshots in /var/log/wifi-calmond/events/).
- Healthy controls running on the Pi until Nov 30 16:00 (see STATE.md).
- Autonomous agent setup installed (agent/README.md).


## 2026-11-29 21:37–22:55 — first agent run (manual, GLM 5.4)
- Pi untouched (no sudo yet: `sudo -n` fails), stick healthy since 15:24.
- Reviewed (3 × ask-opus; answers saved in `~/wedge-captures/20261129-agent-run/`
  and `~/wedge-captures/20261129-controls/`):
  - RF 0x07/0x0A/0x0B dropped as candidates: the healthy stick read the
    wedged triple (4A400, 1ADB1, 54667) at 21:17 and two other triples at
    15:28 and 18:17, without a reload.
  - USB captures of Nov 29: while wedged (14:00–15:24) 3,336 probe
    requests sent and 42,270 frames received, 0 unicast; right after the
    reload unicast answers follow the answered probe requests (n=1).
  - Journals Nov 12–26: 6 beacon-loss disconnects; 5 with 8–12 unanswered
    auth tries until the watchdog reloaded (176–209 s), 1 reloaded at once.
  - The beacon-rate fall before Nov 25 is not a precursor (7 of 8 known
    onsets had none).
- The reviewer overturned my first wording of four claims (a selection by
  reason code, "each probe request", a p1–p99 range given as the range,
  and my prediction that the 04:00 control's reconnect will fail — that
  is untested) and found a bug in my tools: usbmon text stamps wrap at
  4096 s, not 2^32 µs; my unwrapping invented 199-s "capture gaps".
  Tools rewritten, counts unchanged.
- Built, never yet used on hardware: `tools/regwrite.py` (write path,
  refuses the eFuse/EEPROM registers in code, logs every write, 26
  offline tests), `tools/rcrwatch.py` (keeps RCR bit 0 set, 4 tests),
  eFuse refusal added to `tools/rfread.py` (4 tests). Analysis tools:
  `scanstats.py`, `usbstats.py`, `episodes.py`, `healthstats.py`.
- Docs: wedge.md (status, Nov 28 corrections, new section "Nov 29",
  monitoring, verdict, open items), README bullet, BACKLOG (playbook for
  the wedge run), STATE.
- One push at 22:00 (sudo request + "RF 0x07/0x0A/0x0B ruled out").
- My mistakes this run, for the record: a health-log excerpt was
  mislabelled (caught by the reviewer); several test expectations were
  wrong before the tools were; I read `assoc=` in the health log as an
  association (it is an attempt in progress).
- Evidence: `~/wedge-captures/20261129-agent-run/` (health logs,
  statistics, three reviews), `~/wedge-captures/20261129-controls/`
  (healthy RF reads, their review, usbmon copies 15:00–22:00), the
  v2.2 snapshot copied to
  `~/wedge-captures/20261128-0051-wedge/events-20261129-150957/`.
- End-of-run check 22:51 (from the Pi): wlan0 associated to AP-P,
  8.5–9.3 beacons/s over the last 20 logger samples, beacon loss 0;
  wifi-calmond, usbmon-wifi and smartlights active; ping through wlan0
  3/3; both control timers present; sudo still not applied.
- No second push (one per run). The old memory note of this project is
  stale (it predates the agent and the log-only watchdog); refresh it
  in a run whose Write tool works.
- Next: the hourly check; the Nov 30 04:00 control (open outcome, see
  STATE); a wedge run per BACKLOG 1 if the reconnect fails; evaluate
  the controls after 16:00.

## 2026-11-29 23:57 — passwordless sudo applied (supervising Claude session)
- At the user's request: `/etc/sudoers.d/90-florian-agents` on the Pi,
  checked with `visudo -c` and `ssh doorpi sudo -n true`. WAITING.md cleared.

## 2026-11-30 08:30–10:15 — daily run (GLM 5.4), part 1
The run continues after this entry (experiments after 16:00, see part 2).
- Pi healthy and untouched by writes until 10:15; driver loaded since
  2026-11-29 15:24:33.
- The 04:00 control worked: disconnected 04:00:07, reconnect command
  05:08:58, authentication answered 05:08:59 (no retransmission), 13 h 44
  min after the driver load (n=1). In its capture the healthy stick,
  unassociated and scanning, received a unicast answer to nearly every
  channel-11 probe request (437–438 per 15 min after 225–226 probes);
  the wedged capture of Nov 29 had none. Evidence:
  `~/wedge-captures/20261130-agent-run/` (README.txt lists everything).
- 0x001D is not a marker: the control read 31 up to 05:07 and 21 at 06:17
  on the healthy stick; 21 also at 09:01 (dump) and 09:14–09:15.
- Redid the dump comparison (7 wedged, 13 healthy; `tools/regcmp.py`).
  0x0884 low byte (00 vs D5) and 0x0E08 bytes 0, 2, 3 (09/0B/80/01 vs
  2A/90/03) read other values in every wedged dump. They had been
  excluded on Nov 26 as "driver writes them": the driver writes them once
  at load and otherwise mirrors them (rtl8xxxu_core.c; on the wire, all
  6,886 writes to 0x0884 carried 0x0400 while wedged on Nov 29). The Nov 6
  capture shows a third pair of values (0x00BF4400 / 0xB0BF2800) in a
  recovery that worked. Changer, timing, relevance: unknown. ERRATA #12.
- Driver source: `rtl8xxxu_tx_complete` reports every completed transfer
  as acknowledged; no TX report on this chip.
- After 206 reloads in the archived journals: no retransmission in 9 (the
  six beacon-loss reloads among them); in 197 the first frame was not
  answered and the answer came 2–5 s later. ERRATA #13.
- Watchdog: 1,246 failed runs in 662 episodes in the reload-era journals;
  none in about 20 h of settled link since it went log-only.
- ask-opus (09:55; saved in the capture dir and in
  `~/.local/share/doorpi-agent/reviews/`): C1, C5, C6, C8, C9 hold; C2,
  C4, C11 hold with corrected numbers; C3 and C10 did not hold as worded
  (0x001D "is state" -> "not specific to the wedge"; my split of the 197
  reloads reflected wpa_supplicant's request timing -> now stated as
  "retransmission logged or not"); C7 weak: the firmware does pass
  baseband register addresses (0x0878, 0x0C04, 0x0800, 0x0E70) to ROM
  routines in R6/R7 — just not those two. All worked into wedge.md.
- Deployed: `wifi-regwatch.service` on the Pi (read-only, 1 Hz, logs
  changes of 0x0884, 0x0E08, 0x001D, 0x06B8, TXPAUSE, RCR to
  `/var/log/wifi-calmond/markers.log`; 0.5 % CPU; only RCR moves so far, at
  each 5-minute background scan). Tools copied to `~florian/wedge-tools/`.
- New tools: `regcmp.py`, `cwtally.py`, `markertimeline.py`, `exchange.py`,
  `watchdogstats.py`, `regwatch.py` (+6 offline tests). `scanstats.py` and
  its dependants now find the stick by protocol, not by USB address, so
  the Nov 6–10 captures (address 004) are readable; numbers for Nov 29–30
  unchanged (checked).
- My mistakes this run, for the record: a copy command with a stray first
  invocation naming invented paths (it read nothing); I counted systemd's
  unit description as watchdog failures (96 per hour; the true count since
  the reload is 51); my after-reload analysis was wrong three times before
  the reviewer's reading (the kernel logs the first `send auth` twice); I
  took firmware byte pairs for delays where they are register addresses; I
  described the Nov 6 transition from the middle of a listing (the TX
  register had been different since the file's first write); wrong numbers
  caught by the reviewer: 2,089–2,128 (is –2,162), 13 ms (18), Nov 26 ×8 /
  Nov 30 ×3 (×9 / ×2), 50 failed runs (51); a wrong hour in three files
  (10:13 written as 11:30), corrected before the commit.
- Next: after 16:00 — write the wedged values into the healthy stick and
  back, provoke a beacon loss and an AP deauth, start healthy dumps every
  3 h; then part 2 of this entry.

## 2026-11-30 10:15–11:05 — daily run (GLM 5.4), part 2
- **No register was written in this run, and nothing was provoked.** The
  plan of part 1 (writes and provoked link events after 16:00) was dropped:
  - The Nov 10 capture `20261110-recovery-blips.gz` (saved 00:12:54) is a
    working link — data both ways — with 0x00000400 / 0x01802809 at its only
    writes to 0x0884 / 0x0E08.
  - The six Nov 25 capture files chain into one capture of 26,206 s
    (anchored by the deauth frame at +3758.7 s of the third file ↔ journal
    20:47:47). From about 16:48 until the onset — 3 h 59 min — the driver
    read back 0x00000400 and 0x0180280B at all 1,376 / 1,377 writes, while
    the stick was associated, lightly loaded, with working pings.
  So the "wedged values" are not specific to the wedge. What the archives
  cannot show is *when* they change in a healthy session and what the link
  does from then on; the watcher can, if the stick is left alone. BACKLOG 2.
- Reviews 2 and 3 (10:41 and 10:49; saved in the capture dir):
  - C12 partly holds: my traffic ranges included the scan bin, and
    "0x01802809 is the value of every wedged dump" is wrong (Nov 10 only).
  - C13 cannot tell: the load time of that Nov 6–10 session has no
    surviving log.
  - C14 does not hold as worded: "the values follow the age of the session"
    is confounded — every old session had also had a fault.
  - C15 holds (one continuous capture, start about 16:45).
  - C16 partly holds: a write count that ran past the onset, two ranges,
    and a wrong reload time (I took 01:16:54; the journal shows another
    reload with firmware at 02:38:25, so the session was at most 14.2 h old).
  - C17: "present 3 h 59 min before the onset with the link working" holds
    (n=1); "15.5 h old" does not hold; "not specific to the wedge" cannot
    tell — the data also fit an early stage of the fault. Published in the
    reviewer's wording.
- Also corrected from review 1's pointer: the dump of 09:01 is 17.6 h after
  the load (I had 16.6 h).
- Firmware reading (not published, BACKLOG 9): routines at 0x7C4A/0x7C50
  and 0x7D42 pause TX, save and rewrite four TX/RX path registers and set
  bits in REG_SPS0_CTRL; the firmware switches the RF front end itself.
- Deployed: `wifi-regdump.timer` (healthy snapshot every 3 h from 12:27);
  `exp-rxblind.sh`, `exp-txstarve.sh`, `exp-regval.sh`, `linkmon.sh`
  installed on the Pi, never run; ESP32 sniffer firmware and collector
  written, unbuilt (setup request in STATE.md); memory notes refreshed.
- My mistakes in part 2, for the record: the wrong reload time above; a
  wrong age (16.6 h); "the values of every wedged dump" for a Nov 10
  value; I had all but decided the registers mark session age before the
  reviewer showed the confound; and the evening's write experiments were
  planned and half prepared before the Nov 10 capture showed they would
  have spoiled the better observation.
- End-of-run check 10:56 (from the Pi): wlan0 associated on channel 11 at
  -44 dBm, 7.6–10.2 beacons/s over the last six samples, beacon loss 0;
  wifi-calmond, usbmon-wifi, smartlights and wifi-regwatch active; ping
  through wlan0 3/3; no wedge-* unit active; no register write ever made
  (`/var/log/wifi-regwrite.log` does not exist). Watcher log 09:16–10:56
  (42 lines): only RCR moved.
- One push at about 11:10 (reconnect result; registers read four hours
  before a wedge; stick stays untouched until the next wedge or Dec 1
  16:00).
- Next: BACKLOG 2 — read markers.log, the snapshots and the journal of the
  healthy session; then a wedge run if one happened, else items 3 and 4
  from 2026-12-01 16:00.

## 2026-12-01 01:07–03:30 — wedge run (GLM 5.4)
- **The wedge was undone without a driver reload, by writing one RF
  register.** RF 0x18 (`RF6052_REG_MODE_AG`) was written back with bits
  12-19 cleared at 02:03:23; probe responses arrived at 02:03:26.9 and
  the stick authenticated and associated at 02:03:27. The driver is
  still the one loaded 2026-11-29 15:24:33.
- **How the wedge started (observed, from the USB capture):** at
  00:13:42.095, during the five-minute scan, the driver's read of the
  HSPI readback register 0x08B8 returned 0x01BF4000 (earlier readbacks
  look like 0x0010040B); the driver's read-modify-write wrote RF 0x18 =
  0xF400B, then 0xF440B, and kept bits 16-19 = 0xF and bit 14 = 1 until
  the repair. 16 s later the AP deauthenticated the stick (reason 4);
  seven unicast 42-byte frames were the last unicast received until
  02:03:26.9; broadcast and multicast reception continued.
- **Experiments on the healthy stick** (pings through wlan0): 0xF440B ->
  11 of 11 fail, AP deauth after 20 s, restore -> authenticated 02:10:42,
  52 of 52 answered. Bits 18-19 only (0xC040B): 16 of 16 answered. Bits
  14,16,17 only (0x3440B): 8 of 8 fail, restored at once. Round D
  (reviewer's control): 0x0884 = 0x400 and RF 0x18 = 0xF440B -> 13 of
  13 fail including 5 after a sham write; deauth at 02:48:37.63; RF-only
  restore 130 ms later, authentication request 142 ms after that,
  authenticated within a millisecond; 59 of 59 answered.
- 0x0884: the watcher saw it change at 23:53:21 - one read returned
  0x00000000 and the driver wrote 0x00000400 back (rtl8xxxu_core.c:
  1237-1239). The link worked for 20 min 37 s after it, and 0x00000400
  on the healthy stick changed nothing. Not a marker. 0x0E08 read the
  driver's value all through the wedge. ERRATA #14, #15.
- Earlier events: the Nov 28 wedge carried the same value (945 driver
  writes 0x018F4401 in the Nov 29 capture; 0x0840 = 0x018F4401 in its
  dump). Nov 10 and Nov 25 did not (0x01800401, 0x01807401): this does
  not cover them.
- Two ask-opus reviews (02:36 and 02:53; saved in the capture dir and in
  `~/.local/share/doorpi-agent/reviews/`). Review 1: C9, C10, C11 did
  not hold as worded (the driver's init table writes 0xF401 into RF 0x18;
  "capacitor field" is not named for this chip; Nov 28 and the Nov 29
  read are one event); C5, C7 had wrong counts; it asked for round D and
  for the raw readback line. Review 2: R8 did not hold as written (59
  pings, not 62; order of write and authentication unresolved to the
  second - settled afterwards from the capture: 130 ms and 142 ms);
  "healthy reads carry bits 12-14 = 7" was false for that evening;
  R11 published only with its edits. All worked into wedge.md, README
  and ERRATA.
- Deployed: `wifi-modeag-log` (transient, log-only, since 02:30; first
  change it logged was my own provoked one at 02:47:50). Tools: new
  `rfwrite.py` (RF write as the driver does it, 14 tests),
  `modeaglog.py` (6 tests); `regwrite.py` fixed (its first write on
  hardware failed with EFAULT: old buffer, new request number; 30 tests).
  `cwtally.py` docstring corrected. Analysis scripts stay in the capture
  directory (README.txt there is the index, with the clock rule).
- My mistakes this run, for the record: cwtally's time base (placed the
  RF change at 00:10 instead of 00:13:42); usbmon byte order read
  backwards once; two wrong clock anchors; took the driver's H2C mailbox
  read of 0x01CC for the passive logger's read; counted from memory
  (two rounds instead of nine, 10 and 46 instead of 11 and 52, 62
  instead of 59); called unnamed bits "the capacitor field"; counted
  one wedge as two; a netdev-statistics brace expansion that dash does
  not expand (05-netdev-stats.txt is empty).
- Not done: the router log for this onset was not asked for; the
  frequency-offset measurement failed (no OFDM frame of another station
  on the channel).
- Evidence: `~/wedge-captures/20261201-0107-wedge/` (README.txt).
- End-of-run check 03:03 (from the Pi): wlan0 associated, 8.7-9.0
  beacons/s over the last four logger samples, beacon loss 0, pings
  through wlan0 3/3, 0x0884 = D5, RF 0x18 = 0x0040B; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch, wifi-regdump and
  wifi-modeag-log active; no wedge-* unit; the 16 tools in
  `~florian/wedge-tools/` have the repo's checksums.
- One push (recovery without reload; the RF register; Nov 10/25 not
  covered).
- Next: BACKLOG 1 (playbook with the RF write), 2 (what makes the
  readback wrong), 3 (single bits, 10 min, repeated), 5 (Nov 10/25).

## 2026-12-01 08:30-13:35 — daily run (GLM 5.4)
- **The driver reads registers wrong during scans; the Dec 1 wedge was
  one such read.** Six are known (one occurrence each; five in the driver
  session loaded Nov 29 15:24:33), all inside a channel change of a scan
  (`rtl8xxxu_config()`): four with the link going on working afterwards,
  one (Dec 1 00:13:42) at the start of the wedge, one (Nov 6) 0.35-0.37 s
  after the AP's frames stopped, at the start of that outage. Register /
  returned /
  held / the work item's 1-byte mailbox read (0x01CC, another thread):
  Nov 6 0x0884 / 0x00BF4000 / 0x4D5 / ended 90 µs before; Nov 29 21:15:48
  0x0820 / 0x80390004 / 0x01000100 / next one 4.20 ms after; Nov 30 23:12
  0x0820 / 0x80390004 / 0x01000100 / 140 µs before; Nov 30 23:53 0x0884 /
  0 / 0x4D5 / 342 µs before; Dec 1 00:13:42 0x08B8 / 0x01BF4000 /
  0x0010040B / 88 µs before (the wedge); Dec 1 08:35 0x0820 / 0x80390004 /
  0x01000100 / next one 428 µs after. In each, something delayed the
  driver's sequence right before the wrong read (review 2).
- A seventh case, Dec 1 07:13 (in the change that sets channel 1 at the
  start of a scan the readback of RF 0x18 appeared to show channel 1
  before the driver wrote it), is NOT counted: review 3 found that
  change's capture lines incomplete (one write to 0x0840 instead of two,
  the second read-modify-write missing) and cannot tell it from lost
  lines. Until 13:10 it stood here and in wedge.md as "harmless"
  (ERRATA #17).
- Nov 29's 0x0740B -> 0x0040B is event 2 (n=1, review holds): a wrong read
  of 0x0820 made the driver read 0x08A0 (0x00100000) and write RF 0x18
  with bits 12-14 clear, bandwidth restored 4 ms later. BACKLOG 6 is half
  answered.
- Tally (corrected, review 2): night of Nov 30 21:30 - Dec 1 08:48, ten
  files: 16,388 mailbox reads; 24 within 2 ms after a transfer of a
  channel change (21 inside the call, 3 at its end); 3 of the 21 inside
  followed by a wrong read; the night's other 11,217 channel changes hold
  1. Nov 6: 771 reads, 3 adjacent, 1 wrong.
- User-space repetition of the bus pattern (`tools/readprobe.c`, a C
  helper for microsecond timing, supervised by `tools/readprobe.py` which
  runs it only in the quiet stretch after a scan and the helper stops at
  the first config() write it sees in the capture): 1 byte of 0x01CC,
  then 4 bytes of 0x0884 / 0x0820 / 0x0824, queued or 0-500 µs after;
  1 byte of 0x0522 and nothing as controls: 54 variants, 54,000 pairs,
  0 wrong. In the capture 6,815 of 7,786 visible pairs have the second
  read submitted under 400 µs after the first one's completion. A null
  result: it rules out the requests on the bus as the sole cause; it does
  not test the driver's register buffer (usbfs has its own).
- Hypotheses (not shown, "cannot tell" in both reviews): (a) the stick
  answers with stale data of its register bus; (b) the host returns the
  content of the driver's register buffer from before the read (one
  4-byte union `usb_buf` behind `usb_buf_mutex`, rtl8xxxu.h:1889-1894;
  offsets 424 and 436 in the kernel's build; `read32` ignores the
  transfer's result). (b) fits four events fully, two partly, the seventh
  not. "40 BF" has no source in either. Deciding controls in wedge.md.
- Capture losses: usbmon's counter 1,338,398 of 368.6 M text events lost
  (0.36 %; 1,342,600 of 369.8 M at the end). Consequences found: (i) a
  lost callback line pairs a read with a later callback of the same URB
  address - a "5-20 ms read returning another register's value" (three
  such cases were my own artefact, D3 in review 2); (ii) lost write lines
  of a dwell make the readback show that dwell's channel (two of three
  morning cases; the third is the seventh event).
- Tools: `tools/readbacks.py` (38 tests; compares every driver read of
  the registers it rewrites with what was last written, refuses transfers
  > 2 ms, separates channel-only and cut-sequence cases), `tools/readprobe.py`
  (17 tests) + `tools/readprobe.c` (read-only, refuses eFuse/EEPROM
  addresses, stops at the first config() write), `tools/h2cinside.py`,
  `tools/channelevents.py`, `tools/probetiming.py`, `tools/sixevents.py`,
  `tools/scanperiod.py`. Scripts not in the repo stay in the capture
  directory.
- Two ask-opus reviews (11:52 and 12:17; saved in the capture dir and in
  `~/.local/share/doorpi-agent/reviews/`). Review 1: C1 holds with errors
  in my numbers (0x0820 holds 0x01000100, not 0x00010001; a gap 4.2 ms);
  C3 and C8 did not hold (the tally counted the routine mailbox pairs of
  the quiet minutes; the 0x08A0 read was classed as another reader's);
  C2, C5, C7 cannot tell; C4, C6 hold. Review 2 (after the fixes): D1-D3,
  D5, D6 hold; D4 could not be told from its evidence file - redone per
  event: two lost-line artefacts, one real (the seventh case); D7 remains
  a hypothesis. All worked into wedge.md, README and ERRATA #16.
  Review 3 (13:09, on where in a scan the reads fall; `out/review-3.md`):
  E1 holds (a scan makes per channel a change to it and, 84-115 ms later,
  the change back; 1,888 changes in five healthy files, 140 = 7.4 % in the
  home channel's own pass) with my description corrected: one change is
  ONE config() call with two writes to 0x0840, not two calls. E2 holds for
  events 1-6 (by the order of the writes: 1 = return from channel 11 with
  home channel 6; 2, 3 = return of the home channel's pass; 4, 5 = its
  dwell; 6 = return from channel 12), cannot tell for event 7. E3 ("4 of
  7 in the home pass, 0.09 % under an even spread") does NOT hold: the
  mailbox code runs every 2.07 s, about five scan slots, so its checks
  sit on every fifth slot and the test ignored which changes had a check
  at all. E4 (event 1: the AP's data frames stop 0.354 s and its beacons
  0.370 s before the read; the beacon stream of the other events runs
  across the read) holds for the numbers with two corrections (reception
  is zero from 0 s, not +1.0 s; frame lengths 434-481) and cannot be read
  as a precursor: the same stream stops in every dwell of that scan.
- The control review 3 named was run afterwards (`scripts/changetypes.py`,
  `out/changetypes.txt`, `out/changetypes-wedge-file.txt`; unreviewed):
  mailbox reads inside a config() call by the channel the scan was on,
  six files of Nov 29 - Dec 1: 1: 2, 4: 1, 5: 2, 10: 3, 11: 5, 12: 2,
  13: 3; wrong reads after them: channel 11: 4 of 5 (events 2-5), channel
  12: 1 of 2 (event 6), others: 0 of 11. Nov 6 (home channel 6): channel
  11: 1 of 1 (event 1), others: 0 of 5. Hypothesis, n = 5, groups chosen
  after the events were seen: a wrong read needs the mailbox read inside
  the call AND the scan being on channel 11 or 12. In wedge.md as a
  hypothesis with the table; not in README's findings; not pushed.
- Frame counts around each read (`scripts/airaround.py`, `out/airaround.txt`,
  `out/event-dumps.txt`): in events 2, 3, 4, 6 and 7 the 441-byte beacon
  frames run across the read (last 7-172 ms before, next 33-169 ms
  after); in event 5 until 5.3 s after it. Health log 23:00-00:18 of
  Nov 30/Dec 1: 8.6-9.6 beacons/s in every sample until 00:12:28, 0.0 at
  00:15:28 (`out/link-around-events-3-4-5.txt`).
- My mistakes this run, for the record: a write's length taken from the
  value's bits; the probe's gate comparing bytes with text; 0x0820's value
  written with permuted digits in my notes, brief and README (reviewer);
  "311 mailbox pairs next to channel changes" without an adjacency limit,
  MAC events counted twice; three lost-line artefacts taken for slow reads
  returning another register, and for a while for a second kind of fault;
  an evidence file for the lost-dwell claim that showed writes only
  (reviewer); the seventh case sorted as an artefact for hours; Python's
  fcntl.ioctl() copies its argument (asynchronous URBs mis-paired);
  Python too slow for the driver's gap (C helper written); fcntl.ioctl
  through ctypes needed for URBs; several commands refused by the
  permission mode (cd compounds, for loop, curl, rm, gcc, git -C).
  After the first commit of this run: "six healthy sessions" written
  although the six are two driver sessions and one of them is the wedge's
  start, which reviewer 1 had pointed out (ERRATA #17 a); the seventh case
  called harmless although its lines were never accounted for (#17 b); a
  script that did not unwrap the capture's 4096-s stamp reported a 10-s
  gap in the beacons before the read of Nov 30 23:53 - the health log
  showed none, the file is 4,488 s long and holds every stamp twice
  (#17 d); "4 of 7 in the home channel's pass, 0.09 %" taken for a
  finding until review 3 (#17 c); three more bugs in fresh scripts on the
  way (event looked up by data only, channel compared with all bits,
  a stale loop variable printed), each caught by its own output.
- Not done: the exposure table over all healthy captures and its review
  (BACKLOG 2 (0)); counting config() calls without a write to 0x0840
  (2 (0b)); checking the 34 "other channel" readbacks of the wedged
  hours; the firmware side (BACKLOG 2 v); a follower that counts wrong
  reads live (the tool needs whole files). The new analysis scripts
  (`airaround.py`, `changetypes.py`) have no tests and are not in the
  repo.
- Evidence: `~/wedge-captures/20261201-0830-daily/` (README.txt is the
  index; `out/six-events-raw.txt` has the raw lines of the six events,
  `out/event-c-raw.txt` those of the seventh; `out/airaround.txt`,
  `out/event-dumps.txt`, `out/changetypes*.txt` the later counts).
- End-of-run check 13:21 (from the Pi): wlan0 associated on channel 11
  at -40 dBm, 8.9-9.3 beacons/s over the last three logger samples,
  beacon loss 0, pings through wlan0 3/3, smartlights HTTP 200, RF 0x18 =
  0x0040B in the modeag heartbeat of 13:19; wifi-calmond, usbmon-wifi,
  smartlights, wifi-regwatch, wifi-regdump and wifi-modeag-log active; no
  wedge-* unit, no failed unit. An earlier check at 12:35 was the same.
- One push (six wrong reads during scans; the wedge was one; null
  result; a later grouping of mine did not survive review).
- Next: BACKLOG 1 (with step 1d) and 2 (the exposure table first, then
  the controls, cheapest first).

## 2026-12-02 08:30-20:00 — daily run (GLM 5.4)

- Did: fetched the eight capture files of the night before rotation and
  counted them (4,646 channel changes, 2 wrong reads: events 7 and 8);
  read the driver's accessors, the allocation of its private structure,
  the kernel's DMA cache routine, the mutex code and the USB host path
  from the running machine code (`tools/kfun.py`); defined the two
  wrong-word forms and the order classes (`tools/events.py`,
  `tools/contend.py`, `tools/exposure.py`); built a control driver on
  the Pi (kernel.org v6.18.50 rtl8xxxu with `usb_buf
  ____cacheline_aligned`, `tools/rtl8xxxu-fix/`) and ran the scan load
  on it (phase B); after the second review: read the running code of
  all three modules through the page tables (`tools/pgwalk.py`), ran
  the unmodified module again in a fresh session under the same load
  with a kprobe trace of every thread queuing on a mutex (phase A2,
  `tools/waitertrace.sh`), repaired the second wedge of the day,
  reinstalled the control build; after the third review: the same
  waiter trace under the control build (45 min of load).
- Saw:
  - 17 wrong reads by the driver, Nov 6 to Dec 2. Each word is the
    register buffer's content from before the read: (a) the payload of
    the last 4-byte transfer, 11 times; (b) mailbox byte, the two USB
    checksum bytes of that packet, old byte 3, 6 times; neither 0.
    Order with the mailbox code: bracketed 7, followed 7, alone 3.
  - Scan load, one scan request every 5 s. Unmodified driver: 8 wrong
    reads and 2 wedges in 92 load-minutes. Phase A 11:05-11:36 (driver
    68 h old): 8,273 channel changes, 5 wrong reads (events 9-13),
    wedge at 11:31:40 (0x0824 = 0x800004D5). Phase A2 15:48-16:49
    (driver 2 min old): 13,107 channel changes, 3 wrong reads (events
    14-16), wedge at 16:25:20 (RF 0x18 = 0xF4001, then 0xF4401); event
    17 at 17:05 in a 5-min load. Control build: 0 wrong reads in 225
    load-minutes (38,508 channel changes in phase B, reviewed; by the
    other counter 45,125 in all).
  - Two wedges undone with one register write and no reload: 0x0824 =
    0x80390004 at 11:39:17, authenticated 3 s later (n=1 for this kind);
    RF 0x18 = 0x00401 at 16:51:36, authenticated 1 s later (n=2 with
    Dec 1). Outages: 11:31-11:39 and 16:26-16:51.
  - Waiter trace, unmodified module, 15:47-16:32: a thread queued on the
    register mutex during 14 register reads: 3 wrong (all three wrong
    reads of that time); without such a thread 0 of 112,849. In the
    wedge read the watchdog worker queued itself 98 µs into the 208-µs
    flight. Mirror image, the watchdog's mailbox reads: 7 of 25 with a
    thread queued during the flight returned the previous payload's
    first byte, 2 of 1,023 without. Control build, 18:46-19:31: 0 of 11
    and 0 of 35.
  - The register mutex is the address on which threads queue right
    after entering `rtl8xxxu_read8` from the H2C code (function tracer
    and kprobe in one buffer); on this uniprocessor build `struct
    mutex` is 12 bytes, so wait list and buffer share the line.
  - In usbcore's submit path usbmon's hook runs before the DMA mapping
    (a cond_resched and a kmalloc in between); at giveback the unmap
    comes before usbmon's copy of the buffer.
  - The two differing reads of 0x0800 (16:04:41 unmodified, 18:59:02
    control build) were lost callback lines paired with the read of
    0x0884 / 0x0824 four transfers later: not wrong reads.
- Reviews: three, all with the verdict "hypothesis".
  - Review 1 (10:08): my layout offsets came from a header of another
    kernel version (running module: mutex +392, buffer +404); counts
    inconsistent between outputs; the wedged file counted as "link
    working"; wrong mutex lines cited; durations wrong.
  - Review 2 (15:27): the wedge of phase A tried both APs (I had written
    "only the mesh repeater"); the 0x0884 write is the transfer before
    the read; the patch is not single-variable (the members after the
    buffer move by 12 bytes); my Poisson test ignored that the classes
    were chosen after events 1-8 (honest figure about 4e-5); mailbox
    bytes 0x04 and 0x05 are ordinary busy values, so events 3 and 8 do
    not show a lost mailbox read. "Supported as a hypothesis by one
    strong intervention, but not yet the cause"; missing: A-B-A, the
    waiter step, the running code, more patched hours.
  - Review 3 (18:37): "strongly supported hypothesis, not the cause".
    The control build tests the shared line, not the act of queuing
    (inferred); the waiter times cannot be trusted before the first
    clock anchor, and inside it the alignment check peaks at +40 to
    +220 µs; no single harm window explains the register reads and the
    mailbox reads; the two channel-change counters disagree; D16
    cannot tell. Asked for, in its order: the waiter trace under the
    control build; one counter for all phases; to cause the fault on
    purpose with a host-controller timestamp; a separate look at the
    0x0800 read. The first two and the last were done after it and are
    not reviewed.
- ERRATA #18-#22: the channel grouping; the layout offsets; "which side
  cannot be told" and "what changes 0x0884/0x0E08 is not known"; "40 bf
  has no source"; Nov 10 and Nov 25 "not covered".
- Mistakes:
  - kprobes on the rtl8xxxu module text arm but never fire on this
    kernel (three more attempts today); the function tracer does work
    for module functions.
  - A probe attempt of mine turned the waiter trace off for 2 min
    (15:52-15:54).
  - The offset between trace clock and capture clock was evaluated at
    the wrong time for an hour (33 ppm x 54 s = 1.8 ms error): the wedge
    read's waiter seemed to fall outside its flight. Found by building
    the timeline transfer by transfer.
  - The capture files were placed on the 4096-s stamp wrap wrongly
    twice (a file one wrap off; snapshot files that overlap rotated
    ones). Both times every read fell "outside the traced time".
  - Selecting the function tracer empties the ring buffer on this
    kernel: the waiter events of 16:32-16:41 and of 17:00-17:05 were
    lost that way; and `functrace.sh` spends minutes reading
    `available_filter_functions`, so two of its windows ran after the
    load I had started for them had ended.
  - An alignment check used a window padding of 60,000 µs instead of
    60 µs and was flat at every shift.
  - Three ask-opus calls were refused by the permission mode (heredoc
    too long); the brief went into a file and a short heredoc pointed
    at it.
  - `tools/readbacks.py` counted the first read of a channel change as
    a wrong read when its callback line was lost and the call was not
    recognised as config() (the "0x0800 reads", on both modules): the
    rule now holds everywhere (49 tests); a formatting bug for a note
    without a following transfer came with it and was caught by a new
    test. `tools/events.py` crashed on reads of the driver's init code
    (one line).
  - I wondered for an hour why 0x0E08 read 0x0390282A on the control
    build and 0x01802806 on the unmodified one: the second is event 14
    written back.
  - `tools/repair.sh` had the wrong mask (0xFF00F) until 18:20; the
    wedge of 16:25 was repaired by hand with the playbook's value.
  - The 0x0840 write after the wedge read, and the mailbox write, were
    not in the capture (lost lines) and I first wrote the echo readback
    and a tracking artefact of the tool up as wrong reads.
  - The second load of the unmodified module ran 60 min although its
    first wedge came at 38 min: I was writing analysis scripts and
    polled only every five minutes, so the stick stayed wedged for
    26 min (16:25-16:51) before I read the registers. Evidence first,
    but a wedge found under load should be repaired within minutes.
  - Several commands refused by the permission mode (cp with many
    arguments, process substitution, rm, `find /`, `git -C`, paths
    outside the working directories).
- Not done: to cause the fault on purpose; all times on one clock (the
  function tracer on `usb_hcd_map_urb_for_dma` and
  `usb_hcd_giveback_urb` with the waiter probe); the wedge of 11:31 has
  no trace; the beacon rate since the AP's channel switch (6.1-6.5/s,
    since the reload of 17:14 6-8.6/s); the upstream patch; the ESP32
  sniffer (setup request); BACKLOG 3 (bit tests).
- Evidence: `~/wedge-captures/20261202-0830-daily/` (README.txt is the
  index; `out/review-1.md` to `review-3.md`; `out/wedge-section-dec2.md`
  is the published section as written).
- End-of-run check 19:56 (from the Pi): wlan0 connected on channel 6,
  8.3-8.7 beacons/s over the last four logger samples, pings through
  wlan0 4/4, smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 =
  0x0390282A, 0x0824 = 0x80390004, RF 0x18 = 0x07406; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch, wifi-regdump, wifi-modeag-log
  and wifi-watchdog.timer active; no failed unit, no wedge-* unit;
  tracefs as before the run (no kprobe, tracing off); eth0 up. The
  driver is the control build (sha256 08be3112…, running code read:
  buffer at +416).
- One push (second wedge caught and repaired; the reviewer's verdict).
- Next: STATE "Next run"; BACKLOG 2 (iii) first.

## 2026-12-02 21:40 — supervising Claude session: run cut off by the GLM quota
- The Dec 2 daily run ended at 20:02 with z.ai "Weekly/Monthly Limit
  Exhausted" (429, resets 2026-12-04 00:52) after 851 turns, before its
  commit and push. Its journal, STATE, Pi restore and push were already
  done; the Pi was checked at 21:24: associated, services active, control
  build loaded.
- Committed its work as left. Before that, the real SSID was removed from
  `tools/repair0824.sh` and `tools/rtl8xxxu-fix/install_patched.sh`
  (publishing rule 3); they now look the WiFi connection name up with
  nmcli. The copies on the Pi still have the literal name: sync them.

## 2026-12-04 09:10 — daily run (GLM 5.4), soak mode: short check
- Reason daily (the queued run of Dec 3 08:30 never started). No inbox
  items. Nothing was changed on the Pi: no write, no reload, no tool.
- Pi at 08:30: up 20 days; wifi-calmond, usbmon-wifi, smartlights,
  wifi-regwatch and wifi-modeag-log active, the three timers waiting; no
  failed unit, no wedge-* unit; no journal entry of priority warning or
  higher since Dec 3 08:00. The driver is the control build (sha256
  08be3112…).
- Link since the last run (Dec 2 20:10), from the Pi's own logs:
  - journal: no disconnect, 0 CTRL-EVENT-BEACON-LOSS, no reload. One
    event: the AP switched to channel 11 at Dec 3 20:23:18.
  - watchdog: 0 lines other than start/finish.
  - health.log, 4,716 samples of 30 s (Dec 2 17:15 to Dec 4 08:33): no
    sample without association, none with beacon loss, none with a tx
    failure; 21 with the signal below -70 dBm. beacon/s median 8.3 (Dec 2
    17:15-20:10, n=350), 8.4 (to Dec 3 08:30, n=1,480), 8.5 (to 21:30,
    n=1,560), 9.0 (since, n=1,326). `tools/healthstats.py`: no complete
    hour with a median below 7.5/s after Dec 2 14:00 (18 of 126 before,
    Dec 1 20:00 to Dec 2 14:00).
- Markers since the control build was loaded (observed):
  - markers.log, Dec 2 17:14:45 to Dec 4 08:32:07 (141,386 one-second
    samples): every one of its 1,701 lines holds 0x0884 = 0x000004D5 and
    0x0E08 = 0x0390282A (the watcher writes a line whenever one of its
    six registers changes; only 0x0608 and 0x001D did).
  - modeag.log: 226 lines, all bits 12-19 of RF 0x18 = 0x07, link
    Connected. One "change" line with unchanged bits and link follows
    each rotation of the capture (34 of 34, 0.5 to 4.4 min after it;
    cause not examined). The "ch" of a line is the channel of the write
    that triggered it, not the association channel (`sudo iw dev wlan0
    link` on the Pi; `iw` is not in the path without sudo).
  - wifi-regwrite.log unchanged since Dec 2 16:51: 39.5 h without write,
    reload or wedge.
- Readbacks of the night: fetched the eight rotated files at 08:32 (Dec 3
  21:30 to Dec 4 07:30, 10.0 h) with health.log, markers.log, modeag.log,
  the 3-hourly dumps and wifi-regwrite.log. `tools/readbacks.py --carry`
  (.8 to .1): 428,544 control transactions; 4,281 config() calls, 34 with
  the H2C code inside; **0 wrong reads**; 4 RF readbacks differing in the
  channel only (lost lines); 1 read of 0x0824 after a cut HSPI sequence.
- **One differing read, not counted, not settled** (readbacks-night.txt
  line 129; raw lines 228,629-228,638 of file 2):
  - The driver's read of 0x0820 (submit stamp 1392588209) is paired with
    a callback 463 µs later carrying 0x0010740B; the register holds
    0x01000100 (251 of 252 reads of it in the night). An OUT callback
    without its submit line follows 2.07 ms later, then no line for
    9.45 ms: the rest of that channel change is missing from the capture.
  - 0x0010740B is what the read of 0x08B8 returned in the next channel
    change, 22 ms later. Reading A: the callback of the 0x0820 read and
    the submit of the 0x08B8 read were lost and the tool paired the first
    submit with the second callback, the form of the two "0x0800 reads" of
    Dec 2. Reading B: a wrong read of a form not seen before (the 17
    known ones carry the last payload, here 0x80390004) and the first on
    the control build.
  - The flight time does not decide: 9 of the driver's 252 reads of
    0x0820 took 400 µs or more and 8 of them returned 0x01000100. The
    spacing of the lines does not decide either.
  - Dumps of 03:27 and 06:27 (before and after): 0x0820 identical; they
    differ where healthy dumps three hours apart differ too (control
    saved). So it left nothing in the registers three hours later.
  - n=1 in 4,281 channel changes. Cannot tell. Not reviewed, not pushed;
    in STATE "Open threads" and BACKLOG for the Dec 16 run.
- The capture ring holds 10 h, not 12: rotation every 75 min since Dec 2
  evening (the file passes 20 MB after 75 min; every 90 min on Dec 1-2).
  Dec 2 20:10 to Dec 3 21:30 is in no capture. The two watchers cover the
  whole time; readbacks cover 10 of every 24 h.
- Mistakes: 59 tool calls for a short check (20-30 were the aim). Refused
  forms (a `for` loop; `cd dir; cmd > file; cat file | cut`; `cd dir &&
  cmd | tee`), a helper of mine written with a wrong bracket (four
  calls), the tar extracted into a directory that did not exist, a helper
  that looked for the note at the wrong time, `regcmp.py` called with the
  wrong arguments (plain `diff` used instead). I first took the long
  flight as a sign of a mispaired line, then counted the long flights
  (8 of 9 with the expected value).
- Not done: the tracing state (tracefs is not readable without root; I
  did not touch tracing); the Pi's copies of `tools/repair0824.sh` and
  `tools/rtl8xxxu-fix/install_patched.sh` still hold the literal
  connection name (to sync in a run that may change tools).
- Evidence: `~/wedge-captures/20261204-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:50 (from the Pi): associated on channel 11, 9.0-9.3
  beacons/s, pings through wlan0 4/4, smartlights HTTP 200, 0x0884 =
  0x000004D5, 0x0E08 = 0x0390282A, 0x0824 = 0x80390004, RF 0x18 =
  0x0740B (two reads agree); the five services and three timers above
  active, no failed unit, no wedge-* unit; eth0 up.
- No push: nothing counted as a wrong read, no wedge, no broken service.
- Next: STATE "Next run".

## 2026-12-05 08:55 — daily run (GLM 5.4), soak mode: short check
- Reason daily. No inbox items. Nothing was changed on the Pi: no write,
  no reload, no tool. (The Dec 4 run had ended at its turn cap before
  committing; its files were committed unchanged first.)
- Pi at 08:39: up 21 days; wifi-calmond, usbmon-wifi, smartlights,
  wifi-regwatch and wifi-modeag-log active, the timers wifi-watchdog,
  usbmon-rotate and wifi-regdump waiting; no failed unit, no wedge-*
  unit; no journal entry of priority warning or higher since Dec 4
  08:30. The driver file is the control build (sha256 08be3112…).
- Link since the last run (Dec 4 08:50), from the Pi's own logs:
  - journal (6,839 lines): no disconnect, no rtl8xxxu line, no kernel
    line, no reload; 25 group rekeying.
  - watchdog: three lines other than start/finish, all on Dec 4 (below).
  - health.log, 2,896 samples of 30 s (Dec 4 08:30 to Dec 5 08:37): no
    sample without association, none with a tx failure, 3 with the
    signal below -70 dBm; beacon/s median 9.0 in both periods (Dec 4
    08:30-22:30: n=1,680, p10 8.6; night: n=1,216, p10 8.7).
    `tools/healthstats.py`: no complete hour with a median below 7.5/s.
- **Two dips of the beacon rate on Dec 4** (observed, n=2; cause not
  known; README section 3 of the Dec 5 capture directory):
  - 17:30:34-17:36:04 (12 samples): 6.6-8.3 beacons/s (9.1-9.2 before,
    8.4-9.3 after), signal unchanged (-40/-44 dBm), no beacon loss
    counted, rxdrop 1,277 -> 1,291 inside the dip. The watchdog lost one
    ping at 17:34:49 ("gateway unreachable (1)", log-only, no reload) and
    logged "gateway reachable again" at 17:36:06.
  - 21:24:34-21:32:34 (17 samples): 5.1-6.7 beacons/s (8.0-8.8 before,
    8.3-8.7 after), signal -40/-36 dBm; the beacon-loss counter 0 -> 5;
    five CTRL-EVENT-BEACON-LOSS at 21:24:31, 21:26:30, 21:26:59,
    21:28:08, 21:29:11. No disconnect.
  - Lowest beacon/s per period on the control build before: 5.2 (Dec 2
    evening, scan load running), 6.9 (Dec 3 08:30 to Dec 4 08:30), 7.6
    (Dec 4 08:30 to 17:00); 7.4 in the night after. The beacon-loss
    counter (health.log since Nov 27) rose on Dec 1 (+4), Dec 2 (+20;
    unmodified driver, channel 6) and Dec 4 (+5), on no other day.
  - 0x0884 and 0x0E08 (markers.log) and bits 12-19 of RF 0x18
    (modeag.log) unchanged through both. Neither dip is in a capture (at
    08:39 the ring started at 22:30). The dump of 21:27, inside the
    second dip, differs from its neighbours in 23 and 22 register
    lines; healthy pairs in 18 and 23.
  - Which side is responsible is open (stick, AP side, other). The
    router's event log would be the other source; it keeps about nine
    days (800 lines on Nov 29), so Dec 4 is gone by about Dec 13. Not
    asked for today: no wrong read, no wedge, no broken service. STATE
    "Next run": ask for it if dips recur in the next daily check.
- Markers since the last line checked (sample 342,751): 568 lines to
  Dec 5 08:32:24 (sample 429,140), all with 0x0884 = 0x000004D5 and
  0x0E08 = 0x0390282A; the rate is as before (about 24 lines an hour,
  0x0608). modeag.log: 135 new lines (95 hb, 20 rotated, 20 change), all
  0x0740B, Connected, channel 11. wifi-regwrite.log unchanged since
  Dec 2 16:51: 64 h without a write, a reload or a wedge.
- Readbacks of the night: fetched at 08:39 (Dec 4 22:30 to Dec 5 08:30,
  10.0 h; the ring rotated at 08:30:05). `tools/readbacks.py --carry`
  (.8 to .1): 428,098 control transactions; 4,178 config() calls, 28
  with the H2C code inside; **0 wrong reads** (0 RF 0x18 readbacks with
  bits other than the channel, 0 MAC register reads, 0 reads of 0x0820
  other than 0x01000100); 3 RF readbacks differing in the channel only
  (lost lines); 1 read of 0x0824 after a cut HSPI sequence; 1,366
  transfers longer than 2 ms (callback line lost: not judged). Long
  reads (`check2.py flights-urb c23ebb00 0820,08b8,0824`): one of 0x08B8
  (549 µs) and one of 0x0824 (979 µs), both with the usual value. No
  NOTE or EVENT line in the output.
- Mistakes: about 52 tool calls for a short check (20-30 were the aim).
  The journal fetch was redirected into a directory I had not created
  (as on Dec 4); shell variables in two commands, refused by the
  permission mode (listed in STATE since Dec 2); a helper written with
  the Write tool came out without its blank lines (SyntaxError, three
  runs) and was rewritten; two labels of its modeag output are swapped
  (the README says which). `sudo -n /home/florian/wedge-tools/linkcheck.sh`
  answered "command not found" although the file is listed there (cause
  not checked, nothing changed); the repo's copy ran with `ssh doorpi
  'sudo -n sh -s' < tools/linkcheck.sh`. The fetch came nine minutes
  too late for the capture of Dec 4 21:15-22:30.
- Evidence: `~/wedge-captures/20261205-0830-daily/` (README.txt is the
  index).
- End-of-run checks 08:48 and 08:57 (from the Pi): associated on channel
  11, 8.4-9.1 beacons/s, pings through wlan0 4/4, smartlights HTTP 200,
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0824 = 0x80390004, RF 0x18
  = 0x0740B (two passes agree), 0x0800, 0x0900, 0x086C and 0x0838 as on
  Dec 4; the five services active, no failed unit, no wedge-* unit;
  eth0 up.
- No push.
- Next: STATE "Next run".

## 2026-12-06 09:00 — daily run (GLM 5.4), soak mode: short check
- Reason daily. No inbox items (three images of Dec 6 in the Claude web
  folder belong to other conversations). Nothing was changed on the Pi: no
  write, no reload, no tool.
- Pi at 08:33: up 22 days; wifi-calmond, usbmon-wifi, smartlights,
  wifi-regwatch and wifi-modeag-log active, the timers wifi-watchdog,
  usbmon-rotate and wifi-regdump waiting; no failed unit, no wedge-* unit;
  no journal entry of priority warning or higher since Dec 5 08:30. The
  driver file is the control build (sha256 08be3112…).
- Link since the last run (Dec 5 08:57), from the Pi's own logs:
  - journal (6,456 lines): no disconnect, no rtl8xxxu line, no kernel
    line, no reload; 24 group rekeying; 3 CTRL-EVENT-BEACON-LOSS (below).
    Watchdog: no line other than start/finish.
  - health.log, 2,886 samples of 30 s (Dec 5 08:30 to Dec 6 08:33): no
    sample without association, none with a tx failure, 1 with the signal
    below -70 dBm; beacon/s median 8.9 by day (n=1,680, p10 8.5), 9.0 at
    night (n=1,206, p10 8.6). `tools/healthstats.py` was not run.
- **A third dip of the beacon rate, Dec 5 23:57:35 to Dec 6 00:08:35**
  (observed, n=3 dips since Dec 4; cause not known; README section 3 of
  the Dec 6 capture directory): 23 samples at 4.0-7.4 beacons/s (16 at
  4.0-6.0 until 00:05:05), 9.0 before, 7.5-8.7 until 00:12:35, 9.0 from
  00:13:05; signal -40 dBm on every sample; the beacon-loss counter
  5 -> 8, CTRL-EVENT-BEACON-LOSS at 23:58:05, 23:59:28 and 00:04:21; no
  disconnect, no reload. 4.0 is the lowest rate seen on the control build
  (before: 5.1 on Dec 4, 5.2 on Dec 2 evening). 0x0884, 0x0E08 and bits
  12-19 of RF 0x18 unchanged through it.
- **The first dip inside a capture** (`usbmon-wifi.log.7.gz`, 23:45 to
  01:00, kept in the Dec 6 capture directory):
  - `tools/readbacks.py`: 0 wrong reads in the file (536 config() calls);
    no NOTE or EVENT line; the driver's reads of 0x0820, 0x08B8 and 0x0824:
    none with a flight of 400 us or more.
  - Per wall-clock minute (helper `scripts/window.py`; the file's first
    line taken as 23:45:12 from the journal of usbmon-rotate, checked with
    the logger's reads of 0x01C4 at :01 and :31): no callback with a status
    other than 0 from 23:51 to 00:14; 389-395 register reads of other
    addresses, 28-29 writes and the logger's two reads per minute, as
    before and after the dip; the burst that comes every five minutes (27
    reads of 0x0800, 1,035-1,059 writes) as always.
  - Received frames: bulk IN 1,257-1,411 callbacks per minute and 382-403
    KiB before (23:52-23:56), 1,006-1,260 and 273-357 KiB in the dip
    (23:59-00:07), 1,239-1,345 and 365-397 KiB after (00:09-00:12). In
    ten-second steps the volume falls between 23:57:20 and 23:57:30 (51-90
    KiB in the nine steps before, 35-41 KiB in the four steps after). The
    burst of the minute 23:58 began at 23:58:30, about a minute after the
    onset.
  - So on the USB side only the received volume dropped. Which side is
    responsible is open.
- Noted, not a finding (README section 5): two of the three dips fall into
  a cluster of the smartlights service's flash calls (Dec 4 17:23-17:33,
  Dec 5 23:32-23:57; the last call ended 34-64 s and 10-21 s before the
  onset), the third has no call within 16 minutes before, and nine other
  clusters of Dec 5 passed without a dip. No mechanism known; not reviewed.
- Markers since the last line checked (sample 429,140): 564 lines to Dec 6
  08:27:36 (sample 515,223), all with 0x0884 = 0x000004D5 and 0x0E08 =
  0x0390282A; the rate is as before (23.7 lines an hour, 0x0608). modeag.log:
  135 new lines (96 hb, 20 rotated, 20 change from the line of 08:32:19
  on), all 0x0740B, Connected, channel 11. wifi-regwrite.log unchanged
  since Dec 2 16:51: 88 h without a write, a reload or a wedge.
- Readbacks of the night: fetched at 08:33 (Dec 5 22:30 to Dec 6 08:30,
  10.0 h). `tools/readbacks.py --carry` (.8 to .1): 428,437 control
  transactions; 4,348 config() calls, 31 with the H2C code inside; **0
  wrong reads**; 5 RF readbacks differing in the channel only (lost
  lines); 4 reads of 0x0824 after a cut HSPI sequence; 1,327 transfers
  longer than 2 ms (callback line lost: not judged). No NOTE or EVENT
  line in the output.
- **Push**: the dips recurred, as STATE "Next run" planned, so the
  router's event log was requested (WAITING.md); the router keeps about
  nine days.
- Mistakes: about 57 tool calls for a short check (20-30 were the aim).
  `ssh -o ...` three times (refused; known); the fetch extracted twice
  (the second copy, `var/`, is still in the capture directory: 150 MB, rm
  is refused); `grep -c "group rekeying"` gave 0 because the journal says
  "Group rekeying" (recounted with -i: 24); an awk over markers.log
  compared the date field instead of the sample number; `check2.py` run
  in its mode "flights" instead of "flights-urb" once.
- Evidence: `~/wedge-captures/20261206-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:41 (from the Pi): associated on channel 11, 8.8-9.3
  beacons/s, pings through wlan0 4/4, smartlights HTTP 200, 0x0884 =
  0x000004D5, 0x0E08 = 0x0390282A, 0x0824 = 0x80390004, RF 0x18 =
  0x0740B (two passes agree), 0x0800, 0x0900, 0x086C and 0x0838 as on
  Dec 4 and Dec 5; the five services active, the three timers waiting, no
  failed unit, no wedge-* unit; eth0 up.
- Next: STATE "Next run".

## 2026-12-06 10:20 — inbox run (GLM 5.4): a spurious trigger; the beacon dips read from the capture
- Reason inbox. The hourly check at 09:08:04 started the run with "new
  inbox file(s)", but no file had arrived (the last one in the three
  folders is from 00:12). Cause, tested in the capture directory
  (`findtest/`): the check marks the time with `touch -a` on its
  `inbox-seen` file and asks `find -newer`, which on this machine compares
  with the reference's modification time; that was still the file's
  creation time of Nov 29 23:07, so the images of Dec 1 and Dec 6 counted
  as new. The three images of Dec 6 are screenshots for other
  conversations (not about this project; not copied). Proposed change
  under "Setup requests" in STATE. An inbox run is unlimited, so I used it
  for the open thread with the best evidence: the dips of the beacon rate.
- Nothing was changed on the Pi: no write, no reload, no tool, no service.
  Read there: station statistics, power save (off), timers, processes.
- **Method.** The capture of the daily run
  (`~/wedge-captures/20261206-0830-daily/`, eight files, Dec 5 22:30 to
  Dec 6 08:30) prints the first 32 bytes of every bulk IN callback: the
  24-byte RX descriptor with the TSF at arrival (bytes 20-23) and the
  first 8 bytes of the PHY status. For 1-Mbit/s frames their names are
  those of phy_sts_cck_8192s_t (kernelsrc/def.h): adc_pwdb_X[0], sq_rpt,
  cck_agc_rpt. The AP's broadcast and multicast frames follow the beacon
  by 3.5 ms and continue its sequence numbers. Scripts and outputs:
  `~/wedge-captures/20261206-0908-inbox/` (README.txt is the index).
- **The third dip (Dec 5 23:57 to Dec 6 00:09) from the capture,
  observed** (n=1; the logger's rate agrees):
  - AP beacon delivered in 1943 of 4102 beacon intervals (47.4 %) from
    23:58 to 00:05, against 3758 of 4101 (91.6 %) in the seven minutes
    before and 3717 of 4102 (90.6 %) after. Gaps geometric in both states
    (dip 935, 468, 242, 140 ... for 1, 2, 3, 4 intervals; before 3441,
    292, 21, 3).
  - The AP's group frames: as many as outside (intervals with such frames
    1499 in the dip, 1536 before), same PHY bytes. In beacon-less
    intervals the burst is missing too in 11 % of the expected cases (87
    of 788); before the dip in none, in four other windows in 13-22 %.
  - In every beacon-less interval that holds a burst (701 in the dip, 133
    before, 87 recovery, 131 and 131 after) its first frame started at
    3.54 ms or later; nothing else was delivered in the first 3.4 ms.
  - Sequence numbers: 0.700 per interval consumed but not delivered in
    the dip against 0.245 before and 0.202 after. Across a beacon-less
    interval with a burst after one with a beacon: one number consumed in
    240 of 340 cases, none in 10.
  - A byte pattern on delivered beacons: cck_agc_rpt 0xE0-0xEB,
    adc_pwdb_X[0] 0x00-0x03 and sq_rpt 0x39-0xA5 together: 42 of the 1943
    (2.2 %), 1 of 3758 before, 0 after; whole file 70 (23:56 to 00:11),
    0-2 in each other file of the night.
  - Onset over about 20 s, a tail from 00:05 to 00:12; loss per second
    40-80 % in between. Weak frames of other senders and the five-minute
    scans: as outside.
- **Inferred (labelled; the review: cannot tell, better supported than
  "the AP skipped beacons"):** the AP transmitted its beacon in nearly
  every interval and the stick did not receive it; the stick received the
  frames from 3.5 ms on normally. The loss lies in the stick's reception
  of the beacon's own airtime or in what is on the air then. Cause not
  known.
- **A fourth, smaller dip, Dec 6 04:31:05 to about 04:32:52** (observed,
  found in the capture; logger 7.6 and 7.3 beacons/s at 04:31:35 and
  04:32:05): 78.4 % of 977 intervals with a beacon against 90.1 % and
  92.2 % around it; group frames per interval and their timing unchanged.
- **The night:** no other minute with 15 % or more lost (eight files);
  9 % of the beacons missing all night; the beacon's strength changed at
  02:57 from -40 to -32 dBm (driver's formula; no event in the journal).
- **Tests the reviewer asked for:** (T1) the two other beacons on the
  channel that the five-minute scans show (189 bytes at 6 Mbit/s; 383
  bytes at 1 Mbit/s, -60 to -66 dBm) move by -2.2 and -3.9 ms per five
  minutes through the AP's beacon interval; during both dips they were
  at least 19 ms from the AP's slot; they passed through the slot at
  about 00:35 and 04:14 (the 383-byte one) and 03:53 (the other) without
  raising the loss (n=3 passages). (T2) the beacon loss does not depend on
  the AP's group
  traffic in the interval before (52.5 % against 52.7 % in the dip).
- **Review** (ask-opus 10:03, one call; brief and answer in the capture
  directory): C1 holds; C2 holds with the caveat of the missing bursts;
  C3's timing holds, "slot occupied" is an inference; C4 partly; the two
  inferences cannot tell; C5's counts hold but my naming did not (I had
  read byte 24 with the OFDM name and concluded "the receiver's gain was
  not set": withdrawn; the pattern is what weak frames look like, so
  either the beacon arrived weak or the receiver was following a weak
  transmission); C6 partly verified; C7, C8 hold. Allowed into the
  published record: the observations with n and the two labelled
  inferences; the byte pattern and the readings stay in the capture
  README. The reviewer's idea that the TSF-phase "steps" are the wrap of
  the low 32 bits (4.096 ms per wrap) checked out. Done so: wedge.md has
  a new section "Dec 5-6: dips of the beacon rate without a wedge", a
  status entry and an open item.
- **No push**: the daily run pushed today (router log request, 08:53).
- Mistakes: about 170 tool calls. Before the review: I took the RX
  descriptor for 20 bytes (read the struct only up to its fifth word) and
  for an hour believed the driver read its RSSI from the wrong bytes; a
  scan that took 385 bytes as the beacon reported four dips that were
  386-byte beacons (the logger showed 8.9-9.1); a phase reading was the
  TSF wrap. Refused by the permission mode: `sh -c`, `type`, `tee`,
  `cd ... ;` compounds, `ls` of paths outside the working directories.
- Evidence: `~/wedge-captures/20261206-0908-inbox/` (README.txt is the
  index).
- End-of-run check 10:16 (from the Pi): associated on channel 11, 8.5-9.3
  beacons/s, pings through wlan0 4/4, smartlights HTTP 200, 0x0884 =
  0x000004D5, 0x0E08 = 0x0390282A, 0x0824 = 0x80390004, RF 0x18 =
  0x0740B (two passes agree), 0x0800, 0x0900, 0x086C and 0x0838 as on
  Dec 6 08:41; the five services active, the three timers waiting, no
  failed unit, no wedge-* unit; eth0 up; driver file the control build;
  journal since 08:30: no warning, no disconnect, no kernel line.
- Next: STATE "Next run".

## 2026-12-06 13:55 — inbox run (GLM 5.4): the router's event log read (it cannot decide the dips); MAC receive counters calibrated; nothing left on the Pi
- Reason inbox: the router's event log (WAITING.md) arrived at 12:32 by
  photodrop (a text file of 800 lines, Nov 26 13:25:03 to Dec 6 12:27:57).
  Copied to `~/wedge-captures/20261206-1232-inbox/router/`; the request is
  closed in WAITING.md.
- **What the log is** (observed): 18 kinds; none reports a beacon or its
  timing; the WLAN kinds are login and sign-off with the band; three
  channel changes, the last Dec 3 20:23:18. Its clock is 0 to +1 s after
  the Pi's on eight matched events. Incomplete for client events: 4 of the
  stick's 10 logins and 2 of its 8 sign-offs (Pi's journal, Nov 29 to
  Dec 3).
- **At the four dips** (window = the certain part plus the ten minutes
  before): entries inside 1, 0, 0, 0; before 2, 0, 0, 0. The three are a
  5 GHz client's login (17:22:40, before dip 1), its sign-off (17:34:12,
  inside dip 1) and its DHCP line. No 2.4 GHz login or sign-off, no
  channel change, no prefix change, no clock update near any dip. Dip 1's
  16-minute window: 11.7 % of Dec 4's 1,425 same-length windows hold three
  or more entries; at dips 2-4, 62-83 % of the same-length windows hold
  none.
- **Conclusion** (one review, 13:18): the log cannot show whether the
  router skipped or delayed beacons, and its silence shows little. I had
  written "this source is exhausted"; the reviewer: does not hold.
- **The reviewer's lead**: the log shows two 2.4 GHz clients (same vendor
  prefix) that join for 82-127 s every 8 h, about 20 s later each time
  (A at 04:20/12:20/20:20 -> 04:29/12:29/20:29; B at 00:06/08:06/16:06 ->
  00:15/08:15/16:15 over the ten days). Client A's session of Dec 6 was
  due at 04:29:24 and would have ended 04:30:46-04:31:31; the smallest dip
  began at 04:31:00; the router logged neither event. n = 1 of four.
  My test after the review (rule stated first): none of the seven dips
  that health.log holds outside reconnects (definition: at least two
  samples below min(median - 1.5, 0.85 × median) of the ten minutes on
  either side) has its onset within 180 s of a session window. Post hoc,
  over the 46 predicted sessions with data: low samples inside 1 of 238,
  in the four minutes after 2 of 236 (Dec 1 20:26 and Dec 6 04:31, both
  after client A's sessions); 3 of 43 low samples in all, in 2.7 % of the
  time (about 1.2 expected). Hypothesis, n = 1, not supported, not
  excluded. The user is not asked anything yet (STATE "Next run" 2a).
- **Every dip since Nov 27 by that definition** (observed, not reviewed):
  Dec 2 18:48:02 (scan load running); Dec 4 17:23:04, 17:31:34, 21:24:34,
  23:19:34; Dec 5 09:56:34, 23:57:35. The Dec 6 04:31 dip is one low
  sample (7.3/s). So the journals' list of four was short: the first dip
  of Dec 4 began at 17:23:04 (with a pause of six minutes), and there are
  dips at Dec 4 23:19 and Dec 5 09:56. By era (wedge samples out): channel
  11, unmodified driver: 8,834 healthy samples, 0 episodes, 0.10-0.12 %
  low samples; channel 11, control build: 7,218 samples, 5-6 episodes,
  0.94-0.96 %. The eras differ in driver, time and the router's state: not
  a cause. The baseline loss per capture file is the same in both eras
  (6.7-7.9 % on Dec 1 against 5.7-9.2 % on Dec 4-6).
- **CRC-errored frames**: with RCR bit 8 clear, 0 of 878,756 received
  frames of Dec 5-6 carry the crc32 or icverr bit. So the capture cannot
  say what a lost beacon looked like.
- **REG_RXERR_RPT (0x0664) calibrated** (tools/rxerrcal.py; 12 selector
  writes): bits 28-31 read back; the counter is 16 bits here; a read does
  not clear it; types 0, 4 and 6 count on while another type is selected;
  healthy rates CCK MPDU OK 144-148/s, FAIL 3.2-3.7/s, false alarm 57/s,
  OFDM MPDU FAIL 83.5/s (README section 10). Hand test of
  tools/rxerrsel.py and tools/rxerrlog.py: 3 more writes; selector back
  to 0 at 13:12:57.
- **Proposed and not installed**: a read-only logger of 0x0664 and a timer
  that moves the selector every four minutes. The review: not as written -
  it would write to a wedged stick, which must be interrogated first; it
  adds a variable to the soak; the naming departs from the rule; and my
  reading of the counters was not sound as a test. Nothing was installed.
  BACKLOG 13 (d) has the revised plan for after Dec 16.
- **Review** (ask-opus 13:18, one call; brief and answer in the capture
  directory): A1 holds in its counts (my sentence about mesh was
  misleading: the two clients); A2-A5 hold; A6 does not hold as written;
  B1 holds (my total was wrong: 878,756); B2 partly (16-bit counter, two
  rows not identical, three types shown, reset bit untested); B3 and B4
  hold; the units: no. Into wedge.md: A1-A5 as observations, A6 as a
  labelled inference, the lead as a hypothesis with n. Done so.
- Changes on the Pi: 15 writes to bits 28-31 of 0x0664 (the last one back
  to 0); three tools added to `~florian/wedge-tools/` (identical to the
  repo's); one new file `/var/log/wifi-calmond/rxerr.log` (300 lines). No
  unit, no reload, no service change; RCR, RF 0x18 and 0x0824 untouched.
- **Push**: one, at the end: the router log cannot decide; nothing is
  needed from the user.
- Mistakes: about 220 tool calls. I mis-added the frame total; "second
  read identical in all rows" was false for two rows; I skipped the two
  8-hourly clients and called the source exhausted; my counter plan would
  have disabled the hourly check with a daemon (I read doorpi-check in
  time); an era comparison first included 721 wedge samples; my new
  scripts unwrapped the usbmon stamp at 2^32 µs (it wraps every 4096 s) -
  found because the spans disagreed with the 75-minute files; rxbase.py
  first read the length as the status (every file "100 % lost"). Refused
  forms: python reading the tools directory through a heredoc,
  `cd dir && ...`, `tee`, `sed` in a compound, `tail -4 a b c`.
- Evidence: `~/wedge-captures/20261206-1232-inbox/` (README.txt is the index).
- End-of-run check 13:42 (from the Pi): associated on channel 11, 8.9-9.2
  beacons/s, pings 4/4, smartlights 200, 0x0884, 0x0E08, 0x0824, RCR and
  RF 0x18 as before, 0x0664 selector 0; the five services active, the
  three timers waiting, no failed unit, no wedge-* unit; eth0 up; driver
  file the control build; journal since 12:30: no warning, no disconnect,
  no kernel line, no beacon loss.
- Next: STATE "Next run".

## 2026-12-07 09:05 — daily run (GLM 5.4), soak mode: short check
- Reason daily. No inbox item since the router's event log (the newest
  files in the inboxes are of Dec 6 00:12 and 12:32, both read).
  Nothing was changed on the Pi: no write, no reload, no tool, no unit.
- Pi at 08:39: up 23 days; system "running"; wifi-calmond, usbmon-wifi,
  smartlights, wifi-regwatch and wifi-modeag-log active (since Nov 29,
  Nov 13, Nov 13, Nov 30 and Dec 1); the timers wifi-watchdog,
  usbmon-rotate and wifi-regdump waiting; no failed unit, no wedge-*
  unit; eth0 up; the driver file is the control build (sha256
  08be3112…); no journal entry of priority warning or higher since
  Dec 6 13:40; wifi-regwrite.log unchanged since Dec 6 13:12:57. 112 h
  without a wedge, a reload or a disconnect.
- Link since the last daily check (Dec 6 08:30), from the Pi's own logs:
  - journal (8,207 lines to Dec 7 08:40): 0 disconnect, 0 rtl8xxxu line,
    0 kernel line, 25 group rekeying, 3 CTRL-EVENT-BEACON-LOSS (all in
    the dip below). Watchdog: 1,150 runs with unit lines only.
  - health.log (Dec 6 08:30 to Dec 7 08:36, 2,894 samples): none
    missing, none without association, none with a tx failure. beacon/s
    median 8.9 on Dec 6 by day (n=1,680, p10 8.6, min 7.2) and 9.0 in
    the night (n=1,200, p10 8.7, min 4.4). Three samples with a signal
    below -70 dBm on Dec 6: 02:53:35 (-102 at 9.1/s), 18:24:36 (-96 at
    7.7/s), 20:36:36 (-88 at 8.8/s). tools/healthstats.py not run.
  - markers.log since sample 515,223: 572 lines to Dec 7 08:31:40
    (sample 601,836), all with 0x0884 = 0x000004D5 and 0x0E08 =
    0x0390282A; 23.8 lines an hour as before. modeag.log since Dec 6
    08:30:24: 136 lines, all MODE_AG = 0x0740B, Connected, channel 11.
  - Readbacks of the night (fetched 08:33, Dec 6 22:30 to Dec 7 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 428,306 control
    transactions; 4,326 config() calls, 27 with the H2C code inside;
    **0 wrong reads**; 3 RF readbacks differing in the channel only
    (lost lines); 0 reads of 0x0824 after a cut HSPI sequence; 1,399
    transfers longer than 2 ms (callback line lost: not judged). No
    NOTE or EVENT line. Not looked into: 4,643 "overlapping control
    transfers" in file .6 (Dec 7 02:15-03:30) against 23-77 in the
    other seven files (Dec 4: 1,468 in its file .8); no wrong read in
    either.
- **A fifth dip of the beacon rate, Dec 6 23:00:06 to 23:06:36**
  (observed, n=5 since Dec 4; cause not known; README section 3): 13
  samples below 8.0/s at 4.4-7.9 in two parts - five at 4.4-6.3 (to
  23:02:06), 7.9 and 8.0, seven at 4.8-7.1 (23:03:36 to 23:06:36) -;
  8.2 from 23:07:06, 9.0 first at 23:13:36. The onset lies between
  22:59:36 (8.6) and 23:00:06 (6.3). Beacon-loss counter 8 -> 11;
  CTRL-EVENT-BEACON-LOSS at 23:01:28, 23:01:48, 23:05:27. Signal -44 and
  -48 dBm alternating, as before. No disconnect, no reload, no wrong
  read; 0x0884, 0x0E08 and bits 12-19 of RF 0x18 unchanged.
  - The two 8-hourly clients (STATE "Next run" 2a): the nearest slots by
    the anchors of Dec 6 are client A at 20:30 and client B at 00:16,
    2.5 h before and 1.25 h after the onset. No.
  - Counted by `erarule.py` (wedge samples left out; not reviewed): era
    E4 (channel 11, control build, Dec 3 20:23 to Dec 7 08:36; 10,106
    healthy samples, 3.51 days) has 8 episodes of two or more samples
    by rule L (this dip is two of them: 23:00:06 and 23:04:06) and 7 by
    rule A, below 7.5/s (this dip is one of 12 samples; one more is new:
    Dec 6 18:22:06, two samples at 7.4 and 7.2). Era E1 has none by
    either rule. dipscan.py (with the clients' sessions) was not run.
  - In the capture (file .8, 22:30 to 23:45; `window.py capture`,
    out/window-2300.txt): no callback with a status other than 0 from
    22:56 to 23:11; per minute 392-396 register reads of other
    addresses, 28-33 writes, the logger's two reads, and the five-minute
    burst (27 reads of 0x0800, 1,058-1,059 writes) at 22:56, 23:01 and
    23:06, as before. Bulk IN: 407-421 KiB per minute before
    (22:57-22:59), then 359, 437, 411, 391, 344, 339 KiB from 23:00 to
    23:05, 431-475 KiB after (23:07-23:10). **Unlike the third dip
    (Dec 5: 273-357 KiB against 382-403), the received volume did not
    follow the beacon rate in the first part**: the minute 23:01
    (4.4-6.2 beacons/s in its three health samples) has the most before
    23:07 (n=1; not read frame by frame: STATE "Next run" 4).
- **0x001D left 0x21 three times since Dec 3 20:23** (observed with
  `scripts/reg001d.py`; hypothesis only, not reviewed): 0x001D is byte 1
  of REG_RSV_CTRL (0x001C, kernelsrc/rtl8xxxu_regs.h:72); bit 4 is
  unnamed there (wedge.md: not a wedge marker; what it reflects is
  unknown). The watcher's log has 104 excursions since Nov 30; three
  since Dec 3 20:23:
  - Dec 4 14:18:30, at most 8 s: rate 8.5-9.4 in the 17 samples around
    it, no episode.
  - Dec 6 18:21:53, at most 165 s: the episode of rule A began 13 s
    later (18:22:06); rate 7.2-8.0 in six of the seven samples from
    18:21:36 to 18:24:36; signal readings of -26 dBm at 18:23:36 and
    -96 at 18:24:36.
  - Dec 6 22:57:26, at most 133 s: the fifth dip began 2.2-2.7 min
    after it.
  So two of the three excursions lie at an episode, and two of the seven
  episodes of rule A have one; five have none. Against it: eleven
  excursions of 29 s to 44 min on the night of Dec 3 (02:27-07:28,
  channel 6, era E3), which has one episode in 1.13 days by either rule
  (where it lies was not looked up). Nothing is read into this; the
  control is in BACKLOG (soak note of Dec 7).
- check3.py prints a median of 53 samples between the watcher's new
  lines (6 the day before): the ordering of 571 gaps (291 of at most 250
  samples, 281 above), not a new pattern (285 short gaps against 282).
- **No push**: no wrong read, no wedge, no broken service (a dip is not
  a push reason in soak mode).
- Mistakes: about 57 tool calls for a short check (20-30 were the aim;
  cap 60): the dip inside the capture and the 0x001D lines were followed
  up. An awk printed every watcher line with 0x001D other than 0x21
  (590 KB: the reload era) instead of a summary; the first reg001d.py
  kept the "=" in the value and found one run; one awk compared the
  signal field as a string and found nothing; the journal was fetched
  twice (13:40, then 08:30); two grep patterns for unit lines were
  wrong (the journal says "Starting usbmon-rotate.service").
- Evidence: `~/wedge-captures/20261207-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:48 (from the Pi): associated on channel 11, 8.3-8.9
  beacons/s, pings through wlan0 4/4, smartlights HTTP 200, 0x0884 =
  0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83, 0x0900 = 0,
  0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 = 0x80390004, RF 0x18 =
  0x0740B (two passes agree), as on Dec 4-6 (RCR not read today);
  services and timers as at 08:39; nothing was changed on the Pi after.
- Next: STATE "Next run".

## 2026-12-08 09:15 — daily run (GLM 5.4), soak mode: short check
- Reason daily. No inbox item since the router's event log (the newest
  files in the inboxes are of Dec 6, both read). Nothing was changed on
  the Pi: no write, no reload, no tool, no unit, no package (dpkg.log
  and apt history on the Pi are empty since Nov 1).
- Pi at 08:39: up 24 days 18 h; system "running"; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch and wifi-modeag-log active
  (since Nov 29, Nov 13, Nov 13, Nov 30 and Dec 1); the timers
  wifi-watchdog, usbmon-rotate and wifi-regdump waiting; no failed
  unit, no wedge-* unit; eth0 up; the driver file is the control build
  (sha256 08be3112…); no journal entry of priority warning or higher
  since Dec 7 08:30; wifi-regwrite.log unchanged since Dec 6 13:12:57.
  136 h without a wedge, a reload or a disconnect.
- Link since the last daily check (Dec 7 08:30), from the Pi's own logs:
  - journal (6,478 lines to Dec 8 08:39): 0 disconnect, 0
    CTRL-EVENT-BEACON-LOSS, 0 rtl8xxxu line, 0 kernel line, 25 group
    rekeying, 0 NetworkManager state change. Watchdog: 1,152 runs with
    unit lines only.
  - health.log: Dec 7 by day (n=1,680) and the night of Dec 7-8
    (n=1,200): none missing, none without association, none with a tx
    failure. beacon/s median 8.7 by day (p10 8.3, min 6.9) and 8.6 in
    the night (p10 8.2, min 7.1), against 8.9 and 9.0 the day before.
    One sample below -70 dBm (-106 in the hour from 05:00 on Dec 8).
    The beacon-loss counter stayed at 11. 73 runs below 8.0/s since
    Dec 7 08:30, of 1-3 samples each (38 samples at night), lowest
    6.9/s.
  - markers.log since sample 601,836: 569 lines to Dec 8 08:31:56
    (sample 688,223), all with 0x0884 = 0x000004D5 and 0x0E08 =
    0x0390282A, 0x06B8 = 0, 0x0522 = 0; 22-26 lines an hour; 0x001D in
    472 lines 0x31 and in 97 lines 0x21 (below). modeag.log since Dec 7
    08:31:38: 136 lines, bits 12-19 of RF 0x18 = 0x07 and link
    Connected in all; 129 lines MODE_AG = 0x0740B, 7 lines 0x0740C
    (ch=12, Dec 8 02:15:24 to 03:30:11): the logger keeps the value of
    the write in which bits 12-19 last changed, or after a rotation the
    first write it reads in the new file, until bits 12-19 change again
    (tools/modeaglog.py:148-156); the first RF 0x18 write in the file
    rotated at 02:15 was a scan's write for channel 12. Not a sign that
    the register was on channel 12 (iw: channel 11; associated in every
    sample). The same on Dec 2, 13:00-14:30 (six lines).
  - Readbacks of the night (fetched 08:32, Dec 7 22:30 to Dec 8 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 427,495 control
    transactions; 4,174 config() calls, 27 with the H2C code inside;
    **0 wrong reads**; 2 RF readbacks differing in the channel only
    (lost lines); 0 reads of 0x0824 after a cut HSPI sequence; 1,306
    transfers longer than 2 ms (callback line lost: not judged). No
    NOTE or EVENT line. The long test: five nights of 10.0 h, 21,307
    channel changes, 0 wrong reads, and 225 load-minutes on Dec 2.
- **The beacon rate's median fell in steps on Dec 7** (observed with
  `scripts/ratewindows.py`; cause not known; not reviewed): per hour
  9.0-9.1/s to 09:59, then 8.7-8.8 from 10:00 to 19:59 (p10 8.3-8.5),
  8.4 from 20:00 to 23:59, 8.6-8.7 at night. Equal clock windows of
  19.5 h (n=2,341 each): Dec 7 13:06 to Dec 8 08:37 median 8.6, p10
  8.2, min 6.9, 70 samples below 8.0 and 16 below 7.5; the day before
  9.0, 8.6, 4.4, 36 and 16; two days before 8.9, 8.6, 4.0, 43 and 26.
  So the mild samples became more, the deep ones not. The signal's
  common readings moved that day (-40 dBm through the night of Dec 6-7
  and from 15:00 to 18:00; -48/-44 from 09:00 to 14:00; -34 from 19:00
  to 23:00; -34/-36 at night; -40 again from 04:00; on Dec 6 -32/-34 to
  14:00, then -44/-48). Not separated: the AP's side, the stick's
  reception, the time.
- **0x001D has read 0x31 since Dec 7 13:06:52** (observed with
  `scripts/reg001d.py` and the three-hourly dumps; what it reflects is
  not known; not reviewed): 21 -> 31 at Dec 7 12:27:31, back by 13:00:27
  at the latest; 21 -> 31 at 13:06:52 and 0x31 on every watcher line
  since (459 lines, 19 h 25 min). Before: 0x21 since Dec 3 20:23 except
  three excursions of 8-165 s. Dumps (0x1D/0x1E): 21/3E in the 33 dumps
  of Dec 3 09:27 to Dec 7 09:27, 21/CE at Dec 7 12:27, 31/CE in the six
  dumps of Dec 7 15:27 to Dec 8 06:27 (on Dec 3: 21/CE, 31/3E, 31/CE).
  Byte 0x1E has no name in rtl8xxxu_regs.h either; it changed (bit 7)
  between the dumps of 09:27 and 12:27, the window in which the rate's
  median fell first. The driver's source touches only bit 0 of 0x001D
  (kernelsrc/rtl8xxxu_core.c:1930-1940). The read-only dump of 12:27
  ended 22 s before the first excursion; the three earlier ones did not
  begin after a dump. Rates at the two changes 7.7-9.0/s, no episode.
  The dump of 15:27 differs from that of 12:27 in 23 lines, 18 of which
  also differ in both other pairs compared that day; 0010 only across
  the change. By the anchors of Dec 6 (extrapolated by three slots) the
  first excursion began 3-4 min before client A's expected slot of Dec 7
  (n=1, nothing read into it). The control planned in BACKLOG (soak
  note of Dec 7) stands, with five excursions instead of three.
- **Episodes by the fixed rules** (`erarule.py`; not reviewed): era E4
  (Dec 3 20:23 to Dec 8 08:37, 12,987 healthy samples, 4.51 days): rule
  L 8 episodes of two or more samples and 7 of three or more, as on
  Dec 7 (none new); rule A 8 (7 on Dec 7), of which the new one is Dec 7
  21:24:37, two samples at 7.2 and 6.9/s. Era E1: none by either rule.
  The 8-hourly clients: the onset is 54 min after client A's expected
  slot of about 20:31. No. dipscan.py with the sessions not run.
- **"Overlapping control transfers" of readbacks.py inferred to be missing
  callback lines in the capture** (inferred from one file, n=1, with
  `scripts/overlaps.py`; not checked in other files, not reviewed): file .7 (Dec 8 01:00-02:15) 38,522 against 40-385 in the
  other seven files (Dec 7's .6: 4,643; Dec 4's .8: 1,468). The
  overlapping submits are control-IN reads of 0x0E08, 0x0884, 0x06B8,
  0x0522, 0x0608 and 0x001D (3,120-3,400 each: the register watcher's
  six reads a second), writes of 0x0824 (2,242) and reads of 0x01CC
  (1,502). The transfer "in flight" was 1,525 s old at the median and
  3,121 s at most, so its callback line is missing, not the transfer
  still running (522 config() calls in the file, as in the others; the
  link up). 58 of 75 minutes affected, 1 to 2,090 per minute. Which
  lines are missing was not found (a tag submitted again before its
  callback hides the lost line). The tool's own lost-line count is 0
  for this file. 0 wrong reads. Nothing to do in a daily run.
- **No push**: no wrong read, no wedge, no broken service.
- Mistakes: about 55 tool calls for a short check (20-30 were the aim;
  cap 60): the 0x001D change, the lower medians and the overlaps were
  each followed up. The first README had four slips, found on re-reading
  it against the outputs (overlap counts in the wrong order, one hourly
  median row off by an hour, "no unit ran" wider than the list checked,
  a dump-diff sentence stronger than three pairs allow). One chain with
  zcat was refused. Three calls for one table of the dumps (wrong awk
  fields; a directory name with a hyphen). The first overlaps.py failed
  (wrap offset None). journalcheck.py's unit patterns remain wrong; the
  counts come from grep.
- Evidence: `~/wedge-captures/20261208-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:49:48 (from the Pi): associated on channel 11,
  8.0-8.6 beacons/s, pings through wlan0 4/4, smartlights HTTP 200,
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83,
  0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 =
  0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-7;
  services and timers as at 08:39; nothing was changed on the Pi after.
- Next: STATE "Next run".

## 2026-12-09 08:53 — daily run (GLM 5.4), soak mode: short check
- Reason daily. No inbox item since the router's event log (the newest
  files in the inboxes are of Dec 6, both read). Nothing was changed on
  the Pi: no write, no reload, no tool, no unit, no package (dpkg.log
  and apt history on the Pi are empty since Nov 1).
- Pi at 08:39: up 25 days 18 h; system "running"; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch and wifi-modeag-log active
  (since Nov 29, Nov 13, Nov 13, Nov 30 and Dec 1); the timers
  wifi-watchdog, usbmon-rotate and wifi-regdump waiting; no failed
  unit, no wedge-* unit; eth0 up; the driver file is the control build
  (sha256 08be3112…); no journal entry of priority warning or higher
  since Dec 8 08:30; wifi-regwrite.log unchanged since Dec 6 13:12:57.
  160 h without a wedge, a reload or a disconnect.
- Link since the last daily check (Dec 8 08:30), from the Pi's own logs:
  - journal (6,329 lines to Dec 9 08:39): 0 disconnect, 0
    CTRL-EVENT-BEACON-LOSS, 0 rtl8xxxu line, 0 kernel line, 25 group
    rekeying, 0 NetworkManager line. Watchdog: 1,148 runs, unit lines
    only; usbmon-rotate 97 runs, unit lines only. Other units started:
    apt-daily three times; apt-daily-upgrade, dpkg-db-backup, logrotate,
    man-db and systemd-tmpfiles-clean once each. The three lines with
    "failed" are the sudo lines of the agent's own commands.
  - health.log: Dec 8 by day (n=1,680) and the night of Dec 8-9
    (n=1,200): none missing, none without association, none with a tx
    failure. beacon/s median 8.7 by day (p10 8.3, min 7.0) and 8.7 in
    the night (p10 8.4, min 7.3), against 8.7 and 8.6 the day before and
    8.9 and 9.0 two days before. Four samples below -70 dBm by day
    (-98 and -86 at 08:52 and 08:53, -90 at 15:04 and 15:32; their
    rates 8.7, 8.2, 8.8 and 8.5). The beacon-loss counter stayed at 11.
    42 runs of samples below 8.0/s since Dec 8 08:30, each of one sample
    (28 by day, 14 at night), lowest 7.0/s; the day before 73 runs of
    1-3 samples.
  - markers.log since sample 688,223: 568 lines to Dec 9 08:32:13
    (sample 774,610), all with 0x0884 = 0x000004D5 and 0x0E08 =
    0x0390282A, 0x06B8 = 0, 0x0522 = 0; 22-26 lines an hour; 0x001D =
    0x31 in 567 lines and 0x21 in one (below). 0x0884 and 0x0E08
    unchanged in 86,387 further one-second samples (573,245 since Dec 2
    17:14:45).
  - modeag.log since Dec 8 08:31:54: 135 lines to Dec 9 08:32:09;
    MODE_AG = 0x0740B, link Connected and ch=11 in all; 0 change lines.
  - Readbacks of the night (fetched 08:32, Dec 8 22:30 to Dec 9 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 428,565 control
    transactions; 4,289 config() calls, 35 with the H2C code inside;
    **0 wrong reads**; 4 RF readbacks differing in the channel only
    (lost lines); 2 reads of 0x0824 after a cut HSPI sequence; 1,371
    transfers longer than 2 ms (callback line lost: not judged). No NOTE
    or EVENT line. The long test: six nights of 10.0 h, 25,596 channel
    changes, 0 wrong reads, and 225 load-minutes on Dec 2.
- **0x001D read 0x21 in one watcher line, Dec 8 10:05:36** (observed
  with `check3.py markers`; what the register reflects is not known;
  not reviewed): 0x31 in the line 123 s before (10:03:33) and in the
  line 36 s after (10:06:12), and in the other 565 lines since Dec 8
  08:32; so it has read 0x31 since Dec 7 13:06:52 except for this line.
  How many seconds it read 0x21 between the two neighbouring lines is
  not in the log (the watcher writes a line only when a register
  changes from the last written line; at most 159 s). Since Dec 3 20:23
  the register has left the value it held six times: 0x21 -> 0x31 five
  times and 0x31 -> 0x21 once, for this line. Three-hourly dumps (bytes
  14 and 15 of the line `0010:`): 0x1D = 0x31 in the dumps of Dec 8
  09:27 (38 min before the line) and 12:27, and by the counts of the 19
  dumps of Dec 7 to Dec 9 in all 14 dumps of Dec 7 15:27 to Dec 9 06:27.
  **Byte 0x1E (unnamed in rtl8xxxu_regs.h) reads 0x3E again since the
  dump of Dec 8 12:27**: 0xCE in the eight dumps of Dec 7 12:27 to Dec
  8 09:27, 0x3E in the 33 dumps before Dec 7 12:27 and in the seven
  dumps of Dec 8 12:27 to Dec 9 06:27. So both bytes changed inside the
  same three-hour window (the dumps of 09:27 and 12:27); the watcher
  does not read 0x1E, so when it changed is not known. Hypothesis only
  that the two have to do with each other. Rates 8.4-9.0/s and signal
  -48/-44 dBm in the six health samples around the line (10:04:08 to
  10:06:38); no episode by either rule; the link stayed up.
- **Beacon rate** (`ratewindows.py`; observed; cause not known; not
  reviewed): per hour 8.5 in the hours from 08:00 and 09:00 on Dec 8,
  8.9 from 10:00, 8.8 from 11:00, 8.7 from 12:00 to 19:59, 8.6 from
  20:00 to 21:59, 8.7-8.8 from 22:00 to 07:59, 8.6 in the hour from
  08:00 on Dec 9 (75 samples). Equal clock windows of 19.5 h (n=2,342
  each): Dec 8 13:06 to Dec 9 08:37 median 8.7, p10 8.4, min 7.0, 27
  samples below 8.0 and 7 below 7.5; the window before 8.6, 8.2, 6.9,
  70 and 16; two before 8.9, 8.6, 4.0, 43 and 26. So fewer mild samples
  than the day before, and the median between that day's 8.6 and the
  8.9-9.0 of Dec 6 and before. Signal: -48/-44 dBm from 10:00 to 12:59,
  -40/-36 from 13:00 to 21:59, -34/-36 from 22:00 through the night,
  -40 for most of the hour from 08:00 on Dec 8.
- **Episodes by the fixed rules** (`erarule.py`; not reviewed): era E4
  (Dec 3 20:23 to Dec 9 08:37, 15,867 healthy samples, 5.51 days): rule
  L 8 episodes of two or more samples and 7 of three or more; rule A 8
  and 6; the lists are those of Dec 8 (none new). Era E1: none by either
  rule. The 8-hourly clients: no new episode, so nothing was compared.
- **No push**: no wrong read, no wedge, no broken service.
- Mistakes: about 57 tool calls for a short check (20-30 were the aim;
  cap 60); the one 0x21 line and the dumps took four calls to read
  right, and one Edit of STATE.md did not match (a dropped word at the
  start of the passage). Two commands were refused by the permission mode (one chain of
  mkdir, cp, sed and greps; `cp -r dir/. dir/` alone), and one with
  `git -C` (known): so only pihealth.sh was written into today's
  `scripts/` and the other helpers ran from the Dec 8 and Dec 6
  directories. check3.py modeag takes the time with a "T" (first call
  failed). A grep over 19 dumps with the file names cut off was read in
  the wrong order and gave values that contradicted the journal of Dec
  8; with the name in every line the values agree with it: have every
  line of such a listing carry its own label. The fetch and the health
  snapshot were first named 0840 and 0845; the Pi's journal says 08:32:38
  for the fetch and the snapshot 08:39:12 (files renamed).
- Evidence: `~/wedge-captures/20261209-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:43:27 (from the Pi): associated on channel 11,
  8.2-8.5 beacons/s, pings through wlan0 4/4, smartlights HTTP 200,
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83,
  0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 =
  0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-8;
  services and timers as at 08:39; nothing was changed on the Pi after.
- Next: STATE "Next run".

## 2026-12-10 08:44 — daily run (GLM 5.4), soak mode: short check
- Reason daily. No inbox item since the router's event log (the newest
  files in the inboxes are of Dec 6, both read). Nothing was changed on
  the Pi: no write, no reload, no tool, no unit, no package (dpkg.log
  and apt history on the Pi are 0 bytes).
- Pi at 08:39:23: up 26 days 18 h; system "running"; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch and wifi-modeag-log active
  (since Nov 29, Nov 13, Nov 13, Nov 30 and Dec 1); the timers
  wifi-watchdog, usbmon-rotate and wifi-regdump waiting; no failed
  unit, no wedge-* unit; eth0 up; the driver file is the control build
  (sha256 08be3112…); no journal entry of priority warning or higher
  since Dec 9 08:30; wifi-regwrite.log unchanged since Dec 6 13:12:57.
  183 h without a wedge, a reload or a disconnect.
- Link since the last daily check (Dec 9 08:30), from the Pi's own logs:
  - journal (6,200 lines to Dec 10 08:37): 0 disconnect, 0
    CTRL-EVENT-BEACON-LOSS, 0 rtl8xxxu line, 0 kernel line, 25 group
    rekeying, 0 NetworkManager line. Watchdog: 1,130 runs, unit lines
    only; usbmon-rotate 97 runs, unit lines only. Other units started:
    apt-daily twice; apt-daily-upgrade, dpkg-db-backup, logrotate, man-db
    and systemd-tmpfiles-clean once each. The two lines with "failed"
    are the sudo lines of the agent's own tar commands.
  - health.log: Dec 9 by day (n=1,680) and the night of Dec 9-10
    (n=1,200): none missing, none without association, none with a tx
    failure. beacon/s median 8.8 by day (p10 8.3, min 6.3) and 8.9 in
    the night (p10 8.6, min 7.2), against 8.7 and 8.7 the day before and
    8.9 and 9.0 on Dec 6. One sample below -70 dBm by day (-106 at
    10:53:39, 8.6 beacons/s); none at night. The beacon-loss counter
    stayed at 11. 42 runs of samples below 8.0/s since Dec 9 08:30: 38
    of one sample, three of two, one of eleven (33 by day, 9 at night);
    lowest 6.3/s.
  - markers.log since sample 774,610: 566 lines to Dec 10 08:32:31
    (sample 860,998), all with 0x0884 = 0x000004D5 and 0x0E08 =
    0x0390282A, 0x06B8 = 0, 0x0522 = 0 and 0x001D = 0x31; 22-24 lines an
    hour. 0x0884 and 0x0E08 unchanged in 86,388 further one-second
    samples (659,633 since Dec 2 17:14:45).
  - modeag.log since Dec 9 08:32:09: 136 lines to Dec 10 08:32:41;
    MODE_AG = 0x0740B, link Connected and ch=11 in all; 0 lines with a
    changed value.
  - Readbacks of the night (fetched 08:31, Dec 9 22:30 to Dec 10 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 428,440 control
    transactions; 4,324 config() calls, 37 with the H2C code inside;
    **0 wrong reads**; 4 RF readbacks differing in the channel only
    (lost lines); 1 read of 0x0824 after a cut HSPI sequence; 1,485
    transfers longer than 2 ms (callback line lost: not judged). No NOTE
    or EVENT line. The file spans are not all 75 min (.7 68.5 min, .6
    81.3 min; the unit's description is "if over 20M"; not looked into).
    The long test: seven nights of 10.0 h, 29,920 channel changes, 0
    wrong reads, and 225 load-minutes on Dec 2.
- **Two new episodes by rule A, none by rule L** (`erarule.py`; observed;
  cause not known; not reviewed): **Dec 9 09:01:08**, two samples at 6.3
  and 7.4 beacons/s (around them 8.6, 8.5, 8.3, 8.2), signal -40/-34
  dBm, health.log's rxdrop counter up by 6 (4,151 -> 4,157) in the same
  sample; **Dec 9 21:08:09**, five samples below 7.5/s (7.4, 7.4, 7.2,
  7.1, 7.4) inside a run of eleven samples below 8.0/s (21:08:09 to
  21:13:39, 7.1-7.9; one sample at 8.3 between), signal -40/-36 dBm.
  Through both: associated in every sample, 0 beacon loss (the counter
  stayed at 11), 0 disconnect, no reload, no wrong read, 0x0884, 0x0E08,
  0x001D and bits 12-19 of RF 0x18 unchanged. Both lie outside the
  night's capture (22:30 to 08:30), so no capture file holds them. Era
  E4 (Dec 3 20:23 to Dec 10 08:35, 18,744 healthy samples, 6.51 days):
  rule L 92 low samples, 8 episodes of two or more samples, 7 of three
  or more (none new); rule A 127 samples below 7.5/s, 10 and 7 (the two
  above are new). Era E1: none by either rule. The 8-hourly clients
  (Next run 2a): no for both - the first began about 43 min after client
  B's slot of Dec 9 (about 08:18) and 4.5 h after client A's (about
  04:32), the second about 35 min after client A's (about 20:33). No
  second "yes", so nothing is asked.
- **0x001D and 0x1E**: 0x001D = 0x31 in all 566 watcher lines since
  Dec 9 08:37:12 (no line with 0x21 since Dec 8 10:05:36); byte 0x1E
  (unnamed) 0x3E in the line `0010:` of the eight dumps of Dec 9 09:27
  to Dec 10 06:27 (15 dumps with 0x3E since Dec 8 12:27; 0xCE in the
  eight before).
- **Beacon rate** (`ratewindows.py`; observed; cause not known): per
  hour 8.5 in the hours from 08:00 and 09:00 on Dec 9, 8.6 from 10:00,
  8.8-9.0 from 11:00 to 19:59, 8.5 from 20:00 and 21:00, 8.8 from 22:00
  to 23:59, 8.8-9.0 from 00:00 to 07:59, 8.9 in the hour from 08:00 on
  Dec 10. Equal clock windows of 19.5 h: Dec 9 13:06 to Dec 10 08:37
  median 8.9, p10 8.5, min 7.0, 41 samples below 8.0 and 11 below 7.5
  (n=2,340: the fetch at 08:31 holds the samples to 08:35:39); the
  window before 8.7, 8.4, 7.0, 27 and 7; two before 8.6, 8.2, 6.9, 70
  and 16. So the median is back at the 8.9 of Dec 6 and before, with
  more samples below 8.0/s than the day before (the episode of 21:08
  lies inside the window).
- **No push**: no wrong read, no wedge, no broken service. No review
  (nothing is claimed).
- Mistakes: about 52 tool calls for a short check (20-30 were the aim;
  cap 60). No command was refused by the permission mode; two Edits of
  STATE.md did not match (the old string began in the middle of a
  line). The first
  version of the README called the hours from 11:00 to 19:59 "8.9-9.0"
  (one of them is 8.8) and left out the one normal sample inside the
  evening run; corrected before the commit. Not looked into: why the
  capture files .7 and .6 span 68.5 and 81.3 min; the sample at -106
  dBm; the eight avahi-daemon lines of the journal.
- Evidence: `~/wedge-captures/20261210-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:41:55 (from the Pi): associated on channel 11,
  8.2-9.0 beacons/s, pings through wlan0 4/4, smartlights HTTP 200,
  0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83,
  0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 =
  0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-9;
  services and timers as at 08:39; nothing was changed on the Pi after.
- Next: STATE "Next run".

## 2026-12-11, daily run (GLM 5.4), soak mode: short check (08:30 to 09:01)
- Reason daily. No inbox item since the router's event log of Dec 6 (the newest
  files in the inboxes are of Dec 6, both read). Nothing was changed on the
  Pi: no write, no reload, no tool, no unit, no package (dpkg.log and apt
  history on the Pi are 0 bytes).
- Pi at 08:38:42: up 27 days 18 h; system "running"; wifi-calmond, usbmon-wifi,
  smartlights, wifi-regwatch and wifi-modeag-log active (since Nov 29, Nov 13,
  Nov 13, Nov 30 and Dec 1); the timers wifi-watchdog, usbmon-rotate and
  wifi-regdump waiting; no failed unit, no wedge-* unit; eth0 up; the driver
  file is the control build (sha256 08be3112...); no journal entry of priority
  warning or higher since Dec 10 08:30; wifi-regwrite.log unchanged since Dec 6
  13:12:57. 207 h 55 min without a wedge, a reload or a disconnect.
- Link since the last daily check (Dec 10 08:30), from the Pi's own logs:
  - journal (6,344 lines to Dec 11 08:38): 0 disconnect, 0
    CTRL-EVENT-BEACON-LOSS, 0 rtl8xxxu line, 0 kernel line, 25 group
    rekeying, 0 NetworkManager state change. Watchdog: 1,134 runs, unit lines
    only (all 3,402 of its lines are from systemd); usbmon-rotate 97 runs,
    unit lines only. Other units started: apt-daily once; apt-daily-upgrade,
    dpkg-db-backup, logrotate, man-db and systemd-tmpfiles-clean once each.
  - health.log: Dec 10 by day (n=1,680) and the night of Dec 10-11 (n=1,200):
    none missing, none without association, none with a tx failure. beacon/s
    median 9.0 by day (p10 8.6, min 6.8) and 9.0 in the night (p10 8.7, min
    7.5), against 8.8 and 8.9 the day before. One sample below -70 dBm at
    night (-96 at 07:01:10, 8.3 beacons/s). The beacon-loss counter stayed at
    11. 17 runs of samples below 8.0/s since Dec 10 08:30: 16 of one sample,
    one of two (12:03:40 and 12:04:10, 7.7 and 7.2); 11 by day, 5 at night, 1
    on Dec 11; lowest 6.8/s (12:57:10).
  - markers.log since sample 860,998: 566 lines to Dec 11 08:32:49 (sample
    947,387), all with 0x0884 = 0x000004D5 and 0x0E08 = 0x0390282A, 0x06B8 =
    0, 0x0522 = 0 and 0x001D = 0x31; 22-24 lines an hour. 0x0884 and 0x0E08
    unchanged in 86,389 further one-second samples (746,022 since Dec 2
    17:14:45).
  - modeag.log since Dec 10 08:32:41: 135 lines to Dec 11 08:33:03; MODE_AG =
    0x0740B, link Connected and ch=11 in all; 0 lines with a changed value.
  - Readbacks of the night (fetched 08:31, Dec 10 22:30 to Dec 11 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 428,037 control
    transactions; 4,179 config() calls, 37 with the H2C code inside; **0
    wrong reads**; 6 RF readbacks differing in the channel only (lost
    lines); 1 read of 0x0824 after a cut HSPI sequence; 1,403 transfers
    longer than 2 ms (callback line lost: not judged). No NOTE or EVENT
    line. The file spans are all 74.9-75.0 min this night (not so the night
    before; not looked into). The long test: eight nights of 10.0 h, 34,099
    channel changes, 0 wrong reads, and 225 load-minutes on Dec 2.
- **Episodes by the fixed rules** (`erarule.py`; not reviewed): era E4 (Dec 3
  20:23 to Dec 11 08:35, 21,625 healthy samples, 7.51 days): rule L 96 low
  samples, 8 episodes of two or more samples, 7 of three or more; rule A 131
  samples below 7.5/s, 10 and 7; the lists are those of Dec 10, none new by
  either rule. Era E1: none. The 8-hourly clients: no new episode, so nothing
  was compared.
- **0x001D and 0x1E**: 0x001D = 0x31 in all 566 watcher lines (no line with
  0x21 since Dec 8 10:05:36); byte 0x1E (unnamed) 0x3E in the line `0010:` of
  the eight dumps of Dec 10 09:27 to Dec 11 06:27 (23 dumps with 0x3E since
  Dec 8 12:27).
- **The single low samples lie on a grid (one review; cause not known).**
  Found while reading the list of the 17 runs.
  - (a) Gaps (review: claims 1 and 2 hold). Between the start times of the 17
    runs since Dec 10 08:30 there are 16 gaps: 56.0 min five times, 86.5 min
    three times and 142.5 min five times; 89.0, 53.5 and 24.5 min once each.
    On Dec 9 (42 runs, 41 gaps): 56.0 min seven times and 86.5 min five times.
    The reviewer adds: 142.5 = 56 + 86.5 and 89.0 + 53.5 = 142.5, so most run
    starts lie on one grid made of those two intervals, and the grid carries
    over from one day to the next (07:16:09 on Dec 10 + 86.5 min = 08:42:39,
    1 s before Dec 10's first run at 08:42:40).
  - (b) Claim 3 (review: holds that it is not random; the cause cannot be
    told). Something periodic or scheduled lines up with the low samples;
    whether the source is the link, the AP or the Pi itself cannot be
    concluded. The detector rule applies.
  - (c) The reviewer's reading of the same rows (not tested): in 13 of the 17
    runs the sample after the low one is high (9.6-10.4 beacons/s) and the
    shortfall and the surplus roughly cancel (about 45 beacons missing, about
    42 extra), which fits beacons counted late better than beacons lost. Four
    runs are not compensated (08:42:40, 12:03:40-12:04:10, 12:57:10,
    08:21:40).
  - (d) My fourth claim, "the packet rate did not fall with the beacon rate"
    (rxpkt/s 23.3-29.2 in the 18 low samples, 25.4-31.4 in the 68
    neighbouring samples): the reviewer finds the numbers right and the claim
    **cannot tell** (means about 27.6 against 28.3; whether mac80211's "rx
    packets" counts beacons could not be checked). Not used as a finding.
  - (e) After the review, from the capture (observed, n=5; **not reviewed**):
    the night's capture holds 106 scan minutes in 600 (26-27 reads of 0x0800
    and 1,021-1,077 register writes in one minute; one every five minutes,
    about one missing an hour; the "scan every five minutes" of Dec 6). All
    five low samples inside the capture (00:49:40, 01:45:40, 03:12:10,
    05:34:40, 07:57:10) lie in such a minute (observed, n=5, not reviewed;
    probability removed per Dec 13 audit). The other 101
    scan minutes hold no sample below 8.0/s. At 01:45 the channel changes ran
    from 01:45:32 to 01:45:37 (capture time) and the logger's read of 0x01C4
    falls in the last of these seconds; 347 bulk IN callbacks and 96.1 KiB in
    that ten-second step against 203-268 and 56.0-92.6 in the three steps
    before. Whether these five scans cost more than the other 101, or
    something on the grid coincides with a scan, is open.
  - Next: BACKLOG 13 (g). The reviewer's controls: the time after the station
    read returns; a second sampler at another period; the Pi's scheduled jobs
    against the grid; an independent sniffer.
- **Beacon rate** (`ratewindows.py`; observed; cause not known): per hour 8.9
  in the hours from 08:00, 09:00, 10:00, 12:00, 14:00, 20:00 and 21:00 on
  Dec 10, 9.0 in every other hour to Dec 11 08:00. Equal clock windows of
  19.5 h: Dec 10 13:06 to Dec 11 08:37 median 9.0, p10 8.7, min 7.3, 12
  samples below 8.0 and 2 below 7.5 (n=2,341: the fetch holds the samples to
  08:36:11); the window before 8.9, 8.5, 7.0, 41 and 11; two before 8.7, 8.4,
  7.0, 27 and 7.
- **No push**: no wrong read, no wedge, no broken service.
- Review: one ask-opus on four claims about the low samples (verdicts in (a)
  to (d); saved as review-20261211-084719.md).
- Mistakes: about 50 tool calls for a short check (20-30 were the aim; cap
  60): the follow-up of the low samples took 14 calls after the two that a
  short check allows. One command was refused by the permission mode (python
  in a heredoc reading health.log); the same rows came with a grep over the
  tail of the file. The first README left the hour from 12:00 (median 8.9)
  out of the list; corrected before the commit. Not looked into: what
  schedules the scans and what the grid is; the surplus after a low sample;
  whether the ordinary scan windows are the 8.6-8.8 samples; the sample at
  -96 dBm; the eight avahi-daemon lines.
- Evidence: `~/wedge-captures/20261211-0830-daily/` (README.txt is the
  index).
- End-of-run check 08:46:53 (from the Pi): associated on channel 11, 8.9-9.2
  beacons/s, pings through wlan0 4/4, smartlights HTTP 200, 0x0884 =
  0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00 04 83, 0x0900 = 0,
  0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 = 0x80390004, RF 0x18 =
  0x0740B (two passes agree), as on Dec 4-10; services and timers as at
  08:38; nothing was changed on the Pi after.
- Next: STATE "Next run".

## 2026-12-12, daily run (08:30; soak mode, short check)
- **Summary:** nothing changed on the Pi (no write, no reload, no tool, no
  unit). **231 h 48 min without a wedge, a reload or a disconnect** at the
  end-of-run check (08:40:04). **0 wrong reads** in 10.0 h of night capture
  (4,192 channel changes; 38,291 across nine nights); 0x0884, 0x0E08 and bits
  12-19 of RF 0x18 unchanged; **no new episode by rule A or rule L**. 0x001D
  = 0x31 in every watcher line and byte 0x1E = 0x3E in all eight dumps. The
  20 single low samples continue the 56.0/86.5/142.5-min grid noted on Dec 11
  (not followed up). No review (nothing new claimed); no push.
- **Pi and link since Dec 11 08:30 (observed):**
  - Pi at 08:38:31: up 28 days 18 h, system "running", no failed unit, no
    wedge-* unit or timer; wifi-calmond, usbmon-wifi, smartlights,
    wifi-regwatch and wifi-modeag-log active; the three timers waiting; eth0
    up; driver file sha256 08be3112... (control build); link on channel 11,
    -36 dBm; no journal entry of priority warning or higher; wifi-regwrite.log
    unchanged since Dec 6 13:12:57; dpkg.log and apt history 0 bytes. Units
    started other than the 30 ssh/user sessions: apt-daily x3;
    apt-daily-upgrade, dpkg-db-backup, logrotate and systemd-tmpfiles-clean
    once each.
  - Journal (Dec 11 08:30:05 to Dec 12 08:39:05, 6,443 lines): 0
    CTRL-EVENT-DISCONNECTED, 0 CTRL-EVENT-BEACON-LOSS, 0 lines naming
    rtl8xxxu, 0 kernel lines, 25 group rekeying, 0 NetworkManager state
    changes, 0 other wpa_supplicant lines; watchdog 1,139 starts (all 3,417
    lines from systemd); usbmon-rotate 97 starts; eight regdump dumps (Dec 11
    09:27 to Dec 12 06:27).
  - health.log (44,154 samples to Dec 12 08:36:11): Dec 11 day (08:30-22:30,
    n=1,680) 0 missing/noassoc/txfail/sig<-70, median 9.0, p10 8.6, min 7.4,
    max 10.2, sig -40..-24 dBm; Dec 11-12 night (22:30-08:30, n=1,200) 0
    missing/noassoc/txfail, 1 below -70 dBm (-108 dBm at Dec 11 23:35:41,
    9.0 beacons/s), median 9.0, p10 8.7, min 7.4, max 10.3, sig -108..-24
    dBm; Dec 12 morning (08:30-08:36, n=13) median 8.9, min 7.8. Beacon-loss
    counter stayed at 11 (last change Dec 6 23:05:36). 20 runs below 8.0/s
    since Dec 11 08:30, all single samples (12 by day, 7 at night, 1 at
    08:32:41); three below 7.5/s (all 7.4/s: Dec 11 16:00:41, 19:51:11,
    Dec 12 02:26:41).
  - markers.log since sample 947,387: 565 lines (Dec 11 08:37:49 to Dec 12
    08:33:02, samples 947,685 to 1,033,770), all with 0x0884 = 0x000004D5,
    0x0E08 = 0x0390282A, 0x06B8 = 0, 0x0522 = 0 and 0x001D = 0x31; 0x0608 =
    7000600E x283 and 700060CE x282; 22-24 lines per full hour. 0x0884 and
    0x0E08 unchanged in 86,383 further one-second samples (832,405 since
    Dec 2 17:14:45).
  - modeag.log since Dec 11 08:33:03: 136 lines (08:39:12 to Dec 12 08:33:24);
    bits 12-19 of RF 0x18 (cap) = 0x07, link Connected and bw=1 in all; 0
    lines with a changed cap value. MODE_AG = 0x0740B (ch=11) x129 and
    0x0740D (ch=13) x7 (01:00:13 post-rotation line through 02:15:11 rotation;
    inferred from the logger code to be triggered by a scan channel write, not
    checked in the capture; association stayed on ch 11).
  - Readbacks of the night (fetched 08:31:50, Dec 11 22:30 to Dec 12 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 427,781 control
    transactions; 4,192 config() calls, 29 with the H2C code inside; **0
    wrong reads**; 4 RF readbacks differing in the channel only (lost lines);
    2 reads of 0x0824 after a cut HSPI sequence; 1,327 transfers >2 ms
    (callback line lost: not judged); 10 callbacks and 12 submits lost; 471
    overlapping control transfers. No NOTE or EVENT line. File spans all
    74.9-75.0 min (599.4 min). Long test: nine nights of 10.0 h, 38,291
    channel changes, 0 wrong reads, and 225 load-minutes on Dec 2.
- **Episodes by the fixed rules** (`erarule.py`; not reviewed): era E4 (Dec 3
  20:23 to Dec 12 08:36, 24,505 healthy samples, 8.51 days): rule L 98 low
  samples, 8 episodes >=2, 7 >=3; rule A 134 samples <7.5/s, 10 >=2, 7 >=3;
  median 8.9; none new by either rule. Era E1: none. No new episode, so
  nothing compared against the 8-hourly clients.
- **0x001D and 0x1E**: 0x001D = 0x31 in all 565 watcher lines (no 0x21 line
  since Dec 8 10:05:36); byte 0x1E = 0x3E in line `0010:` of all eight dumps
  of Dec 11 09:27 to Dec 12 06:27 (31 dumps with 0x3E since Dec 8 12:27).
- **Single low samples (observed; not followed up)**: between the 20 single
  low samples since Dec 11 08:30 (19 consecutive gaps), raw counts: 56.0 min
  six times, 86.5 min six times, 142.5 min three times, plus 1.5, 6.0, 48.5 and
  81.0 min (3 of 19 gaps off the grid; no summing or substitution; revised per
  Dec 13 audit). First low sample (08:53:11) lies 56.0 min after Dec 11
  07:57:10. Left for Dec 16 (BACKLOG 13 g).
- **Beacon rate** (`ratewindows.py`; observed; cause not known): per hour
  median 8.8 in 19:00 on Dec 11; 8.9 in 20:00, 21:00, 23:00 on Dec 11 and
  00:00, 01:00 on Dec 12; 9.1 in 11:00 on Dec 11; 9.0 in every other hour to
  Dec 12 08:00 (73 samples in the last); p10 8.4-8.8. Equal 19.5 h window
  Dec 11 13:06 to Dec 12 08:37: median 9.0, p10 8.6, min 7.4, max 10.3, 16
  samples <8.0 and 3 <7.5 (n=2,341; samples to 08:36:11; `<8.0/s` counts
  possibly a logger timing artifact, not tested), against 9.0, 8.7,
  7.3, 12 and 2 the day before (n=2,342) and 8.9, 8.5, 7.0, 41 and 11 two
  days before (n=2,342).
- **Inbox / review / push**: no request open in `WAITING.md` (a Dec 11 router
  log sits in the Claude web chat assets folder, not requested and not opened
  in this soak check). No review (nothing new claimed). No push (no wrong
  read, no wedge, no broken service). No command refused; about 42 tool
  calls.
- Evidence: `~/wedge-captures/20261212-0830-daily/` (README.txt is the index).
- End-of-run check 08:40:04 (from the Pi): associated on channel 11, last
  four samples 7.9, 9.5, 8.9, 8.8 beacons/s, pings through wlan0 4/4,
  smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 =
  bytes 00 00 04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0,
  0x0824 = 0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-11;
  services and timers as at 08:38; nothing changed on the Pi.
- Next: STATE "Next run".

## 2026-12-13, daily run (08:30; soak mode, short check)
- **Summary:** nothing changed on the Pi (no write, no reload, no tool, no
  unit). **255 h 54 min without a wedge, a reload or a disconnect** at the
  end-of-run check (08:46:26). **0 wrong reads** in 10.0 h of night capture
  (4,246 channel changes; 42,537 across ten nights); 0x0884, 0x0E08 and bits
  12-19 of RF 0x18 unchanged; **no new episode by rule A or rule L**. 0x001D
  = 0x31 in every watcher line and byte 0x1E = 0x3E in all eight dumps.
  `health.log` rotated on the Pi at Dec 12 09:46 (`health.log.1` + `health.log`).
  No review (nothing new claimed); no push.
- **Pi and link since Dec 12 08:30 (observed):**
  - Pi at 08:41:24: up 29 days 18 h, system "running", no failed unit, no
    wedge-* unit or timer; wifi-calmond, usbmon-wifi, smartlights,
    wifi-regwatch and wifi-modeag-log active; the three timers waiting; eth0
    up; driver file sha256 08be3112... (control build); link on channel 11,
    -40 dBm; no journal entry of priority warning or higher; wifi-regwrite.log
    unchanged since Dec 6 13:12:57; dpkg.log and apt history 0 bytes. Units
    started other than the 29 ssh/user sessions: apt-daily, apt-daily-upgrade,
    dpkg-db-backup, e2scrub_all, logrotate, man-db, NetworkManager-dispatcher
    and systemd-tmpfiles-clean once each.
  - Journal (Dec 12 08:30:04 to Dec 13 08:41:30, 6,360 lines): 0
    CTRL-EVENT-DISCONNECTED, 0 CTRL-EVENT-BEACON-LOSS, 0 lines naming
    rtl8xxxu, 0 kernel lines, 25 group rekeying, 1 NetworkManager state change
    (routine dhcp4 new lease on wlan0 at Dec 13 05:14:53), 0 other
    wpa_supplicant lines; watchdog 1,134 starts (all 3,402 lines from
    systemd); usbmon-rotate 97 starts; eight regdump dumps (Dec 12 09:27 to
    Dec 13 06:27).
  - health.log (`health.log.1` + `health.log`, 47,039 samples to Dec 13
    08:38:42): Dec 12 day (08:30-22:30, n=1,680) 0 missing/noassoc/txfail, 1
    below -70 dBm (-100 dBm at Dec 12 10:59:12, 9.0 beacons/s), median 8.9,
    p10 8.6, min 7.3, max 10.1, sig -100..-25 dBm; Dec 12-13 night
    (22:30-08:30, n=1,200) 0 missing/noassoc/txfail/sig<-70, median 8.9, p10
    8.6, min 6.7, max 10.2, sig -40..-26 dBm; Dec 13 morning (08:30-08:38,
    n=18) median 9.0, min 8.5. Beacon-loss counter stayed at 11 (last change
    Dec 6 23:05:36). 31 runs below 8.0/s since Dec 12 08:30: 28 single samples
    and three multi-sample runs (Dec 13 01:10:42..01:11:12 n=2 7.6..7.7; Dec
    13 01:13:42..01:15:42 n=5 7.7, 7.6, 7.9, 7.9, 6.7; Dec 13
    05:15:42..05:16:12 n=2 7.6..7.8).
  - markers.log since sample 1,033,770: 567 lines (Dec 12 08:33:08 to Dec 13
    08:33:24, samples 1,033,776 to 1,120,163), all with 0x0884 = 0x000004D5,
    0x0E08 = 0x0390282A, 0x06B8 = 0, 0x0522 = 0 and 0x001D = 0x31; 0x0608 =
    700060CE x284 and 7000600E x283; 22-24 lines per full hour. 0x0884 and
    0x0E08 unchanged in 86,393 further one-second samples (918,798 since Dec 2
    17:14:45).
  - modeag.log since Dec 12 08:33:24: 136 lines (08:42:27 to Dec 13 08:33:19);
    bits 12-19 of RF 0x18 (cap) = 0x07, MODE_AG = 0x0740B (ch=11), link
    Connected and bw=1 in all; 0 lines with a changed cap value.
  - Readbacks of the night (fetched 08:34:12, Dec 12 22:30 to Dec 13 08:30,
    10.0 h). `tools/readbacks.py --carry` (.8 to .1): 428,226 control
    transactions; 4,246 config() calls, 32 with the H2C code inside; **0
    wrong reads**; 6 RF readbacks differing in the channel only (lost lines);
    2 reads of 0x0824 after a cut HSPI sequence; 1,277 transfers >2 ms
    (callback line lost: not judged); 5 callbacks and 4 submits lost; 10,581
    overlapping control transfers (10,180 in .3; not looked into). No NOTE or
    EVENT line. File spans all 74.9-75.0 min (599.4 min). Long test: ten
    nights of 10.0 h, 42,537 channel changes, 0 wrong reads, and 225
    load-minutes on Dec 2.
- **Episodes by the fixed rules** (`erarule.py`; not reviewed): era E4 (Dec 3
  20:23 to Dec 13 08:38, 27,390 healthy samples, 9.51 days): rule L 101 low
  samples, 8 episodes >=2, 7 >=3; rule A 138 samples <7.5/s, 10 >=2, 7 >=3;
  median 8.9; none new by either rule. Era E1: none. No new episode, so
  nothing compared against the 8-hourly clients.
- **0x001D and 0x1E**: 0x001D = 0x31 in all 567 watcher lines (no 0x21 line
  since Dec 8 10:05:36); byte 0x1E = 0x3E in line `0010:` of all eight dumps
  of Dec 12 09:27 to Dec 13 06:27 (39 dumps with 0x3E since Dec 8 12:27).
- **Beacon rate** (`ratewindows.py`; observed; cause not known): per hour
  median 8.8 in 13:00, 16:00-18:00, 21:00, 23:00 on Dec 12 and 00:00-01:00 on
  Dec 13; 8.9 in 08:00-09:00, 14:00-15:00, 19:00-20:00, 22:00 on Dec 12 and
  02:00 on Dec 13; 9.1 in 03:00 on Dec 13; 9.0 in every other hour to Dec 13
  08:00 (78 samples in the last); p10 8.3-8.8. Equal 19.5 h window Dec 12
  13:06 to Dec 13 08:37: median 8.9, p10 8.5, min 6.7, max 10.2, 32 samples
  <8.0 and 3 <7.5 (n=2,342; `<8.0/s` counts possibly a logger timing artifact,
  not tested), against 9.0, 8.6, 7.4, 16 and 3 the day before
  (n=2,342).
- **Inbox / review / push**: no request open in `WAITING.md`. No review
  (nothing new claimed). No push (no wrong read, no wedge, no broken
  service). One command refused (shell variable in a help call); ~22 tool
  calls.
- Evidence: `~/wedge-captures/20261213-0830-daily/` (README.txt is the index).
- End-of-run check 08:46:26 (from the Pi): associated on channel 11, last
  four samples 9.0, 8.8, 8.8, 9.1 beacons/s, pings through wlan0 4/4,
  smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 =
  bytes 00 00 04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0,
  0x0824 = 0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-12;
  services and timers as at 08:41; nothing changed on the Pi.
- Next: STATE "Next run".

## 2026-12-14, daily run (08:30; soak mode, short check)
- Reason daily. No new inbox item. Nothing was changed on the Pi: no write,
  no reload, no tool, no unit.
- **Dec 13 weekly audit (`agent/audits/2026-12-13.md`) fixes applied**:
  1. Replaced the ESP32 MAC fragment in `STATE.md` with the pseudonym
     "sniffer board S1".
  2. Removed the unreviewed `(106/600)^5` ("1 in 5,800") probability from
     `JOURNAL.md` (Dec 11 §(e)), keeping only "observed, n=5, not reviewed".
  3. Rewrote Dec 12's single-low-sample gaps in `JOURNAL.md` and `STATE.md`
     as raw counts plus "3 of 19 gaps off the grid" with no summing or
     substitution, added the reviewer's caveat ("possibly a logger timing
     artifact, not tested") to `<8.0/s` counts, and added the grid to the
     Dec 16 `ask-opus` brief in `STATE.md`.
  4. Relabeled the Dec 8 "overlapping control transfers are missing callback
     lines" claim in `JOURNAL.md` and `BACKLOG.md` as "inferred from one file
     (n=1), not checked in other files, not reviewed", and added Dec 13's
     file `.3` spike (10,180 overlaps; covers 05:14:53 DHCP renewal and
     05:15:42 low run) to `BACKLOG.md` for item 12.
  5. Labeled Dec 12's `ch=13` modeag explanation in `JOURNAL.md` as "inferred
     from the logger code; not checked in the capture".
  - Note: `cmp` on deployed `~/.local/lib/homebots/doorpi-agent/doorpi-check`
    against the repo copy was denied by the sandbox (path outside working
    directories) and could not be verified from this run.
- Pi at 08:35:06: up 30 days 18:00; system "running"; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch and wifi-modeag-log active; the
  timers wifi-watchdog, usbmon-rotate and wifi-regdump waiting; no failed
  unit, no wedge-* unit; driver file the control build (sha256 `08be3112...`);
  no journal entry of priority warning or higher since Dec 13 08:30;
  `dpkg.log` and `apt/history.log` 0 bytes; `wifi-regwrite.log` unchanged
  since Dec 6 13:12:57. **279 h 43 min without a wedge, a reload or a
  disconnect.**
- Link since Dec 13 08:30, from the Pi's own logs:
  - Journal (Dec 13 08:30:05 to Dec 14 08:33:49, 6,254 lines): 0
    CTRL-EVENT-DISCONNECTED, 0 CTRL-EVENT-BEACON-LOSS, 0 lines naming
    rtl8xxxu, 0 kernel lines, 24 group rekeying, 0 NetworkManager state
    changes, 0 other wpa_supplicant lines; watchdog 3,381 lines (all from
    systemd).
  - health.log (`health.log.1` + `health.log`, 49,909 samples to Dec 14
    08:33:43): Dec 13 day (08:30-22:30, n=1,680) 0 missing/noassoc/txfail/sig<-70,
    median 8.9, p10 8.5, min 7.4, max 10.3, sig -44..-28 dBm; Dec 13-14 night
    (22:30-08:30, n=1,200) 0 missing/noassoc/txfail/sig<-70, median 8.9, p10
    8.6, min 7.3, max 10.0, sig -46..-25 dBm; Dec 14 morning (08:30-08:33,
    n=8) median 9.1, min 8.2. Beacon-loss counter stayed at 11 (last change
    Dec 6 23:05:36). 27 runs below 8.0/s since Dec 13 08:30 (possibly a
    logger timing artifact, not tested): 26 single samples and one 3-sample
    run (Dec 13 21:18:13..21:19:13, 7.6-7.8/s).
  - markers.log since sample 1,120,163: 566 lines (Dec 13 08:38:25 to Dec 14
    08:33:41, samples 1,120,462 to 1,206,550), all with 0x0884 = 0x000004D5,
    0x0E08 = 0x0390282A, 0x06B8 = 0, 0x0522 = 0 and 0x001D = 0x31; 0x0608 =
    7000600E x283 and 700060CE x283; 22-24 lines per full hour. 0x0884 and
    0x0E08 unchanged in 86,387 further one-second samples (1,005,185 since
    Dec 2 17:14:45).
  - modeag.log since Dec 13 08:33:19: 134 lines (Dec 13 08:45:09 to Dec 14
    08:30:14); bits 12-19 of RF 0x18 (cap) = 0x07, link Connected and bw=1 in
    all; 0 change lines; MODE_AG = 0x0740B (ch=11) x127 and 0x07407 (ch=7) x7
    (ch=7 inferred from the logger code; not checked in the capture).
  - Readbacks of the night (Dec 13 22:30 to Dec 14 08:30, 10.0 h).
    `tools/readbacks.py --carry` (.8 to .1): 428,464 control transactions;
    4,176 config() calls, 35 with the H2C code inside; **0 wrong reads**; 3
    RF readbacks differing in the channel only (lost lines); 3 reads of
    0x0824 after a cut HSPI sequence; 1,317 transfers >2 ms (callback line
    lost: not judged); 12 callbacks and 5 submits lost; 429 overlapping
    control transfers (37-76 per file). No NOTE or EVENT line. File spans all
    74.8-75.1 min. Long test: eleven nights of 10.0 h, 46,713 channel
    changes, 0 wrong reads, and 225 load-minutes on Dec 2.
- **Episodes by the fixed rules** (`erarule.py`; not reviewed): era E4 (Dec 3
  20:23 to Dec 14 08:33, 30,260 healthy samples, 10.51 days): rule L 102 low
  samples, 8 episodes >=2, 7 >=3; rule A 142 samples <7.5/s, 10 >=2, 7 >=3;
  median 8.9; none new by either rule. Era E1: none.
- **0x001D and 0x1E**: 0x001D = 0x31 in all 566 watcher lines (no 0x21 line
  since Dec 8 10:05:36); byte 0x1E = 0x3E in line `0010:` of all eight dumps
  of Dec 13 09:27 to Dec 14 06:27 (47 dumps with 0x3E since Dec 8 12:27).
- **Beacon rate** (`ratewindows.py`; observed; cause not known): per hour
  median 8.7 in 20:00-21:00 on Dec 13; 8.8 in 15:00-16:00, 22:00-23:00 on
  Dec 13 and 00:00, 03:00 on Dec 14; 8.9 in 14:00 on Dec 13 and 01:00-02:00
  on Dec 14; 9.0 in every other hour to Dec 14 08:00 (68 samples in the
  last); p10 8.0-8.8. Equal 19.5 h window Dec 13 13:06 to Dec 14 08:37:
  median 8.9, p10 8.5, min 7.3, max 10.3, 26 samples <8.0 and 4 <7.5
  (n=2,336; `<8.0/s` counts possibly a logger timing artifact, not tested),
  against 8.9, 8.5, 6.7, 32 and 3 the day before.
- **Inbox / review / push**: no request open in `WAITING.md`. No review
  (nothing new claimed). No push (no wrong read, no wedge, no broken
  service). One command refused (`cmp` on `~/.local/lib/homebots/...`); ~18
  tool calls.
- Evidence: `~/wedge-captures/20261214-0830-daily/` (README.txt is the index).
- End-of-run check 08:34:58 (from the Pi): associated on channel 11, last
  four samples 9.1, 8.2, 8.9, 9.2 beacons/s, pings through wlan0 4/4,
  smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 =
  bytes 00 00 04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0,
  0x0824 = 0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-13;
  services and timers as at 08:35:06; nothing changed on the Pi.
- Next: STATE "Next run".

## 2026-12-15, daily run (08:30; soak mode, short check)
- Reason daily. No new inbox item. Nothing was changed on the Pi: no write,
  no reload, no tool, no unit.
- Pi at 08:34:45: up 31 days 17:59; system running; wifi-calmond,
  usbmon-wifi, smartlights, wifi-regwatch and wifi-modeag-log active; the
  timers wifi-watchdog, usbmon-rotate and wifi-regdump waiting; no failed
  unit, no wedge-* unit; driver file the control build (sha256 08be3112...);
  no journal entry of priority warning or higher since Dec 14 08:30;
  dpkg.log and apt/history.log 0 bytes; wifi-regwrite.log unchanged since
  Dec 6 13:12:57. **303 h 48 min without a wedge, a reload or a
  disconnect.**
- Link since Dec 14 08:30, from the Pi's own logs:
  - Journal (Dec 14 08:30:05 to Dec 15 08:33:40, 6,303 lines): 0
    CTRL-EVENT-DISCONNECTED, **1 CTRL-EVENT-BEACON-LOSS (Dec 15 05:30:14)**,
    1 line naming rtl8xxxu (the sudo line of the Dec 14 08:35 health
    snapshot, which quotes the module path; not a driver message), 0 kernel
    lines, 24 group rekeying, 1 NetworkManager state change (eth0 lease, Dec
    15 02:36:48), 0 other wpa_supplicant lines; watchdog 3,415 lines.
  - health.log (health.log.1 + health.log, 52,787 samples to Dec 15
    08:32:44): Dec 14 day (08:30-22:30, n=1,680) 0 missing/noassoc/txfail,
    1 sample with sig below -70, median 8.9, p10 8.5, min 7.4, max 10.5, sig
    -108..-25 dBm; Dec 14-15 night (22:30-08:30, n=1,200) 0
    missing/noassoc/txfail/sig below -70, median 8.9, p10 8.5, min 6.2, max
    10.1, sig -40..-27 dBm; Dec 15 morning (08:30-08:32, n=6) median 8.9,
    min 8.8. **Beacon-loss counter 11 to 12 at Dec 15 05:30:44** (first
    change since Dec 6 23:05:36). 22 runs below 8.0/s since Dec 14 08:30:
    21 single samples and one run of 14 (the episode below).
  - markers.log since sample 1,206,550: 566 lines (Dec 14 08:38:41 to Dec 15
    08:29:03, samples 1,206,850 to 1,292,645), all with 0x0884 = 0x000004D5,
    0x0E08 = 0x0390282A, 0x06B8 = 0, 0x0522 = 0 and 0x001D = 0x31; 0x0608 =
    7000600E x283 and 700060CE x283; 22-24 lines per full hour, except 26 in
    the hour 05 of Dec 15 (two extra lines at 05:30:50 and 05:30:55, 0x0608
    only; see the episode). 0x0884 and 0x0E08 unchanged in 86,095 further
    one-second samples (1,091,280 since Dec 2 17:14:45).
  - modeag.log since Dec 14 08:30:14: 135 lines (Dec 14 08:34:07 to Dec 15
    08:26:11); bits 12-19 of RF 0x18 (cap) = 0x07, link Connected and bw=1 in
    all; 0 change lines; MODE_AG = 0x0740B (ch=11) x135.
  - Readbacks of the night (Dec 14 22:00 to Dec 15 08:00, 10.0 h; the
    rotation times have moved since Dec 14: 22:00, 23:15, ... 08:00).
    tools/readbacks.py --carry (.8 to .1): 429,857 control transactions;
    4,316 config() calls, 22 with the H2C code inside; **0 wrong reads**; 3
    RF readbacks differing in the channel only (lost lines); 0 reads of
    0x0824 after a cut HSPI sequence; 1,469 transfers longer than 2 ms
    (callback line lost: not judged); 9 callbacks and 1 submit lost; 487
    overlapping control transfers. No NOTE or EVENT line. File spans all
    74.8-75.0 min. Long test: twelve nights of 10.0 h, 51,029 channel
    changes, 0 wrong reads, and 225 load-minutes on Dec 2.
- **One new episode by rule A and by rule L** (erarule.py; not reviewed):
  Dec 15 05:29:14, 6 samples by each rule (6.7 7.0 6.6 6.2 6.4 6.7), 14
  samples below 8.0/s from 05:29:14 to 05:36:44 (6.2-7.9 beacons/s), one
  beacon-loss count, rxdrop 9920 to 9921 at 05:31:44, signal -36/-40 dBm as
  before, txfail 0, no disconnect, no reload, 0 wrong read; 0x0884, 0x0E08,
  0x001D, byte 0x1E and RF 0x18 unchanged. Era E4 (Dec 3 20:23 to Dec 15
  08:32, 33,138 healthy samples, 11.51 days): rule L 109 low samples, 9
  episodes of two or more, 8 of three or more; rule A 152 samples below
  7.5/s, 11 and 8; era E1: none. Ninth episode by rule L and eleventh by
  rule A in era E4; the first since Dec 9 21:08:09.
  - **From the capture** (first look; the comparison with the third dip is
    left to Dec 16; commands and files in the capture README). rxloss.py,
    per second, each second counted once (out/dip-rxloss-bins.txt): 176 of
    195 beacon intervals with a delivered beacon in 05:28:20-05:28:39
    (90.3 %); 1,321 of 1,918 in 05:28:40-05:31:59 (68.9 %); 3,027 of 3,711
    in 05:32:00-05:37:39 (81.6 %); 91 of 98 in 05:37:40-05:38:29 (92.9 %).
    The range boundaries were read off the per-second list: loss from
    05:28:40 (6 of 10 delivered, then 4 of 10) to 05:37:39, with two
    stretches of little loss inside the first part (05:28:57-05:29:06,
    05:29:20-05:29:34). rxint.py: 91.1 % of 5,371 intervals in
    05:14:00-05:23:10, 77.4 % of 4,051 in 05:30:15-05:37:10, 91.3 % of
    11,719 in 05:40:00-06:00:00. One delivered beacon with an AGC report of
    -88 dBm and path_agc[0] 0x00 in file .2 (05:36:21.296), none in file
    .3. Not run: rxslot.py, rxprev.py, rxpat.py, rxforeign.py. Two limits
    of rxint.py met here: a window must not cross the TSF wrap (about
    05:23:19) and the script stops with a division by zero on a window
    without group frames. Its figure consumed but not delivered per
    interval is 1.195, 1.217 and 0.179 in the three windows; the first has
    no group frames at 1 Mbit/s, so they are not comparable.
  - What else lies at that time: the usbmon rotation (05:30:05-05:30:30,
    every 75 min) and the modeag logger lines rotated (05:30:08) and change
    (05:30:40, MODE_AG unchanged; the same pair follows every rotation) ran
    inside the dip, 85 s after the loss began in the capture. Two extra
    watcher lines at 05:30:50 and 05:30:55 (0x0608 = 7000600E, then
    700060CE; all other registers as in the regular pair of 05:30:38 and
    05:30:43). Nine hours since Dec 3 have such an extra pair (cut -d+ -f1
    markers.log, cut -c1-13, uniq -c): Dec 3 07, 12, 14; Dec 4 14; Dec 6 18,
    22; Dec 7 13; Dec 8 10; Dec 15 05. The four 0x001D excursions of the
    journals of Dec 7 and Dec 8 lie in four of these hours (Dec 6 18 and 22,
    Dec 7 13, Dec 8 10); whether their extra lines are those excursions, and
    what the other five hours hold, was not looked up. Hourly group rekeying
    at 05:35:17. No DHCP line in the journal between 05:27 and 05:38. Not
    near a slot of the two 8-hourly clients (about 04:38, 00:23 and 08:24 on
    Dec 15 by the Dec 6 anchors; extrapolated).
- **0x001D and 0x1E**: 0x001D = 0x31 in all 566 watcher lines (no 0x21 line
  since Dec 8 10:05:36); byte 0x1E = 0x3E in line 0010: of all eight dumps of
  Dec 14 09:27 to Dec 15 06:27 (55 dumps with 0x3E since Dec 8 12:27).
- **Beacon rate** (ratewindows.py; observed; cause not known): per hour
  median 8.7 in 02:00 on Dec 15; 8.8 in 15:00-18:00 and 23:00 on Dec 14 and
  00:00-01:00 on Dec 15; 9.1 in 08:00 on Dec 14; 9.0 in every other hour to
  Dec 15 08:00 (66 samples in the last); p10 8.4-8.7. Equal 19.5 h window
  Dec 14 13:06 to Dec 15 08:37: median 8.9, p10 8.5, min 6.2, max 10.5, 30
  samples below 8.0 and 9 below 7.5 (n=2,334; samples to 08:32:44; counts
  below 8.0/s possibly include a logger timing artifact, not tested),
  against 8.9, 8.5, 7.3, 10.3, 26 and 4 the day before.
- Two other observations (n=1 each; not looked into, not reviewed): (a) one
  sample with sig = -108 dBm at Dec 14 13:00:44 (9.0 beacons/s; -40 before
  and -34 after); (b) the dump of Dec 14 21:27 has 13 RF-table rows in
  which the three passes disagree, against 0-6 in the other 130 dumps of
  the Pi (grep -c on NO at line end over controls/dump-*.txt): RF 0x18 read
  07401, 07402 and 0740B in its three passes; in ten further rows one pass
  differs (0x07, 0x0A, 0x0B, 0x0C, 0x10, 0x11, 0x12, 0x14, 0x19, 0x1E),
  eight of them 0740B or 07401-07403. A single low sample lies at 21:27:14
  (7.7 beacons/s), inside the dump's 15 s; none of the other seven dumps of
  the day has one at its time.
- **Inbox / review / push**: no request open in WAITING.md. No review
  (nothing claimed as a cause; the episode is an observation for the Dec 16
  review). No push (no wrong read, no wedge, no broken service). One slip
  of my own: the first fetch named the dumps with a shell pattern, which
  the Pi expands in its login directory, so they came in a second tar, and
  one Edit call was sent malformed. About 58 tool calls (cap 60).
- Evidence: ~/wedge-captures/20261215-0830-daily/ (README.txt is the index).
- End-of-run check 08:40:08 (from the Pi): associated on channel 11, last
  four samples 9.2, 9.0, 8.6, 9.1 beacons/s, pings through wlan0 4/4,
  smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 =
  bytes 00 00 04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0,
  0x0824 = 0x80390004, RF 0x18 = 0x0740B (two passes agree), as on Dec 4-14;
  services and timers as at 08:34:45; nothing changed on the Pi.
- Next: STATE "Next run".

## 2026-12-16, daily run (08:30 to about 10:05; end of the long test: evaluation run, uncapped)
- Reason daily. No new inbox item. Nothing was changed on the Pi: no write,
  no reload, no tool, no unit.
- **Summary:** the two-week long test of the control build is over and
  evaluated. In one driver session (Dec 2 17:14:40 to Dec 16 08:36, 13 days
  15 h 21 min) `readbacks.py` counted **0 wrong reads in 55,458 channel
  changes** (thirteen nights of 10.0 h) and 0 in 52,488 under the load of
  Dec 2; **0 wedges, 0 reloads**, one disconnect, which came with a router
  event in the last night (the stick reconnected by itself in 66 s). Every
  archived capture of the unmodified driver, counted today with the same
  tool, holds ten wrong reads without a load, all while the stick was
  associated: seven in 13,649 channel changes of files wholly inside an
  association (one per 1,950), three in files only partly associated. Three
  reviews (one reviewer) corrected several of my figures on the way. The
  result is published (README; wedge.md top block and the new section
  "Dec 16: the long test of the control build"; ERRATA #23). One push.
- Pi at 08:34:09: up 32 days 17:59; system running; wifi-calmond, usbmon-wifi,
  smartlights, wifi-regwatch and wifi-modeag-log active (since Nov 29, Nov 13,
  Nov 13, Nov 30 and Dec 1); the timers wifi-watchdog, usbmon-rotate and
  wifi-regdump waiting; no failed unit, no wedge-* unit; driver file the
  control build (sha256 08be3112...); three journal lines of priority warning
  or higher since Dec 15 08:30 (all inside the event); dpkg.log and apt
  history 0 bytes; wifi-regwrite.log unchanged since Dec 6 13:12:57.
- **The event of Dec 16, 03:45:34 to 03:46:46** (observed; "the router
  restarted" is inferred, n=1). Journal: eth0 Link is Down at 03:45:34, Up
  03:45:51, Down 03:46:08, Up 03:46:16, Down 03:46:16, Up 03:46:18, Down
  03:46:19, Up 03:46:21; eth0's lease again at 03:46:23. 03:45:40
  CTRL-EVENT-BEACON-LOSS; 03:45:43 disconnected (reason 4, local); three
  authentication rounds to the AP on channel 11 unanswered; 03:45:57 with a
  repeater on channel 9 (answered, handshake, disassociated by it at
  03:46:00, reason 8); 03:46:15 NetworkManager "link timed out"; 03:46:26
  with the repeater on channel 11 (answered, disassociated 03:46:29);
  **03:46:40 authenticated with the AP on channel 1**, lease 03:46:44,
  activated 03:46:46. The watchdog: gateway unreachable 03:45:46, reachable
  again 03:46:47 (61 s); no reload. The AP was on channel 11 from Dec 3 20:23
  to this event and is on channel 1 since (RF 0x18 = 0x07401; the modeag
  logger's lines read 0x07401). Capture (file .3 = 03:45:06 to 05:00:05, by
  its own stamps): the AP's multicast data end with 03:45:31 and one
  unicast management frame of 479 bytes arrives at 03:45:32.425; other
  networks' broadcast management frames from 03:45:34.0 (17-43 a second in
  03:45:34-03:45:40); the AP's beacons (385 bytes, -40 dBm) last delivered in
  the second 03:45:36 and none from 03:45:37 to 03:46:37; the stick
  submitted probe requests (20 at 03:45:53, 16 at 03:45:58) and received
  unicast management frames (4, 5, 5: probe responses) in those seconds; its
  TSF jumped at 03:45:54; weak beacons of 385/386 bytes (-74 dBm: a
  repeater's) at 03:45:53-56; the AP's beacons again from 03:46:38;
  association and EAPOL frames 03:46:41-03:46:45; group traffic from 03:46:46.
  So: not a wedge (it transmitted, received unicast frames and reconnected
  with no reload and no write). Registers after it as before (0x0884, 0x0E08,
  0x0824; RF 0x18 = 0x07401). The hourly check at 04:07 started nothing.
  - 0x001D = 0x21 in 11 watcher lines from 03:45:59 to 03:46:26 (while the
    stick was with a repeater), 0x31 before and after: the first excursion
    with both ends at associations. Byte 0x1E (unnamed) 0x3E -> 0xCE between
    the dumps of 03:27 and 06:27 (0x3E in the 62 dumps of Dec 8 12:27 to Dec
    16 03:27). The dump pair 03:27 -> 06:27 differs in 40 words (healthy
    pairs of the day before: 33-34): the channel's registers, 0x001C, and
    0x0088/0x008C, 0x0518, 0x06A8 (not looked into).
  - Before the event the hourly medians had fallen during Dec 15 (8.9-9.0
    until 14:00; 8.4-8.7 from 17:00 to 03:00). Since it: 9.6-9.7 beacons/s in
    every hour from 04:00 (channel 1; 573 samples to 08:33, none below
    8.0/s). Channel, restart and time of day are confounded.
- **The long test, from the Pi's own logs** (scripts/longtest.py): one
  firmware load (17:14:44 on Dec 2), the deregistration and USB reset lines
  of the old module at 17:14:40-41, nothing of the kind after; 90,606
  journal lines to Dec 16 08:34; 4 "authenticated" (the load and the event);
  13 CTRL-EVENT-BEACON-LOSS (Dec 4: 5, Dec 5-6: 3, Dec 6: 3, Dec 15: 1, Dec
  16: 1); the watchdog ran 15,442 times, logged "gateway unreachable" twice
  (Dec 4 17:34:49-17:36:06; Dec 16 03:45:46-03:46:47) and did not reload;
  health.log 39,277 samples, 1 without association (03:46:15), 0 with a tx
  failure, 41 with the signal below -70 dBm; markers.log 8,524 lines since
  the load (1,177,809 one-second samples): 0x0884 = 0x000004D5 and 0x0E08 =
  0x0390282A in every line, 0x06B8 = 0 and 0x0522 = 0 in every line, 0x001D
  0x31 x5,879 / 0x21 x2,643 / 0x41 x2 (the two seconds after the load);
  modeag.log 1,850 lines: bits 12-19 of RF 0x18 = 0x07 in 1,849, 0x0F in the
  first after the load; 0x0824 = 0x80390004 in all 109 three-hourly dumps
  since Dec 2 18:27 and in every end-of-run check.
- **The night's readbacks** (Dec 15 21:30 to Dec 16 07:30, 10.0 h; the eight
  rotations ended at 21:30:39, 22:45:26, 00:00:30, 01:15:28, 02:30:25,
  03:45:31, 05:00:31, 06:15:31, 07:30:28): 436,049 control transactions;
  4,429 config() calls (376 with other contexts' transfers inside, 43 with
  the H2C code inside); 0 wrong reads; 4 RF readbacks differing in the
  channel only; 2 reads of 0x0824 after a cut HSPI sequence; 1,505 transfers
  longer than 2 ms; 6 callbacks and 2 submits lost; 441 overlapping control
  transfers; no NOTE or EVENT line. Thirteen nights: 55,458 channel changes
  (4,281 4,178 4,348 4,326 4,174 4,289 4,324 4,179 4,192 4,246 4,176 4,316
  4,429), 417 with the H2C code inside.
- **The archives of the unmodified driver, counted today with the current
  tool** (out/readbacks-stock-*.txt): Nov 10 16:00-18:02 (9 files, 2.0 h):
  1,248 channel changes, 0 wrong; Nov 25 16:45-00:01 (6, 7.3 h): 13,351, 1;
  Nov 29 15:05-17:30 (3, 2.2 h): 8,575, 0; Nov 29 17:30-22:05 (5, 7.0 h):
  3,910, 1; Nov 30 00:45-08:32 (9, 7.8 h): 16,692, 2; Nov 30 21:30-Dec 1
  08:48 (10, 11.3 h): 11,241, 4; Dec 1 19:15-Dec 2 07:15 (8, 11.7 h): 4,646,
  2; Dec 2 07:15-10:00 (2, 2.7 h): 1,384, 0; the load of Dec 2: 21,380, 8.
  Three EVENT lines set aside by hand are the first readbacks of RF 0x18
  after the reloads of Nov 10 and Nov 29 (BACKLOG 6). Three of the ten
  natural wrong reads were not in the list of seventeen:
  - **Nov 25 20:47:19**: in a channel change of a scan a read of 0x0824
    returned 0x00BF4000 (word form b; the mailbox read had ended 164 us
    before); the driver wrote 0x0824 = 0x00BF4000 0.3 ms later, 0x8C3F4000
    and 0x80BF4000 1.3 ms later; 0x80BF4000 is the value of the night's three
    wedged dumps. The stick kept receiving the AP's beacons and broadcast
    frames; the journal: deauthenticated by the AP (reason 4, inactivity) at
    20:47:47; 865 authentication attempts unanswered to the manual reload at
    00:20:38. In that session 0x0884 and 0x0E08 had read the wedged values
    since about 16:48 (wedge.md, Nov 25 section) and the beacon rate had
    fallen at 18:46-18:51 (8.2-9.1 to 6.4-7.6/s; BEACON-LOSS 18:50:51).
    Hypothesis (review 3: cannot tell): the wedge began with this read.
  - **Nov 30 03:01:26 and 03:52:20**: reads of 0x0820 returned 0x80390004
    (form a) after 3.4-3.6 ms pauses after the write to 0x0824 (0.25 ms
    usual); the driver read 0x08A0 and wrote 0x0840 = 0180000B; the link
    went on at 9 beacons/s (bits 12-14 of RF 0x18 were 0 since Nov 29 21:15);
    the association and its natural scan rate lasted to 900 s into file .6
    (04:00:05), then a session's scan load with the stick unassociated to
    05:07.
  - Split by association (scripts/configcount.py, out/configcount-stock.txt;
    association = mailbox reads present): all ten natural wrong reads fell
    while associated; files wholly inside an association hold 13,649 channel
    changes and 7 (one per 1,950); about 40,000 channel changes without
    association hold none, but most of that time the stick was wedged (a
    healthy stick without association was captured only on Nov 30 from
    04:00, about 14,000 channel changes). At one per 1,950 the control
    build's nights should hold 28 wrong reads; from the associated files not
    kept because a wedge followed (3 in 7,857), 21 (review 3). The old reads
    cluster (three within 70 min on Dec 1, two within 51 min on Nov 30).
- **Three reviews** (review-1.md to review-3.md in the capture directory;
  briefs and drafts next to them):
  - Review 1: the main result holds as an observation; my first baseline (7
    in 21,181, chance of 0 about 1e-8) was unfair (sets kept because a wedge
    followed); "14 of 17 kinds covered by the monitors" did not hold as
    written; the wedge rate of the unmodified driver is "cannot tell" (n=3
    in a window chosen afterwards; Nov 10 is a fourth); "the router
    restarted" is an inference; the Dec 4 read must be named as undecided;
    the dips of the two eras are not a difference (2.2 expected, chance of
    none 0.11); the single low samples look like the logger or a periodic
    job measuring itself; the push as drafted ("14 days", "0 faults") was
    not to be sent.
  - Review 2: the Nov 25 read lies in file .3, not .4 (so at 20:47:19, 28 s
    before the AP dropped the stick); my split "natural against loaded" was
    applied wrongly (large parts of the "natural" pool were unassociated
    scans); review 1's reason on 0x0820 was wrong (a wrong read of 0x0820
    probably does leave a lasting change the RF logger would see: inferred,
    n=1); 13.6 days, not 13.7.
  - Review 3: the wholly associated files hold 13,649 channel changes, not
    14,049; the unassociated pool is mostly wedged time and adds little
    (association was decided by the mailbox reads, which the mechanism
    needs); the Nov 25 wedge's beginning with the read is "cannot tell" (an
    inactivity deauthentication 28 s after it also fits transmissions that
    had failed before it); 13.4 days from the load to the disconnect; the
    push was not to be sent as drafted ("three independent reviews", "10 in
    14,000").
  - Published accordingly; nothing the reviews marked "does not hold" or
    "cannot tell" is stated as fact (the Nov 25 beginning is a hypothesis;
    the router restart and the 0x0820 coverage are marked inferred).
- **The dip of Dec 15 05:28:40-05:37:39 at frame level** (out/dip15-*.txt;
  n=1): rxslot.py: other frames inside the beacon slot in 6 of 248
  beacon-less intervals of 05:28:40-05:30:05 and 20 of 917 of 05:30:15-05:37:10
  (before 7 of 478, after 17 of 1,019); rxprev.py: beacon lost in 10.6 % of
  the intervals with group frames against 31.8 % without; the AP's burst
  present in 20.3 % of the beacon-less intervals against 50.1 % of the
  others (third dip: missing in 11 % of the beacon-less intervals only);
  rxpat.py: one delivered beacon with the weak PHY status in that night
  (05:36, file .2), none in the other seven files (the third dip had 42);
  rxforeign.py: the two other beacons of the channel 53.5 and 32.8 ms into
  the interval at 05:35, away from the AP's slot.
- **Episodes by the fixed rules** (eras3.py; eras E1-E5): E4 final (channel
  11, control build, Dec 3 20:23:18 to Dec 16 03:45:43; 35,445 healthy
  samples, 12.31 days): rule L 114 low samples, 9 episodes of two or more, 8
  of three or more; rule A 167 samples below 7.5/s, 11 and 8; median 8.9,
  mean 8.84; none new since Dec 15 05:29:14 (the eight runs of two or more
  samples below 8.0/s of Dec 15 are not episodes). E1 (8,834 samples, 3.07
  days): none by either rule; 8 runs of two or more samples below 8.0/s.
  E5 (channel 1; 573 samples): none; median 9.6, mean 9.58.
- **Single low samples** (lowruns.py -> out/lowruns.txt): E4 368, gaps
  between consecutive ones 56.0 min x72, 86.5 x52, 142.5 x22 of 367; E1 51,
  86.5 x13, 117.0 x7, 56.0 x3 of 50. Regular in both eras: to be checked
  against the logger's timing and the Pi's periodic jobs first (BACKLOG 15).
- **Beacon rate of the day** (ratewindows2.py): hourly medians 8.3-9.0 on
  channel 11 from Dec 15 08:00 to Dec 16 03:00 (lowest 8.3 in the hour 21 of
  Dec 15), 9.6-9.7 from 04:00; equal 19.5 h window Dec 15 13:06 to Dec 16
  08:37: median 8.7, p10 8.2, min 6.8, max 10.6, 73 samples below 8.0 and 13
  below 7.5 (n=2,335; the window holds the event and the hours on channel 1).
  68 runs below 8.0/s since Dec 15 08:30: 60 single samples, 8 of two or
  more.
- 0x001D = 0x31 in 575 of 586 watcher lines since Dec 15 08:34 (0x21 in the
  11 lines of the event); byte 0x1E = 0x3E in the seven dumps of Dec 15 09:27
  to Dec 16 03:27, 0xCE in that of 06:27. Beacon-loss counter 12 -> 13 at
  Dec 16 03:45:45.
- **Published:** README (a new bullet after the Dec 2 one); wedge.md: top
  block, the new section "Dec 16: the long test of the control build", a
  dated note at "Event 2 is why ..." of the Dec 1 section (inferred, not
  observed), a note under "Seventeen wrong reads", a bullet in "Verdict so
  far", one in "Open items", one in "Current monitoring"; ERRATA #23.
  STATE.md rewritten (short), BACKLOG items 14-17 added (the numbers of
  items 1-13 unchanged), WAITING.md: the router's event log for Dec 16 and
  the opt-out for the A/B nights.
- **Slips of mine, caught by the reviews or by re-reading:** a baseline from
  four capture sets presented as the stock rate (review 1); the Nov 25 read
  placed in file .4 instead of .3 (and so 90 minutes before the wedge
  instead of 28 seconds); "14 of 17 kinds covered" from a wrong reason; a
  split of the exposure into "natural" and "loaded" that mixed in
  unassociated scans; a sum that was 400 too high; "nine minutes" for eight;
  "four hours" for 3.5; 13.7 for 13.64 days; 13.5 for 13.43. Two slips of
  the hand: an event list overwritten by an echo (restored) and a mistyped
  path in a long command that cut a run after it had truncated its output
  (rerun from a list file). Raw log lines with addresses were printed into
  my own context twice (cut windows too wide); none reached a file of the
  repo.
- **Inbox / review / push:** the inbox is empty; a Speedport log dated
  Dec 11 (21:01) in the Claude web assets was read on Dec 11 (noted Dec 12).
  Three reviews (above). One push: "doorpi: 14-day test of the patched WiFi
  driver is over: 0 wrong register reads counted, 0 wedges, 0 reloads (old
  driver: 7 wrong reads per ~13,600 channel changes, 4 wedges without
  load). Reviewed 3 times; its wedge rate is uncertain. Patched driver
  stays. Last night your router probably restarted itself and now sends on
  channel 1; the stick reconnected alone. Router log for Dec 16 would tell
  why. Next: old driver on alternate nights for a week (WiFi may drop
  briefly); say no if you mind."
- Evidence: ~/wedge-captures/20261216-0830-daily/ (README.txt is the index;
  it holds the slips of the first drafts as well).
- End-of-run check 09:48:02 (from the Pi): associated on channel 1, last four
  samples 9.7, 9.7, 9.6, 9.6 beacons/s, pings through wlan0 4/4, smartlights
  HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00
  04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 =
  0x80390004, RF 0x18 = 0x07401 (two passes agree); services and timers as
  at 08:34; nothing changed on the Pi.
- Next: STATE "Next run". About 170 tool calls (evaluation run, uncapped).

## 2026-12-17, daily run (08:30 to about 09:50; the A/B nights begin; BACKLOG item 15 in part; cap 250)
- Reason daily. Nothing new in doorpi-inbox or the photodrop folders. One image
  of Dec 17 02:56 in the Claude web assets is a registration form of another
  project (Riot Games Open Access): not for this one, left there. No "no" to
  the A/B nights had come (said on Dec 16; WAITING.md), so BACKLOG item 14
  began today.
- **Summary:** the night was clean (control build, channel 1: 0 wrong reads,
  0 disconnects, no sample below 8.0 beacons/s in 24 h). Then the **unmodified
  module was loaded** for the first of two stock nights: `restore_stock.sh`
  08:39:40-08:40:28, a reload; WiFi was back after 15 s (activated 08:40:27),
  the smartlights service stayed active (HTTP 200 at 08:40:28), the five
  services stayed up. Which code is in memory was checked from the kernel's
  symbol table (new tool `tools/whichmodule.py`): the unmodified build.
  Then BACKLOG item 15 in part (read-only, offline): the single low beacon
  samples on channel 11 are the logger's windows that hold one of the
  five-minute scans (334 of 387), and the missing beacons mostly come back
  in the next window; one review (the timing holds, the mechanism cannot
  tell). No push.
- **Changed on the Pi:** (1) the driver: the unmodified module (sha256
  4d043f27...) is the file in `updates/` and the code in memory since 08:40:17;
  it stays until the daily run of Dec 18 (`install_patched.sh`). (2) Two tool
  copies synced with the repo (`install_patched.sh`, `repair0824.sh`: the
  literal connection name replaced by the nmcli lookup; open since Dec 2):
  sha256 equal on both sides, `sh -n` clean; the lookup gives the same
  connection as the literal (compared on the Pi). Not run end to end: its
  branch only runs when wlan0 is missing after a reload. No register write.
- Pi at 08:34:23 (before): up 33 days 17:59; system running; the five services
  active (none restarted since Nov 29, Nov 13, Nov 13, Nov 30, Dec 1); three
  timers waiting; no failed unit, no wedge-* unit; driver file sha256
  08be3112...; no journal entry of priority warning or higher since Dec 16
  08:30; dpkg.log and apt history 0 bytes; wifi-regwrite.log unchanged since
  Dec 6 13:12:57. 28 h 53 min without a wedge, a reload or a disconnect (Dec
  16 03:46:46 to 08:40:12).
- Link since Dec 16 08:30, from the Pi's own logs:
  - Journal (to Dec 17 08:34:15, 6,640 lines): 0 CTRL-EVENT-DISCONNECTED, 0
    CTRL-EVENT-BEACON-LOSS, 0 lines naming rtl8xxxu, 0 kernel lines, 24 group
    rekeying, 0 NetworkManager state change, one other wpa_supplicant line
    (PMKSA-CACHE-REMOVED, Dec 16 15:46:27); watchdog 3,423 lines.
  - health.log (58,548 samples to Dec 17 08:33:17): Dec 16 day (08:30-22:30,
    n=1,680) 0 missing/noassoc/norate/txfail, 2 samples below -70 dBm (-78),
    median 9.6, p10 9.3, min 8.0, max 10.8, sig -78..-29; night (22:30-08:30,
    n=1,200) 0 missing/noassoc/norate/txfail, 1 below -70 (-78), median 9.6,
    p10 9.3, min 8.0, max 10.9, sig -78..-26; morning (n=7) median 9.5, min
    8.9. **0 runs below 8.0/s in the 24 h** (the day before: 68). Beacon-loss
    counter 13, unchanged since Dec 16 03:45:45.
  - markers.log since sample 1,379,174: 566 lines (Dec 16 08:36:41 to Dec 17
    08:32:02, samples 1,379,473 to 1,465,566), 0x0884 = 0x000004D5, 0x0E08 =
    0x0390282A, 0x06B8 = 0, 0x0522 = 0, 0x001D = 0x31 in all; 0x0608 =
    7000600E x283 and 700060CE x283; 22-24 lines per full hour. 0x0884 and
    0x0E08 unchanged in 86,392 further one-second samples (1,264,201 since Dec
    2 17:14:45).
  - modeag.log since Dec 16 08:31:08: 135 lines (08:45:12 to Dec 17 08:32:00);
    MODE_AG = 0x07401, cap 0x07, Connected, ch=1 in all; 0 change lines.
  - Readbacks of the night (Dec 16 22:30 to Dec 17 08:30, 10.0 h; the eight
    files .8 to .1, 70.3-79.6 min each; gzip times 23:45, 00:55, 02:15, 03:30,
    04:45, 06:00, 07:15, 08:30): 428,360 control transactions; 4,217 config()
    calls (352 with other contexts' transfers inside, 28 with the H2C code
    inside); **0 wrong reads** (0 in each file); 2 RF readbacks differing in
    the channel only; 0 reads of 0x0824 after a cut HSPI sequence; 1,476
    transfers longer than 2 ms (not judged); 15 callbacks and 12 submits lost;
    485 overlapping control transfers; no NOTE or EVENT line. The first night
    after the long test (whose thirteen nights hold 55,458 channel changes and
    0).
  - Dumps of Dec 16 09:27 to Dec 17 06:27: 0x001D = 0x31 and byte 0x1E = 0xCE
    in all eight; RF-table rows with disagreeing passes 0, 1, 3, 2, 1, 4, 1, 1.
  - Episodes by the fixed rules (`scripts/eras4.py`, era E6 added): era E5
    (channel 1, control build, Dec 16 03:46:46 to Dec 17 08:40:27; 3,466
    healthy samples, 1.20 days): rule L 3 low samples, 0 episodes; rule A 0;
    median 9.6, mean 9.54; 0 single low samples (`lowruns.py`). E4 unchanged.
  - Beacon rate (ratewindows2.py): hourly medians 9.4-9.7 (9.4 in the hour 23
    of Dec 16), per-hour minima 8.0-8.9, p10 9.1-9.5; equal 19.5 h window Dec
    16 13:06 to Dec 17 08:37: median 9.6, p10 9.2, min 8.0, max 10.9, 0
    samples below 8.0 and 0 below 7.5 (n=2,335), against 8.7, 8.2, 6.8, 10.6,
    73 and 13 the day before.
- **The swap (observed).** Before it (linkcheck 08:39:28): associated on
  channel 1, 9.6-9.8 beacons/s, pings 4/4, smartlights HTTP 200, 0x0824 =
  0x80390004, RF 0x18 = 0x07401. Module files: stock 4d043f27..., control
  build 08be3112..., `updates/` 08be3112... . `restore_stock.sh` (run with
  `sudo -n sh`): before 08:39:40; install, depmod; reload 08:40:12; link
  waited 10 s (08:40:28). Journal: 08:40:12 the driver deregistered, wlan0
  deauthenticating by local choice (reason 3); 08:40:13
  `rtl8xxxu_active_to_emu: Disabling MAC timed out`, disconnecting, "Device
  still attached, trying to reset", reset high-speed USB device number 13;
  08:40:16 RTL8188CU rev A (TSMC) romver 0, 1T1R; 08:40:17 firmware
  rtl8192cufw_TMSC.bin, revision 88.2, driver registered; 08:40:20
  NetworkManager auto-activating; 08:40:21 authenticate (try 1/3), 08:40:23
  try 2/3 and a new round, authenticated and associated 08:40:23; 08:40:27
  activated. Five journal lines of priority warning or higher: that kernel
  line and four systemd-udevd lines about an alsa udev rule. The USB device
  kept its number through the reset, so the loggers went on:
  - markers.log: 08:40:13 all six registers EA (reads during the reset);
    08:40:18 the healthy values again; 0x001D = 0x41 x2, 0x21 x1, 0x31 from
    08:40:25 (0x41 x2 also after the load of Dec 2).
  - modeag.log: 08:40:19 MODE_AG=0x0F401 cap=0x0F, 08:40:21 0x07401 cap=0x07
    (Not connected): the same two lines as after the load of Dec 2.
  - health.log: 08:40:17 a sample without the station read (the fallback
    path), 08:40:47 beacon/s=-, counters reset (beacon-loss 13 -> 0, rxdrop
    5747 -> 66), 08:41:17 9.5 beacons/s; 9.5-9.7 since (15 healthy samples to
    08:48:17, median 9.6).
  - Link check of the script (08:40:28) and at the end of the run (08:54:20):
    pings through wlan0 4/4, smartlights HTTP 200, 0x0884 = 0x000004D5,
    0x0E08 = 0x0390282A, 0x0824 = 0x80390004, RF 0x18 = 0x07401 (two passes).
  - In the capture (the live file, 08:30 to 08:51; no rotation at 08:45):
    six NOTE lines, the watcher's reads of 0x0884 and 0x0E08 returned
    EAEAEAEA during the reset (not counted); one EVENT line at 608.6 s: read
    0x08B8 = 00107401 against the 0x0F401 just written - the first readback of
    RF 0x18 after a reload, known from Nov 10 and Nov 29 (BACKLOG 6), set
    aside by hand as those were. 180 config() calls in the file, no other
    wrong read before or after the swap.
- **Which code is in memory (new tool, `tools/whichmodule.py`; observed).**
  The two builds carry the same srcversion (805C6D9A...) and /proc/modules
  gives whole pages (196,608), so neither tells them apart, and /proc/kcore
  is not compiled into this kernel. Their `.text` differs in length: 101,816
  bytes (stock), 101,832 (control build); 223 of 242 symbols lie at other
  offsets from +0x58 on. The kernel's symbol table (/proc/kallsyms, relative
  to the module's core base) agrees with the stock file at 114 of 114 known
  symbols and with the control build at 19 of 114, at 08:47 and at 08:54: the
  unmodified build is in memory. It answers what `tools/livecode.sh` was
  written for (its kprobe never fires on this module). Expect the reverse
  picture tomorrow (114 of 114 for the control build).
- **The capture is rotated by two logrotate runs (observed; setup).** The
  logger's "rotated" line of the night at 00:55:30 is not on the 15-minute
  grid, and the journal has no usbmon-rotate run between 00:45:05 and
  01:00:05. What ran: `logrotate.service` 00:55:25-00:55:50. Its config
  includes /etc/logrotate.d, and the capture's stanza
  (`/etc/logrotate.d/usbmon-wifi`: rotate 8, size 20M, copytruncate,
  compress) is the same file the unit runs every 15 minutes; the system's
  state file holds the capture with 2026-12-17-0:55:26. So once a day, at the
  time of the daily run (today 00:55, tomorrow 00:30:49 by the timer), the
  capture is rotated as well when the file is over 20 M: file .7 of the night
  is 70.3 min long (23:45 to 00:55), the shortest of the eight. No clock step
  at that time (watchdog lines and health samples run straight through).
  Whether this is why the rotation times move from day to day: not looked
  into. Nothing changed in the setup.
- **BACKLOG item 15, partly done: the single low beacon samples and the
  scans (read-only, offline; one review).** The logger computes beacon/s
  from the station's beacon counter over the 30 s between two samples
  (`tools/wifi-calmond.py`), and the register watcher logs RCR (0x0608)
  once a second: 7000600E while mac80211's FIF_BCN_PRBRESP_PROMISC is set
  (around a scan; `rtl8xxxu_configure_filter`, rtl8xxxu_core.c:6964-6968,
  clears bits 6 and 7: RCR_CHECK_BSSID_MATCH and RCR_CHECK_BSSID_BEACON).
  Scripts `scanwindows.py`, `scanbeat.py`, `lowtriples.py` on
  out/health-all2.log and markers.log (Nov 30 to Dec 17). Observed:
  - Era E4 (channel 11, control build; 35,444 windows; 3,484 scans): the
    scans come every 305 s (2,302), 306 s (1,092) or 307 s (84): mean
    305.34 s; length by the watcher 5 s (2,405) or 6 s (1,071). 3,977
    windows hold at least half a second of a scan. Samples below 8.0/s:
    361 of those 3,977 (9.1 %) and 198 of the 31,467 without (0.6 %); of
    the 387 single low samples (neither neighbour low) 334 hold a scan
    (213 with the scan starting 25-27 s into the window) and 53 hold
    none (rates 7.1-7.9). The gaps of 56.0, 86.5 and 142.5 min lie among
    the scan-caused ones (81, 53, 24); the others follow each other 30 s
    apart (96 gaps of 0.5 min: the dips).
  - The scans' place in the logger's window moves 5 s (2,299 times) or
    6 s (1,087) per scan (mean 5.37 s); scans starting in the last five
    seconds of a window (705) recur 25.5 min (331) or 30.5 min (281)
    apart. The low samples cluster at phases 25, 26 and 27 s (75, 103,
    38).
  - A window holding a whole scan counts about 13 beacons less than its
    scan-free neighbours: E4 253.5 and 253.7 against 266.7/267.4 and
    266.2/266.6 (n = 2,150 and 893); E5 (channel 1) 273.0 and 274.3
    against 286.9/287.3 and 287.4/287.8 (n = 207 and 91); E1 (the
    unmodified driver, a period with experiments in it) 259.7 against
    273.2/273.4 and 272.3/272.3 (n = 259 and 78). On channel 1 (median
    9.60, 287.5 beacons) the scan windows read 9.2: no sample below 8.0/s
    in 3,466 - so the clean 24 h on channel 1 is the same scan effect on
    a higher baseline, not another kind of link.
  - The nine dips by rule L: the onset sample of eight has no scan in its
    window; the ninth (Dec 4 17:31:34) has one, after two samples at 7.6
    and 7.8 (9.2 before).
- **Review 1** (review-brief-1.txt -> review-1.md; 09:13-09:16): claim 1
  (the counts) holds; claim 2 (the 13 beacons) holds as bucket means only:
  for the low samples themselves the next window reads high (about -40
  then +35 beacons: counted late, not lost); claim 3 holds (consistent,
  not a test); claim 4 holds as arithmetic, in a sharper form: 56.0, 86.5
  and 142.5 min are 11, 17 and 28 scan periods (x 305.34 s = 55.98, 86.51
  and 142.49 min), the multiples that bring the scan start back to within
  about a second of the same place in the window (phase drift -0.9, +1.3
  and +0.4 s); claim 5 (to publish "most single low samples are windows
  holding a scan; the scan costs 13 beacons; not a property of the link")
  cannot tell: the timing link is well supported, the 13-beacon mechanism
  does not explain the lows, "not a property of the link" needs an
  independent beacon count, and "most" had no count; claim 6 holds (n=9).
  On the questions: the RCR marker is sound to about +-1 s (two bits that
  follow FIF_BCN_PRBRESP_PROMISC, also cleared for an AP interface); no
  bias in the windows; reverse causation unlikely (the scans keep their
  period through the dips; 305 s fits a 300 s timer that restarts after a
  scan of about 5 s, inferred); "neighbours do not carry the missing
  beacons" is not sound as a general statement; the rtl8xxxu scan
  callbacks only set and clear BEACON_DISABLE_TSF_UPDATE, the beacon
  counter is in mac80211 (not in kernelsrc). Controls proposed: a
  read-only logger reading the station's beacon counter once a second
  around about 50 scans; a night with bgscan off or at a long interval
  (`wedge-*`); a second sniffer; the mac80211 source.
- **After the review** (the same data; not reviewed): the 216 low samples
  with the scan starting 25-27 s into the window, those with scan-free
  neighbours (53): 266.9 beacons before, 224.0 in the low window, 296.6
  after (+29.7; at least 9.5/s in 51 of the 53) - about 30 of the 43
  missing beacons come back. The 132 low samples with the scan starting
  0-24 s into the window (130 with clean neighbours): 253.2 / 230.1 /
  255.3: low-baseline periods in which the scan's deficit crosses the
  line. **Frame level, one night (n=2 scans; file .5 of Dec 16, start
  01:15:28 by the README, alignment about +-1 s; rxloss.py):** during
  both scans the AP's beacons were on the USB wire at 8-10 a second (59
  in the seven seconds of the first, 43 in the five of the second); the
  first scan (01:42:04-10, over before the read): wire 261 against the
  counter's 237 in its window, wire 239 against 252 in the next, 257
  against 258 after that; the second (01:47:10-15, running at the read;
  sample 7.3/s): wire 261 against 219, then wire 246 against 288 (9.6/s).
  So at frame level the beacons were delivered during the scan and the
  station's counter carried them later.
- **Published accordingly** (wedge.md, dated paragraph after the passage
  on the single low samples in the "Dec 16" section): the timing as
  observed, the 13 as an average, the mechanism as a hypothesis (review:
  cannot tell), the 53 without a scan as not shown. BACKLOG item 15
  rewritten: what is done and the reviewer's controls.
- **Slips of mine:** in the review brief I stated "the neighbouring
  windows do not carry the missing beacons" as a general fact: it is a
  bucket average and false for the low samples themselves (the reviewer
  found it; my table had it, I did not split the bucket); a sum of the
  scan-window buckets as 3,777 instead of 3,977 (caught before the brief
  went out); a "nearest scan start" column that took the earliest, not the
  nearest; the first capture-level alignment assumed the window boundary
  at :36 (the logger's stamps are at :15/:45); I overwrote the output the
  reviewer cites by line number with a rerun (restored; the version with
  the new count is scanwindows-E4b.txt); and a compound of mkdir, a cp
  with a glob and a redirected
  ssh was refused (the fetch then ran alone, 3 min later than planned; the
  ring was not at risk); process substitution, refused again; a first version
  of the module check compared section sizes through a readelf filter that
  dropped the single-digit sections (useless; rewritten on the symbol table);
  a grep for the capture in the system's logrotate state file ran without
  sudo, read nothing and could have been taken for "no such entry" (read
  again as root: the entry is there); four slips in the capture's README,
  caught on re-reading against the outputs. Raw lines with addresses reached
  my context three times (a health snapshot shown without the mask); none
  reached a file of the repo.
- **Inbox / review / push:** one review (BACKLOG item 15, above: the timing
  of the single low samples holds, the mechanism is "cannot tell"); for
  the start of the A/B nights none (no claim about a cause; the plan was
  asked for by review 3 of Dec 16 and is unchanged). No push: the start
  was announced on Dec 16 and is not a result, and the finding about the
  single low samples concerns the logger's number, not the wedge: it is
  in wedge.md and here. WAITING.md keeps the request for the router's
  event log of Dec 16.
- **Published:** README (a dated bullet for Dec 17); wedge.md "Current
  monitoring" (a dated note in the first bullet) and the "Dec 16" section
  (a dated paragraph on the single low samples, after review 1). STATE
  rewritten (the A/B nights first), BACKLOG items 12, 14 and 15,
  WAITING.md (the opt-out item closed), `tools/whichmodule.py` added.
- Evidence: ~/wedge-captures/20261217-0830-daily/ (README.txt is the index).
- End-of-run check 08:54:20 (from the Pi): associated on channel 1, last four
  samples 9.6, 9.7, 9.7, 9.7 beacons/s, pings through wlan0 4/4, smartlights
  HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0800 = bytes 00 00
  04 83, 0x0900 = 0, 0x086C = bytes 00 28 28 28, 0x0838 = 0, 0x0824 =
  0x80390004, RF 0x18 = 0x07401 (two passes agree); Pi 08:54:28: up 33 days
  18:19, system running, the five services active and none restarted, three
  timers waiting, no failed unit, no wedge-* unit, driver file sha256
  4d043f27... (the unmodified module), the unmodified build in memory.
  A last look at 09:29:54 (from the Pi), after the offline analysis, with
  nothing changed on the Pi in between: associated on channel 1, 9.6-9.7
  beacons/s, pings through wlan0 4/4, smartlights HTTP 200, the registers
  and RF 0x18 as at 08:54; 09:30: the five services active, no failed
  unit, no wedge-* unit, driver file 4d043f27...; the last 400 health
  samples (06:10 to 09:30): median 9.6, lowest 8.1.
- Next: STATE "Next run". About 190 tool calls (cap 250).

## 2026-12-18, wedge run (08:08 to about 10:00; stock night 1 of the A/B test: a wedge, repaired without reload; one review)
- Reason wedge: the hourly check of about 08:05 found wlan0 down. The Pi was
  on the unmodified module (stock window 1, BACKLOG 14), as planned. Nothing
  new in the inbox folders.
- **Summary:** the stick wedged at 07:34:31.6-32.05 (*inferred from two logs,
  ±30 ms*), 22 h 54 min after the module was loaded: in a five-minute scan
  the driver's read of 0x08B8 returned 0x01BF4000 against 0x0010740A (the
  word of events 5 and 16 of the Dec 2 table; the mailbox code's read of
  0x01CC had ended 113 µs before, its write of 0x01D4 came 0.6 ms after);
  the driver wrote RF 0x18 = 0xF4001, then 0xF4401; the AP deauthenticated
  it at 07:34:57 (reason 4); 813 authentication attempts to 08:35:41 were
  unanswered. One write of RF 0x18 = 0x07401 at 08:35:44 restored the link
  at 08:35:47. No reload: the unmodified module is still loaded (stock
  window goes on until the queued daily run of Dec 18).
- **What I did, in order:** linkcheck 08:09:21 (not connected, pings failed,
  smartlights HTTP 200, 0x0824 healthy, RF 0x18 = 0xF4407 twice); the
  read-only interrogation 08:10:43-08:12:26; the capture ring and the logs
  fetched 08:13-08:15 (the logger's own event snapshot of 07:35:17 included);
  the journal; waiter trace armed 08:27:29, anchors, stopped 08:33:36
  (playbook 1f); registers read twice 08:35:09 (1b); the write 08:35:44 (1d,
  by hand); link checks 08:36:19 and 08:37:21; a second fetch 08:41; the
  review 09:00-09:03; on its points: `whichmodule.py` at 09:05, a recount of
  the night by one counter, one journal file for the wedge window, the
  register mutex of this session identified 09:10-09:22 (waiter trace +
  `functrace.sh` 60 s and 330 s; tracefs restored at 09:22:57).
- **Stock day and night (era E6; observed):** 2,748 health samples with
  beacon-loss counter 0 and no tx failure; 0 disconnects, 0 reloads; the
  watcher's 0x0884 and 0x0E08 unchanged except the USB reset's EA line; the
  MODE_AG logger 0x07401 in 128 lines; median 9.6 beacons/s by day and by
  night; no episode by rules L or A; three single samples below 8.0/s
  (7.8, 7.8, 7.9), all windows holding a scan at phase 25 s with the next
  window at 10.6 (`scanwindows.py`): the logger's count, as on channel 11.
- **Wrong reads of the night (tools/readbacks.py, eight files 22:00-08:00):**
  1, the wedge's own, in 3,046 channel changes with the stick associated by
  reads of 0x0800 (2,782 in seven wholly associated files, 264 in the eighth
  before the read; 4,010 by the tool's grouping of config() calls). At the
  archives' rate (one per 1,950 reads of 0x0800) 1.6 expected.
- **The wedged stick:** 0x0824 = 0x80390004, 0x0884 = 0x000004D5,
  0x0E08 = 0x0390282A, 0x086C, 0x0838 as before; heartbeat 0x50C6/0x50C7;
  probes sent, broadcast received, no unicast (`scanstats.py`: 520, 4,864,
  2,393, 0 in 12.9 min). `regcmp.py` against eight healthy dumps of the same
  module: 54 bytes without a common value, the RF word in 0x0842/0x08BA, the
  rest mailbox, queue, rate and counter bytes: candidates only (no control
  dump of an unassociated healthy stick exists).
- **Waiter trace during the wedge (6.1 min):** 55 events: 50 on 0xc2e60220,
  4 on 0xc1040f5c, 1 on 0xc14c6ba0; 4,676 register reads of the driver
  traced, 3 with a waiter inside the flight (all as expected), 0 wrong. The
  register mutex of this session is 0xc2e61928 (identified afterwards with
  the stick associated: 4 waiter events there in 5.5 min, each by a thread
  just inside a register accessor): none of the 55 is on it. The mailbox
  code did not run while wedged (2 transactions in 12.9 min). Consistent
  with the order of the Dec 2 table; says nothing about the write.
- **Slip of mine: the interrogation's rfread over the whole RF range**
  (`--passes 3`, the template's step; about 8 s on the Pi) ran while the
  driver was scanning. Its 0x0824 sequences interleaved with the driver's
  reads; the driver read the readback of other RF registers and wrote
  0xFFC01, 0xFF701 and 0xF7401 into MODE_AG between 08:10:47 and 08:10:52
  (capture lines from 632.87 s of the live file; modeag.log 08:10:49 and
  08:10:52). Before that the register had read 0xF4401 for 35 min. So the
  repair found 0xF7401. The reviewer: the tool caused it (n=1, visible in
  the capture). The template's header says so now; a guard in rfread.py is
  the next run's task (BACKLOG 1).
- **Review 1** (review-brief-1.txt -> review-1.md; 09:00-09:03). Verdicts:
  C1 which module is in memory: cannot tell from a file hash (done
  afterwards with `whichmodule.py`: the unmodified build, 114 of 114); C2
  holds; C3 did not hold as written: I had mixed two counters (reads of
  0x0800 against configcount.py's "calls", which are reads of 0x0820, two a
  channel change: corrected to 3,046); C4 holds (n=1; the two tools' file
  times differ by 26 ms because their origins differ); C5 holds; C6 holds as
  an inference of ±30 ms (the watcher truncates, the logger rounds); C7
  holds in substance, 813 was not reproducible from my two overlapping files
  (recounted from one file); C8 the attribution to my tool holds, the
  window was wrong (from 632.87 s, not 633.19 s); C9 holds; C10 cannot tell
  as written (an address of Dec 2 does not carry over by itself: the mutex
  was identified afterwards); C11 holds; C12 holds as a matching sequence of
  steps, not a shared mechanism; C13 holds; C14 "the same sequence of steps",
  not "the same chain". Answers: no precursor seen (the four 0x001D lines
  with other values are the reload's); the trace shows only that no thread
  waited on the traced locks; writing 0x07401 is defensible and nothing
  follows about which bits matter; no reason to stop the A/B test; make the
  read tool refuse while the driver may be scanning; keep identifiers out of
  the repo.
- **Found on the reviewer's question (ERRATA 24):** two counters are called
  channel changes in the record. 55,458, 52,488 and 4,217 are
  `readbacks.py`'s config() calls; 13,649 and 45,125 are reads of 0x0800.
  The "28 expected" for the control build's nights rests on both (about 22
  on the ratio of tonight: 3,046 to 4,010); BACKLOG 14's expectation had the
  same mix. No conclusion changes. Open: recount the thirteen nights by
  reads of 0x0800.
- **Published after the review:** wedge.md: a new section "Dec 18", an entry
  at the top of the status block, a dated note in the Dec 16 section, a
  dated note at the MODE_AG logger in "Current monitoring"; README (a dated
  bullet); ERRATA 24; BACKLOG items 1, 2 and 14 (dated notes); STATE
  rewritten at the top; the header of `tools/remote-interrogate-1626.sh`.
  The notification (one push, after the review): a wedge on stock night 1,
  the same sequence of steps as on Dec 1 and Dec 2, repaired with one
  register write, no reload, the test goes on.
- **Not done, with the reason:** the one-clock trace with kprobes on
  `usb_hcd_map_urb_for_dma` and `usb_hcd_giveback_urb` (BACKLOG 2 iii; the
  URB address as a probe argument would join the trace to usbmon's tag
  without any alignment; every URB passes both functions, so a 32 MiB buffer
  holds about 12 min): a load experiment of its own, for the stock window of
  Dec 19. A guard in rfread.py: next run. A control dump of an unassociated
  healthy stick: not taken (it would mean a planned disconnect).
- **Other slips:** `bssids.py` of Dec 17 masked the timestamps of a short-iso
  journal (new `journalmask.py`); a `journalcount.py` of mine read its
  window from the wrong arguments once (caught on the output); a first
  `waitevents.py` run mapped the files one wrap too late (the tool said so);
  `tee`, a chain starting with `cd`, and `git -C` were refused (known); the
  first write-up said "3,339" and "633.19-637.98 s" (the review found both);
  raw lines with the stick's address reached my context three times (an
  `ip -br link`, a recursive grep over a capture's out/, an NM line): none
  reached a file of the repo.
- Evidence: ~/wedge-captures/20261218-0808-wedge/ (README.txt is the index).
- End-of-run check 09:29:36 (from the Pi): associated on channel 1, last four
  samples 9.7, 9.7, 9.6, 9.6 beacons/s at -36..-40 dBm, pings through wlan0
  4 of 4, smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A,
  0x0800 = 0x83040000, 0x0900 = 0x83040000, 0x086C = 0x28282800, 0x0838 = 0,
  RF 0x18 = 0x07401 (two passes agree); Pi 09:28:42: up 34 days 18:53,
  system running, the five services active and none restarted, no failed
  unit, no wedge-* unit, three timers waiting, tracefs as before the traces
  (no kprobe, clock local, buffer 1411 KiB, tracing off), driver file
  4d043f27... (the unmodified module; in memory: `whichmodule.py` 114 of 114
  at 09:05). Since 08:00: 0 CTRL-EVENT-DISCONNECTED, 0 CTRL-EVENT-BEACON-LOSS,
  no authentication attempt after 08:35:47. The live capture 08:45-09:28,
  with both function-trace windows inside: 440 config() calls, 0 wrong reads
  (`out/readbacks-live-0935.txt`). A last look at 09:01:17 was the same.
- Next: STATE "Next run" (the daily run of Dec 18 is queued: fetch, checks,
  then the control build; then the rfread guard of BACKLOG 1; the count by
  reads of 0x0800 for the thirteen nights of BACKLOG 14). About 175 tool
  calls. GLM quota at the end: 5h window 37 % (it was 0.1 % at 08:08).

## 2026-12-19, wedge run (17:07 to about 18:40; stock window of the A/B test: a wedge by a wrong write into 0x0884, repaired with one write; provoked on the healthy stick; two reviews)
- Reason wedge: the hourly check of 17:07:37 found the link bad in its last
  20 samples. The onset was at 16:04; the check of 16:07:39 had come too
  early for its rule (20 bad samples) and logged link_bad=0 (review 1: I had
  written "its check of 16:07 was good"). The Pi was on the unmodified
  module, as the A/B plan wants - but not as planned: the daily run of Dec 18
  was queued behind the wedge run of that day and did not start, the daily
  run of Dec 19 did not take place (no hourly check logged between 05:07 and
  15:02). Nothing in the inbox folders.
- **Summary:** at 16:03:53.9 to 54.9 (*inferred from two brackets of the
  register watcher*) inside a five-minute scan the driver's read of 0x0884
  (`REG_FPGA0_ANALOG2`, rtl8xxxu_regs.h:975) returned 0x83BF4000 where
  0x000004D5 was expected: word form (b) of the Dec 2 table (the mailbox
  byte, its two USB checksum bytes, the old byte 3 = 0x83), with the mailbox
  code's read of 0x01CC ended 109 us before and its write of 0x01D8 572 us
  after. The driver wrote 0x83BF4400 back (read, OR bit 10, write:
  rtl8xxxu_core.c:1237-1239). From that second the stick delivered no frame
  (56 from it in the two seconds before, 0 in the four after); beacon loss
  16:04:00, disconnected 16:04:03; 48 authentication attempts and 9
  activations of NetworkManager unanswered to 17:17:38; 9 frames delivered in
  71 min. One write of 0x0884 = 0x000004D5 at 17:27:50 was followed by
  authentication at 17:27:53 and "device activated" at 17:27:55, with 0x0E08
  (0x00BF2800) and RF 0x18 (0x00401) left as they were. No reload. Then, as
  review 1 asked, the control on the healthy stick (18:03-18:09, four
  cycles): the word by hand is sufficient to stop the reception, and so is
  each of its two upper bytes together with 0x00004400 (n=1 per value);
  0x00004400 by itself did nothing in 30 s; the write-back brought the link
  back each time. So a third register whose wrong write-back by the driver
  ends the link, after RF 0x18 and 0x0824.
- **What I did, in order:** linkcheck 17:10:04 (not connected, pings failed,
  smartlights 200, 0x0884 = 0x83BF4400, RF 0x18 = 0x00401 twice); the ring
  and the logs fetched 17:13-17:15; the read-only interrogation 17:15:36-17:17:24
  (RF 0x18 only at first; RCR three times; the driver idle, so the whole RF
  range in three passes: no slip this time); `readbacks.py` over the nine
  files; the journal since Dec 18 08:30; the watcher's and the MODE_AG
  logger's lines since the repair of Dec 18; the repair by hand 17:27:46 to
  17:28:19 (the prediction in the script's header, written 17:27:26); a
  second fetch 17:29; `regcmp.py` of the wedged dumps; a planned disconnect
  17:37:57 to 17:39:28 with two control dumps of the unassociated healthy
  stick; a probe that NetworkManager still auto-connects (17:42:38-17:44:00);
  the guard in `tools/rfread.py` with 5 tests, both copies on the Pi synced
  17:49-17:51; review 1 (17:54-17:58); the provocation 18:03-18:09; review 2
  (18:12-18:16); `bulkcount2.py` and the recounts of this run and of Dec 18;
  the write-ups.
- **The stock window since the repair of Dec 18 (observed):** Dec 18 08:35:47
  to Dec 19 16:03:50 (31 h 28 min): 0 disconnects, beacon-loss counter 0 in
  3,776 samples, 0 tx failures, no reload; the AP to channel 11 at Dec 18
  22:50:36 by a channel switch announcement. Median 9.6 beacons/s on channel
  1 (1,708 samples, none below 8.0), 8.9 on channel 11 (2,064 samples, 18
  below 8.0, 17 with a scan in the window), no episode by rule L or A.
  - Two wrong reads of Dec 18 in no capture (inferred; review 1: cannot
    tell): 11:18:39, 0x0E08 0x0390282A -> 0x00BF2800 in the watcher's line
    inside a scan (the value the driver writes from a wrong read of form (b)
    with byte 3 = 0x00; later captures show its read-write pair of
    0x00BF2800 at every channel change); 11:28:51, bits 12-19 of RF 0x18
    0x07 -> 0x00 with the bandwidth bit clear for one write in the MODE_AG
    logger (a wrong read of 0x0820 of the harmless form would leave exactly
    this; so would a wrong read of the readback 0x08B8).
  - Captured 11.2 h (Dec 19 06:00 to 17:13, nine files): 2 wrong reads in
    3,351 channel changes with the stick associated (reads of 0x0800; 5,429
    config() calls by readbacks.py's grouping): the harmless one of about
    15:28 (0x0820 = 0x80BF4000, readback from 0x08A0, the bandwidth bit set
    again 3 ms after the write) and the wedge's own. Without it: 1.
- **The wedged stick:** 0x0824, 0x0820, 0x086C, 0x0838, 0x0800, 0x0900 as
  before; heartbeat 0x50C6/0x50C7; RCR 700060CE between the bursts of
  NetworkManager; netdev counters unchanged over 30 s except tx_dropped
  366 -> 369; NetworkManager "connecting (configuring)". Whole RF range in
  three passes (17:15:49-53): all agree except RF 0x06.
- **The dumps:** wedged (2) against an unassociated control (2, 52 and 84 s
  after `nmcli device disconnect`, same session) and 11 associated healthy
  dumps: 56 bytes differ from the control, the four of the wrong word among
  them. My sorting of the rest (regsets.py: 13 state-dependent, 12 moving
  with time, 6 rest) has flaws (review 1, Q4): no result taken from it.
  `REG_CAM_CMD` (0x0670) = 10 in the ten wedged dumps of Nov 28, Dec 1,
  Dec 18, Dec 19 and 08 in five unassociated controls (Nov 26 x3, Dec 19 x2),
  but 0x08 in 77 and 0x10 in 78 of 155 healthy dumps: the hardware key
  index of the last key written (rtl8xxxu_core.c:4470, 4492). No byte is
  common to the 14 wedged dumps of six events and absent from every
  control. Byte 0x08F4 (unnamed): 09 in both dumps of Dec 19, 0E-1B in the
  healthy dumps: a candidate for nothing until seen again.
- **Review 1** (review-brief-1.txt -> review-1.md). Verdicts: C1 (the wrong
  read and write), C4 (the repair), C8 (the list of five wrong reads), C10
  (the stock window) hold; C2: order holds, numbers wrong (two time bases
  mixed in the bracket: 0.90 s and 0.10 s are right; the health sample of
  1.7 beacons/s belongs to a reset station entry); C3 holds in substance
  (983 dwells is a whole-file figure; Dec 18 is not a comparable control);
  C5 and C6: cannot tell (inferences); C7: counts hold, the span does not
  (11.2 h, not ten from 07:00); C9: figures hold, the method flawed; C11:
  cannot tell (the checksum files were saved before the change; 5 new
  tests, not 6); C12: the check of 16:07 logged link_bad=0 with the stick
  already disconnected. Answers: Q1 "partly justified, as a hypothesis: one
  onset and one repair" and the deciding control (the word written into the
  healthy stick, then subsets) - done in this run; Q2 reception failed,
  transmission cannot be told; Q3 count captured hours only, by reads of
  0x0800 on both sides, leave C5 and C6 out; Q5 record the false negative
  of the hourly check, re-check checksums and the test count.
- **Review 2** (review-brief-2.txt -> review-2.md), after the provocation.
  Verdicts: C13-C16 (the four cycles) and C18 hold; C17 numbered wrong (35
  writes by the driver, not 32); S1's timing holds; S2, S4, S5 hold; S3 not
  recounted. Found: **`bulkcount.py` counts every device of the USB bus,
  the Pi's USB Ethernet adapter included**: every "frames from the stick"
  figure of mine was wrong (stick alone: 0 frames from the stick in each
  cycle that failed; 0 at the natural onset after the write). Q6: say
  "sufficient to stop reception (n=1 per value), with 0x0E08 at 0x00BF2800";
  "each upper byte alone" means together with 0x00004400; the low byte 0xD5
  was never tried with the upper bytes; one 30 s window for the harmless
  value; fixed order. Q7: the three unanswered attempts after the write-back
  of cycle 1 came while the stick received again: not a reception problem.
  Q9: the playbook's order is a step, not a claim.
- **Found and corrected:** (a) the frame counts (above), here and in the
  record of Dec 18 (ERRATA 25: 17-25 frames a second from the stick in the
  40 s after the wrong read, then bursts; the substance stands); recounted
  with `scripts/bulkcount2.py` and checked against the lines with
  `scripts/stickpersec.py`. The reviewer's "43 frames in the 2 s before" the
  natural read: two recounts give 56 (all with data). (b) "6 new tests":
  5. (c) "captured ten hours from 07:00": 11.2 h from 06:00. (d) The claim
  of the Dec 18 README and of STATE that no control dump of an unassociated
  healthy stick existed: Nov 26 has three (taken while scanning); today's
  are the first idle ones, and the first of the same session as a wedge.
- **Published after the reviews:** wedge.md: a new section "Dec 19", an
  entry at the top of the status block, dated notes in the Dec 18 section
  (the table row with the wrong figure; "For the A/B test"), in the Dec 2
  section ("Harmless by themselves"), in "Current monitoring" and in "Open
  items" (the playbook's order); ERRATA 25; README (a dated bullet); the
  Dec 18 README (a dated correction); BACKLOG items 1 (1e rewritten: 0x0884
  comes next; the rfread guard installed), 3 (the bits of 0x0884), 14 (the
  schedule slipped; counts; decisions), 16 b and 17 (channel 11 again);
  STATE rewritten. The notification (one push, after review 2): a second
  wedge in 31.5 h on the unmodified driver, a third register, repaired with
  one write; provoked on the healthy stick afterwards (two reviews).
- **Decisions taken for the A/B test** (BACKLOG 14, STATE): the unmodified
  module stays through the night of Dec 19-20 (stock night 2, same
  session); the daily run of Dec 20 counts it and loads the control build;
  the control build stays for the nights of Dec 20-21 and Dec 21-22; the
  daily run of Dec 22 ends the test with a review.
- **Not done, with the reason:** the waiter trace (playbook 1f): the driver
  was idle between NetworkManager's bursts and the mailbox code does not run
  while unassociated, so the condition of the wrong reads cannot recur while
  wedged (as on Dec 18: 0 wrong reads in 4,676). The single bits of bytes 2
  and 3 of the wrong word, the low byte with the upper bytes, the
  provocation with 0x0E08 at its init value: left for a planned run
  (BACKLOG 3; each cycle costs about a minute of link down). The one-clock
  trace (BACKLOG 2 iii): needs the unmodified module under load; the stock
  window ends with the daily run of Dec 20. The recount of the control
  build's thirteen nights by reads of 0x0800 (104 files): not done; it
  belongs to the end of the test.
- **Slips:** (1) `bulkcount.py` without a device filter: my first frame
  figures, in the capture README and both briefs, were wrong (review 2) -
  and those of Dec 18 in the published record. (2) Two time bases in one
  bracket. (3) A health sample of a reset station entry read as "51
  beacons". (4) The first command for `/usr/local/sbin/rfread.py` lacked the
  `<` and left the file empty for about a minute (17:50-17:51); rewritten
  before the three-hourly dump of 18:27, which ran with the guard (64 RF
  rows). (5) Three helpers failed on their first runs over variable mix-ups
  (nmsummary.py twice, stickpersec.py twice: written too fast). (6)
  Refused: `cd ... && for ...; do ...; done`, `X=...;`, `sh -n script`,
  `git -C` (known). (7) Raw lines with the Pi's IPv6 addresses (avahi)
  reached my context through a mask that covered MACs and IPv4 only; a
  regread without sudo in a quick check printed an error; none of it
  reached a file of the repo.
- Evidence: ~/wedge-captures/20261219-1707-wedge/ (README.txt is the index;
  review-1.md, review-2.md).
- End-of-run check 18:27:54 (from the Pi): associated to the AP itself on
  channel 11 since 18:08:43, 8.4-9.2 beacons/s at -40 dBm, pings through
  wlan0 4 of 4, smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 =
  0x00BF2800, 0x0824 = 0x80390004, 0x0800 = 0x0900 = 0x83040000, RF 0x18 =
  0x0040B (two passes), 0x001D = 0x21 (changed 0x31 -> 0x21 at
  (re)associations of this afternoon: an observation for the open thread);
  Pi 18:27:54: up 36 days 3:52, system running, the five services active
  and none restarted, no failed unit, no wedge-* unit, three timers waiting,
  tracefs untouched, driver file 4d043f27... (the unmodified module; in
  memory: `whichmodule.py` 114 of 114 at 18:28). Since 18:09: no
  disconnect, no beacon loss. 0x001D aside, the registers are those of the
  healthy session; 0x0E08 stays at the driver's value of Dec 18 11:18:39
  until the reload of the daily run of Dec 20.
- Next: STATE "Next run" (the daily run of Dec 20: fetch, count stock night
  2, then the control build). About 300 tool calls. GLM quota at the end:
  5h window 27 % at 18:30 (it was 0.1 % at 17:07). The commit 73c8777 went
  out at 18:33:36, the push to the user at about 18:34; a last look at the
  Pi at 18:34 (wlan0 up, the five services active, smartlights 200, 8.7-8.9
  beacons/s, pings through wlan0 ok, 0x0884 = 0x000004D5).

## 2026-12-20, daily run (08:30 to about 09:20; stock night 2 of the A/B test: 0 wrong reads, no wedge; the control build loaded again; one review)
- Reason daily. Nothing in the inbox folders for this project: doorpi-inbox
  empty; photodrop holds 23 photos of Dec 18 19:12-22:12 (four viewed: the
  circuit board of a set-top box with a serial wire: another project) and six
  audio clips of Dec 19 15:09 (not opened); Claude web assets: nothing since
  Dec 17 02:56. No wedge run since the last entry: the hourly check logged
  link_bad=0 at every check from Dec 19 19:07 to Dec 20 08:07.
- **Summary:** the unmodified module ran Dec 17 08:40:27 to Dec 20 08:39:48
  in one session (71 h 59 min). Its last captured night (stock night 2, Dec 19
  22:00:12 to Dec 20 08:00:11, channel 11) holds 0 wrong reads in 4,323
  config() calls and 3,182 reads of 0x0800 with the stick associated; no
  4-byte read of 0x0824, 0x0884, 0x0E08, 0x0820, 0x0800 or 0x0900 differed
  from the session's value; no wedge, no disconnect, no beacon loss. Then the
  control build was installed and loaded (08:39:16-08:40:05), as planned; it is
  in memory (whichmodule 114 of 114). The A/B test goes on over the nights of
  Dec 20-21 and Dec 21-22; the run of Dec 22 ends it with a review.
- **What I did, in order:** the ring and the logs fetched 08:31-08:35 (102 MB:
  the fetch held events/); `readbacks.py --carry` over the eight rotated
  files; file times; `assocsplit.py`; health, watcher, MODE_AG logger, journal
  (Dec 19 18:09 to Dec 20 08:38); the dumps of the night; a plain recount of
  the reads of single registers (`reads0824.py`, written in this run);
  `linkcheck` 08:38:57; checksums of the module files and tools on the Pi;
  `install_patched.sh` 08:39:16-08:40:05; `postswap-day.sh` 08:42:15;
  `whichmodule.py` 08:41; the capture of the reload (08:00:12 to 08:45:17)
  fetched and read; the control build's fourteen nights recounted by reads of
  0x0800 (104 + 8 files); review 1 (08:58-09:00); the end-of-run fetch,
  linkcheck and state 08:58; after the review the source read again for the
  0x0800 event, the capture of the reload of Dec 17 as its control, and the
  reads of 0x0011, 0x0878, 0x0C04, 0x0C50 and 0x0900 counted; the write-ups.
- **Stock night 2 (observed; review 1: the counts hold):** files .8 to .1,
  74.8-75.1 min each. `readbacks.py`: 428,385 control transactions; 0 wrong
  reads; 8 RF readbacks differing in the channel only (lost lines), 1 read of
  0x0824 after a cut HSPI sequence, 1,407 transfers longer than 2 ms (not
  judged), 11 callbacks and 5 submits lost. 3,182 reads of 0x0800, all with
  the stick associated (3,179 of 4 bytes: the three-hourly register dump's
  8-byte reads at 00:27, 03:27 and 06:27 are the others). 4-byte reads
  against the session's value: 0x0824 0 of 7,257; 0x0884 0 of 41,176; 0x0E08
  0 of 41,178 (0x00BF2800); 0x0820 0 of 7,256; 0x0800 0 of 3,341; 0x0900 all
  3,341 = 0x83040000 (eight files and the live file to 08:31). 0x0011,
  0x0878, 0x0C04, 0x0C50: not read in the steady state. 118 scans, every
  305-307 s. Health: 1,200 samples in 22:00-08:00, none missing, beacon-loss
  counter 4 throughout, no tx failure; median 8.8, p10 8.5, min 7.0; 14
  samples below 8.0/s = 9 with a scan in the window + 5 without; 6 below 7.5;
  no episode by rule L or A (E7: 1.35 days). Journal: 0 disconnect, 0 beacon
  loss, 0 state change, 0 kernel line. Watcher: 332 lines, 0x0884 = 000004D5,
  0x0E08 = 00BF2800, 0x001D = 21 in all; only RCR changed. MODE_AG logger: 79
  lines, all 0x0040B, bw=1. Dumps 21:27, 00:27, 03:27, 06:27 alike (0x001D =
  0x21, 0x1E = 0x3E); byte 0x08F4 = 1A, 1B, 14, 1A. The session was not in
  the state of a fresh load (0x0E08 and RF 0x18 altered since Dec 18).
- **The stock window's captured blocks, each for itself (review 1, Q3: not a
  rate):** night Dec 17-18 (channel 1) 1 in 3,046; Dec 19 06:00-17:13 (channel
  11) 2 in 3,351; stock night 2 0 in 3,182; the 39.6 min before the reload 0.
  Sum 3 in 9,579. Two wedges; two more wrong reads inferred from logs in about
  21 uncaptured hours.
- **The control build's exposure, recounted:** fourteen captured nights
  (Dec 3-4 to Dec 16-17, 112 files): 44,679 reads of 0x0800 with the stick
  associated (41,496 + 3,183); reads of 0x0820: 90,409 + 6,937. Its
  wrong-read count (0) is still the long test's.
- **The swap (observed):** before it associated on channel 11, 8.5-9.1
  beacons/s, 0x0884 = D5 04 00 00, 0x0E08 = 00 28 BF 00, RF 0x18 = 0x0040B.
  Module files and tools on the Pi equal to the repo (sha256). Installed
  08:39:16; reload 08:39:48; USB reset; firmware 08:39:52; authenticated
  08:39:58; associated 08:39:59; activated 08:40:03; the five services active
  and none restarted; no failed unit; the same five warning lines of the
  journal as on Dec 17. Registers: 0x0884 = D5 04 00 00, 0x0E08 = 2A 28 90 03,
  0x0800 = 0x83040000, 0x0900 = 0, 0x0824 = 0x80390004, RF 0x18 = 0x0740B;
  0x001D 0x41 x2, 0x21, 0x31. MODE_AG 0x0F401 then 0x07401 at init. The first
  13.3 min of the control build after the 08:45 rotation: 0 wrong reads.
- **Two events of `readbacks.py` in the file that holds the reload (set
  aside; inferred; review 1):** the first readback of RF 0x18 after a reload
  (0x07401 against 0x0F401; as recorded for Nov 10, Nov 29 and Dec 17), and
  the first read of 0x0800 = 0x83040000 against 0x82040000 as last written.
  0x0800 is one of the IQ calibration's saved baseband registers
  (rtl8xxxu_core.c:3206-3210): saved at :3222, cleared of
  FPGA_RF_MODE_CCK inside the pass (:3240-3242), written back by
  rtl8xxxu_restore_regs (:3372). The capture holds the save read (0x83040000)
  and the write of 0x82040000, not the write-back; it lost 22 callbacks and
  200 submits in that file, 173 of the submits between raw stamps 1088.50 and
  1089.89 s, where the calibration's transfers lie. After the last init
  transfer seen (1089833808) only the watcher's transfers are in the capture
  until the first config() call, 642 ms later; where the write-back fell is
  not determined (review 1 places the later passes there). The capture of the
  reload of Dec 17 (the other build) shows that write on the wire (raw stamp
  4058205308). My
  brief named the wrong step (the enable of CCK and OFDM at :4280-4282, which
  runs before the calibration) and a wrong file time; the review found both.
  Not a wrong read of the driver on the control build, as far as the files
  show. No push for it.
- **Review 1** (review-brief-1.txt -> review-1.md). Verdicts: C1 holds as
  counts (3,182 includes three reads of the register dump; not a fresh-load
  state); C2 holds (the health summary covers 22:00-08:00 only; the journal
  ends at 08:38:09); C3 holds; C4: arithmetic holds, the pooled rate cannot
  tell; C5 holds; C6: conclusion likely, the stated mechanism does not hold;
  C7 holds as exposure only; C8 holds. Q1: no - the read equals the saved
  value; a reload with a trace on rtl8xxxu_write32 or a capture without lost
  lines would settle it. Q2: the read-modify-writes of 0x0900, 0x0011,
  0x0878, 0x0C04, 0x0C50; the long transfers; the channel-only readbacks;
  reads outside config(); the watcher's six registers. Q3: pooling is not
  legitimate as a rate; the deciding control would be stock nights from fresh
  reloads on the control nights' channel, every night counted whether or not a
  wedge happened.
- **Found and corrected:** the candidate bits for the single-bit test of
  0x0884 were listed wrong on Dec 19 (ERRATA 26): 0x83BF4400 and 0x000004D5
  differ in bits 16-21, 23 and 24, 25, 31, and in bit 14 (harmless with bit
  10). BACKLOG item 3, STATE and the capture README of Dec 19 carry the
  corrected list (dated).
- **Published after the review:** wedge.md: a dated paragraph in the Dec 19
  section ("For the A/B test") and a dated note in "Current monitoring";
  ERRATA 24 (the recount is done) and ERRATA 26; README (a dated bullet);
  BACKLOG items 3 (corrected list, plan for the test after the A/B test), 12
  (8-byte reads of the dump, the stamp wrap, lost lines around a reload) and
  14 (dated note); STATE rewritten. No push: nothing happened that the rules
  want pushed (the test is not at its end).
- **Not done, with the reason:** BACKLOG 3 (the single bits of 0x0884): it
  costs about a minute of link down per cycle, and I kept the control build's
  session free of hand writes for the two nights of the test; planned for
  after the test (BACKLOG 3 has the plan). The reviewer's controls: a reload
  under a trace of rtl8xxxu_write32 (another reload of a session that has just
  begun); stock nights from fresh reloads (would end the control nights'
  schedule): both left open, written into STATE and BACKLOG 14. The 1,407
  long transfers and the 8 channel-only readbacks of the night stay not
  judged. BACKLOG 16 b and the rest of 15: not touched.
- **Slips:** (1) the bit list of Dec 19 (above). (2) Wall-clock times read
  from raw usbmon stamps put the three-hourly dumps at 23:18, 03:46 and
  05:52, and I looked for a cause in the journal before seeing the stamp wrap.
  (3) The brief's code path and file time for the 0x0800 event. (4) Four
  helpers failed on their first run (a stray argument, an argument order
  twice, a comment line in an event file), and the first `reads0824.py`
  counted the dump's 8-byte reads as differing reads. (5) Two raw listings far
  longer than needed. (6) Refused: a chain of mkdir with a cp of a glob, a
  command with a for loop, `sh script.sh` (known). (7) Raw journal lines with
  the AP's and the stick's addresses reached my context three times (a group
  rekeying line, the swap's output, the dmesg lines of `swap-patched.txt`);
  none reached a file of the repo.
- Evidence: ~/wedge-captures/20261220-0830-daily/ (README.txt is the index;
  review-1.md).
- End-of-run check 08:58:47 (from the Pi): associated on channel 11 since
  08:40:03, 8.7-9.2 beacons/s at -36..-40 dBm, pings through wlan0 4 of 4,
  smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 = 0x0390282A, 0x0824 =
  0x80390004, 0x0800 = 0x83040000, 0x0900 = 0, 0x086C = 0x00282800, 0x0838 = 0,
  RF 0x18 = 0x0740B (two passes agree); Pi 08:58:55: up 36 days 18:23, system
  running, the five services active and none restarted, no failed unit, no
  wedge-* unit, three timers waiting; driver file 08be3112... (the control
  build; in memory: `whichmodule.py` 114 of 114 at 08:41). Since the reload:
  no disconnect, no beacon loss (37 health samples, none below 8.0/s).
- Next: STATE "Next run" (Dec 21: stay on the control build, fetch and count;
  Dec 22: the end of the test with a review; then BACKLOG 3). About 225 tool
  calls. GLM quota at the end: 5h window 12 % at 09:14 (it was 0.0 % at 08:30
  and 1.2 % at 08:45). The commit 0dc5385 went out at 09:15:09; a last look
  at the Pi at 09:15:27 (wlan0 up, the five services active, smartlights 200,
  8.7-8.9 beacons/s, pings through wlan0 ok, 0x0884 = 0x000004D5, 0x0E08 =
  0x0390282A, RF 0x18 = 0x0740B). No push to the user.

## 2026-12-23 — repository maintenance and offline recount

- Dec 21 and 22 daily jobs stopped at startup. The user journal shows
  SIGTERM and check.log names Dec 20's transcript in both cases.
  The repository guard now checks the systemd invocation and its own
  transcript. The installed copies remain unchanged pending deployment.
- Applied corrections from the Dec 20 audit. Three bad reads captured,
  two more inconclusive. The 0x0900 transition is unobserved. Recount
  results and commands are in analysis/wedge.md and ERRATA 24, 27–28.
  The Dec 19 association bin included 161 requests after the bad read.
  No new independent review or live Pi experiment in this maintenance pass.
- Mainline f7c98e720cad uses a separate allocation. See analysis/upstream.md
  for the unsent draft and next test. No report sent and no module changed.
- Checked Dec 2 load window durations against `out/callcounts.txt`
  and the scan logs (ERRATA 29). Stock totaled 91 min 14 s. The draft
  now gives each window separately and includes the USB product ID.
- The upstream diff applied in an offline check on copies of the Dec 2
  sources after restoring blank context lines. No ARM build or runtime
  result. Both 6.18 branch headers still showed embedded usb_buf at last
  check. Pending stable queue status is unknown.

## 2026-12-23 — report published and documentation updated

- Florian sent the [linux-wireless report](https://lore.kernel.org/linux-wireless/010201a2a08b67e7-4a732f55-fa42-4db3-8d2c-ef1c4cf793f0-000000@eu-west-1.amazonses.com/)
  at 01:37 UTC (02:37 CET). It starts a new thread linking to Kim’s
  original patch. This supersedes the earlier draft status.
- The archive copy names only the list. Resend showed separate
  deliveries to the list and all three individuals. No maintainer
  response or stable backport is recorded here yet. See the
  [sent body and next test](../analysis/upstream.md).
- The local hourly log at 02:08 CET showed `link_bad=0 services_down=none`.
  Both installed scripts matched `e6a48fb`. The paired watchdog update
  remains pending. No new Pi measurements, deployment or outgoing mail
  by the agent during this documentation update.

## 2026-12-23 — watchdog installed on homesever

- Florian installed `doorpi-check` and `doorpi-agent` at 04:07:53 CET.
  Both files matched commit `b8226b6` byte for byte, were executable
  (mode 755) and passed `sh -n`. All four offline tests passed using
  the installed scripts as input. The systemd units were unchanged.
- The hourly check started at 04:07:54 and finished at 04:08:03 with
  `link_bad=0 services_down=none`. No agent was running during that
  check. Verify the first scheduled daily run at 08:30 separately
  using its transcript, exit status and the systemd journal.
  *[Done in the run below: the check of 09:07:00 saw the run as running
  and stayed out of the way.]*

## 2026-12-23, daily run (08:30 to about 09:25; three days of the control build: 0 wrong reads, no wedge; 0x0900 on the control build; BACKLOG 16 b listed; the capture ring widened to 40 h; one review)

- Start 08:31: STATE, BACKLOG, the journal, WAITING and the inbox read. Inbox empty;
  photodrop nothing new since Dec 19; one Claude-web image of Dec 22 17:18 (a
  token-usage panel: not this project). The uncommitted edits of the night (the
  watchdog installation) were consistent with what this run saw and are committed
  with this entry.
- Fetched the ring first (08:31-08:33): Dec 22 22:00:08 to Dec 23 08:31, control
  build, channel 1. `tools/readbacks.py --carry`: 450,784 control transactions,
  4,374 config() calls, 0 wrong reads by its three rules; 1,437 transfers longer
  than 2 ms (not judged); 3 callbacks and 6 submits lost. Its "1 read of 0x0824
  after a cut HSPI sequence" (file .4) is a lost-lines artefact: the lines of one
  channel change are missing after "write 0824 = 8C390004" and the next read
  returned 80390004. `tools/assocsplit.py`: 3,319 four-byte reads of 0x0800 in
  associated bins, 27 in mixed bins. Six registers against the session's value:
  0 differing (0x0884 0 of 41,222; 0x0E08 0 of 41,223; 0x0824 0 of 7,271; 0x0820
  0 of 7,267; 0x0800 0 of 3,346; 0x0900 0 of 3,346).
- The Pi at 08:36: control build in memory (114 of 114 symbols), kernel
  6.18.50+rpt-rpi-v6, the five services active and not restarted since November,
  no failed unit, no register write since Dec 19 18:08:40. Watcher, Dec 20 09:00
  to Dec 23 08:30 (1,688 lines): 0x0884, 0x0E08 and 0x001D unchanged; only RCR
  changed (844 scans). health.log: 8,625 samples, the beacon-loss counter 0 in
  all, no tx failure. Journal of the three days (16,347 lines): no disconnect, no
  beacon loss, no state change; eight kernel lines "cannot understand ECSA IE
  operating class, 4, ignoring" (Dec 22 17:51:25-26).
- The AP moved from channel 11 to channel 1 on Dec 22 between 18:15:20 and
  18:15:32 without a disconnect (the MODE_AG logger); era E9 added to eras4.py.
  E8 (channel 11, 2.40 days) and E9 (channel 1, 0.60 days): no episode by rule L
  or A; three mild runs of 7.6-7.9 beacons/s in E8 (Dec 20 18:05-18:07, four
  adjacent samples; Dec 21 04:49-04:52, alternating; Dec 22 00:06-00:07, two),
  none with a beacon loss.
- 0x0900 (REG_FPGA1_RF_MODE): 0 in the 24 dumps of Dec 20 09:27 to Dec 23 06:27
  and in 3,346 reads, on the control build; 0x83040000 in the unmodified
  session's dumps from Dec 17 12:27 and in its captured reads. The source
  (`rtl8xxxu_gen1_config_channel`, rtl8xxxu_core.c:1230-1240 of the built module)
  and the capture show the driver rewriting 0x0900 at every channel change with
  what it read (Dec 19: 404 of 404; Dec 22: 378 of 378; after the load of Dec 17:
  125 of 125 at 0). Hypothesis: one read that returned the word last placed in
  the driver's buffer (the 0x83040000 of the write to 0x0800 one transfer
  earlier), written back on Dec 17 between 09:29:54 and 12:27. Review 1: cannot
  tell (the device returning that word would give the same capture; the firmware
  is not excluded; 11 captured hours cannot separate the builds). Written into
  wedge.md as a hypothesis, not counted as a wrong read.
- BACKLOG 16 (b), not reviewed: a sweep of 537 archived capture files for reads
  of 0x0820 other than 0x01000100 (scripts/wrong0820.py, a process pool): 184
  places, 26 distinct. Nine have the write's word (Nov 29; Nov 30 twice; Dec 1
  twice; Dec 2 three times; Dec 19): each is followed by a write to 0x0840 and a
  readback of 0x08B8 with bits 12-19 clear; the readback before showed 0x07 once
  and 0x00 eight times. Seventeen returned an RF readback word with no following
  write to 0x0840: the form the tool sets aside (Dec 2 on both builds under the
  scan load; Dec 4 on the control build).
- Changed on the Pi: `/etc/logrotate.d/usbmon-wifi`, `rotate 8` -> `rotate 32`
  (09:08:32): the capture ring keeps about 40 h instead of 10 h (the soak-mode
  note of Dec 4). The stanza as it was is kept under agent-archive/. Verified from
  the device with one forced rotation at 09:18:08 (the unit's own logrotate call
  with -f): "(rotatecount 32)" at every rename, nothing disposed of, nine rotated
  files kept. Nothing else changed: no reload, no register write, no service
  restarted.
- Review 1 (08:52-08:55; review-brief-1.txt -> review-1.md in the capture
  directory): C1-C10 hold as counted (C7's "three runs" only under the rule that
  allows one normal sample between; strictly adjacent runs: two); H cannot tell;
  Q1 could not tell without the transfers (settled from the capture afterwards);
  Q2 nothing shows a wrong read on the control build; Q4 eras are compared
  within a channel only; Q5 "0 wrong reads" must name its rules (done). After the
  review I found a slip of my own in C3: the totals for 0x0884 and 0x0E08 were
  100 too high in the brief (41,322 each); the reviewer, without a shell, had
  not recounted them. Corrected in the README of the capture directory, STATE
  and wedge.md.
- Watchdog: this run published its invocation in `active-run`, and the hourly
  check of 09:07:00 logged "agent running (last output 0s ago)".
- End-of-run checks from the Pi: 09:03 (`tools/linkcheck.sh`): associated on
  channel 1, 9.5 beacons/s at -40 dBm, pings through wlan0 4 of 4, smartlights
  HTTP 200, the registers at the session's values, RF 0x18 = 0x07401 (two passes
  agree), no wlan0 event in the last 12 minutes. 09:19 (pistate.sh, after the
  forced rotation): the five services active, wlan0 connected on channel 1, the
  registers unchanged, the live capture file growing.
- Not done: upstream replies (curl is refused for the agent: a setup request in
  STATE); the router log for Dec 16 (WAITING.md); BACKLOG 15, 2 iii, 16 (a).
- Slips: listed in the README of the capture directory (among them a dump's head
  printed the BSSID and SSID into my context; three listings far too long).
- About 185 tool calls. GLM quota at the end: 5h window 20.1 % at 09:21 (0.1 % at
  08:30), weekly window 23.9 %. No push to the user: no wedge, no wrong read, no
  overturned claim.

## 2026-12-23, wedge run (17:08 to about 18:20; a "wedge" that was none: an outage upstream, the Pi's watchdog falling back to the vendor driver, and a reboot of the Pi; the control build restored; one review)

- Start 17:08 (the hourly check of 17:08:04: link_bad=1). STATE, BACKLOG, the journal,
  WAITING and the inbox read. The Pi at 17:09: up 25 minutes, wlan0 connected on channel 11,
  the transient monitor units gone; the vendor driver rtl8192cu was bound (found at 17:19).
- Evidence copied first (17:11-17:12): the capture ring of Dec 22 about 22:45 to Dec 23
  17:11, the three logs, the logger's two event snapshots, the journals of both boots, the
  watchdog script (`~/wedge-captures/20261223-1708-wedge/`; README.txt is the index).
- The event, from the journal and the capture (observed): 16:24:04 "eth0: Link is Down",
  16:24:05 beacon loss. On the control build the stick associated with the repeater and a
  third BSS of the SSID, was thrown off by both, and sent 206 probe requests and received
  1,872 broadcast and 113 unicast transfers in the four minutes after the loss. The unit
  wifi-watchdog counted the gateway unreachable eight times (16:25:15 to 16:34:19): it
  reloaded rtl8xxxu at 16:28:06 and 16:29:21, moved the rtl8xxxu modprobe file aside and
  loaded rtl8192cu at 16:30:37 ("going back to rtl8192cu"), and reloaded that at 16:31:45
  and 16:33:02. eth0's link returned 16:34:03; the stick associated with AP-P at 16:34:52,
  on channel 11. An outage upstream, consistent with a router restart (inferred).
- The Pi's previous boot ended without a clean shutdown: its journal stops at 16:42:16, it
  lived on to about 16:43:26 (health rows, capture), the kernel started 16:43:46, journald
  logged "corrupted or uncleanly shut down". The cause cannot be told (the watchdog's own
  reboot and an orderly reboot are excluded by the records).
- With rtl8192cu the logger writes "beacon/s=-": that driver reports no beacon counter to
  the station dump. The beacons arrived (9.27 beacon-length receive transfers a second in
  the capture) and pings passed: the check's rule read twenty such samples as a bad link.
- The control build's session Dec 20 08:39:48 to Dec 23 16:28:06 ended by the watchdog's
  reload. Its last day, 08:35 to 16:28 (eight files, 472.0 min): 0 wrong reads by the three
  rules in 3,616 config() calls; 0 in 2,596 four-byte reads of 0x0800 in associated bins;
  0x0884, 0x0E08, 0x0824, 0x0820, 0x0800 and 0x0900 at the session's value in 79,380 reads;
  era E9 (0.92 days) no episode by rule L or A; the journal of the day no wlan0 event before
  the outage. Of the session's 79.8 h, 18.4 h were captured.
- Restored 17:34:41-17:35:01 (`scripts/restore-control.sh`): the modprobe file moved back,
  the vendor stack removed, rtl8xxxu loaded again: authenticated and associated at the first
  attempt, address after 10 s, 9.1-9.4 beacons/s from 17:35:55, the control build in memory
  (114 of 114 symbols). The three monitor units recreated at 17:37:50-17:39 (the dump
  timer's first calendar spec was rejected; corrected). No register written.
- Review 1 (17:51-17:57; review-brief-1.txt -> review-1.md): the facts hold as worded after
  it. Completed or corrected by it: a second association with the repeater; the channel
  change of AP-P is no sign of a restart; the old boot outlived its journal; the new boot's
  journal clock ran 64 s behind until the time sync; my sentence on the two EVENT lines of
  the reloads did not hold as worded (they are reads inside a reload: set aside); "frames"
  are completed receive transfers; the register values after a load are init-table values
  and were the same under the vendor driver; the limits of the count (18.4 of 79.8 h, 1,232
  transfers not judged, about 28,300 watcher reads among the 0x0884 and 0x0E08 counts). Its
  Q3 (did the beacons arrive with the vendor driver?) was decided afterwards from the
  capture. All applied to the README, wedge.md, STATE and BACKLOG.
- End-of-run checks from the Pi: 18:09 (tools/linkcheck.sh): associated on channel 11,
  9.2-9.4 beacons/s at -32 dBm, pings through wlan0 4 of 4, smartlights HTTP 200, the
  registers at the session's values, RF 0x18 = 0x0740B (two passes agree), no wlan0 event in
  the last 12 minutes; 18:09 (pistate.sh): rtl8xxxu bound, the modprobe file in place, the
  five services and the three monitor units active, no failed unit. The hourly check of
  18:07:00 logged "agent running".
- Changed in the repo: wedge.md (a table row of the recount; the section "Dec 23, wedge
  run"; dated notes in "Current monitoring"), STATE, BACKLOG 1 (step 0) and 14, WAITING
  (the router log request now covers Dec 23 too).
- Not done: the watchdog's rule on the Pi (a proposal under "Setup requests": a router
  outage of about six minutes makes it replace the control build); upstream replies (curl
  is refused); BACKLOG 15, 2 iii, 16 (a). Not writable from this permission mode: the
  global notes (`~/.claude/CLAUDE.md`, the doorpi bullet) say the watchdog logs only
  while eth0 is plugged in and the capture keeps about 4 h; the complete sentence is in
  STATE under "Setup requests".
- Slips: in the README of the capture directory (among them the Pi's IPv6 addresses in
  avahi lines reached my context once; one listing of 400 lines).
- About 180 tool calls. GLM quota at the end: 5h window about 15 % at 18:10 (0.1 % at
  17:08), weekly window about 27 %. One push to the user at about 18:10 (no wedge; the
  outage; the watchdog's fallback; the reboot; restored; the open question on the watchdog).

## 2026-12-24, daily run (08:30 to about 10:00; the Pi stopped three times in the night: cause not known; sessions 2 and 3 of the control build counted, 0 wrong reads; monitors made persistent; a reset-register logger installed; two clean reboots; one review)

- Start 08:31: STATE, BACKLOG, the journal, WAITING and the inbox read. Inbox empty;
  photodrop and the Claude-web folder nothing new since Dec 22. The Pi at 08:31: up
  9:36 (kernel start Dec 23 22:55:26), rtl8xxxu bound, link healthy on channel 11, the
  three transient monitor units gone with the stop, the last dump that of 21:27.
- Evidence (08:38 to 08:42; `~/wedge-captures/20261224-0830-daily/`): the boot that
  began Dec 23 16:43:46 wrote its last records at 22:45:09 (journal), 22:45:24
  (watcher), 22:45:41-42 (capture) and 22:45:55 (logger: 9.3 beacons/s, -32 dBm);
  nothing unusual in its last hour. Two boots followed whose journals end at 74.7 s
  and 39.5 s; in the boot that lived the driver loads at kernel time 76.3 s. No
  kernel message of storage, USB or crash kind in five boots. journald's "uncleanly
  shut down" stands in the boot after three of the four stops of Dec 23 and in none
  after the clean reboots of this run (0 of 2); ext4's "orphan cleanup" appears after
  clean reboots too. Cause: not known.
- Session 2 (Dec 23 17:34:49 to the stop; four files): 0 wrong reads by the three
  rules in 3,040 config() calls (the flagged read is the first RF 0x18 readback after
  the load); 0 differing reads of six registers after the load (52,213 reads); 1,622
  four-byte reads of 0x0800 in associated bins; watcher 123 lines with only RCR
  changing; three dumps with 0x0900 = 0; no episode by rule L or A (620 samples).
  Session 3 (22:57:08 to 08:41; nine files): 0 wrong reads in 3,038 config() calls;
  3,048 four-byte reads; 24,601 reads of six registers, 0 differing; no episode
  (1,166 samples).
- Power-management words read through /dev/mem (read-only): 0x00 and 0x10 both
  0x0000706d, 0x1C 0x00000122, in the boot after the night's last stop and after
  clean reboots alike; 0x20 read 0x00001000 at 08:51 in that boot and 0x00000000
  after the clean reboots (09:41, 09:48). Names and bits not established (no source
  here): published as a hypothesis the review marked "cannot tell".
- Changed on the Pi: `tools/pi-units/` (new in the repo) with five unit files and
  `rstslog.py`, installed by `tools/pi-units/install.sh` (checksums equal). The
  register watcher, the MODE_AG logger and the three-hourly dump are persistent units
  since 09:07. The first unit of the MODE_AG logger had an ordering cycle (a unit a
  target wants gets an implicit "Before=" that target): its start job was dropped at
  the first reboot with no journal line; fixed with `After=multi-user.target` and
  verified by the second reboot. `wifi-rstslog` logs the words at five offsets at
  every boot. Two clean reboots, 09:10 and 09:19 (calibration, verification).
- Review 1 (09:33 to 09:37; review-brief-1.txt -> review-1.md): the counts hold; C2
  was the wrong way round as worded; ext4's orphan cleanup is no sign (checked
  afterwards on journald's message); the 195 s floor for watchdog resets is wrong; the
  Pi 1 has no voltage detector; the register names came from memory and are probably
  wrong (0x20 against 0x10). All applied to the README, wedge.md, STATE and BACKLOG.
- End-of-run checks from the Pi: 09:22 (tools/linkcheck.sh): associated on channel
  11, 8.8-9.0 beacons/s at -32 dBm, pings through wlan0 4 of 4, smartlights HTTP 200,
  the registers at the session's values, RF 0x18 = 0x0740B (two passes agree); the
  control build in memory (114 of 114). 09:48: up 29 min, nine units active, no
  failed unit.
- Changed in the repo: wedge.md (two table rows of the recount, the section "Dec 24,
  daily run", a dated note in "Current monitoring"), STATE, BACKLOG (item 14 and new
  item 18), WAITING (a power-cycle request), tools/pi-units/.
- Not done: the cause of the stops (BACKLOG 18); upstream replies (curl is refused);
  BACKLOG 15, 2 iii, 16 (a); the journal of homesever (not readable from this mode).
- Slips: in the README of the capture directory (three listings too long; the ring
  left out of the first fetch; two running sums wrong until re-added; one IPv6 prefix
  in my context through a line cut at 140 characters; a helper's misdescribed origin).
- About 240 tool calls. GLM quota at the end: 5h window 41 % at 09:48 (0.2 % at
  08:30), weekly window about 41 %. One push to the user (the stops, the state now,
  the request).

## 2026-12-25, daily run (08:30 to about 10:00; session 4's first 23 hours counted: 0 wrong reads; two beacon-rate episodes; a window of a weaker signal; one review)

- Start 08:31: STATE, BACKLOG, the journal, WAITING and the inbox read. Inbox empty;
  photodrop and the Claude-web folder nothing new. The Pi at 08:32: up 23:13 (kernel
  start Dec 24 09:19:00), rtl8xxxu bound, link healthy on channel 11, nine units
  active, no failed unit; 0x001D = 0x21 and byte 0x1E = 0x3E, unlike Dec 24 09:22.
  The hourly check of 06:08 had logged "Pi unreachable over Ethernet (1)".
- Evidence (08:34 to 09:10; `~/wedge-captures/20261225-0830-daily/`): the ring (32 files,
  144 MB), the logs and the journal of the boot. Session 4 (Dec 24 09:20:49 to Dec 25
  08:34:31; 20 files, none with a gap of 2 s or more inside): 0 wrong reads by the three
  rules in 9,820 config() calls; 229,083 reads of six registers, 0 differing; 7,367
  four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and eight
  dumps; the watcher's 550 lines with 0x0884 and 0x0E08 constant; the beacon-loss
  counter 0 in 2,787 rows; the journal without a disconnect (6,242 lines).
- Two beacon-rate episodes, Dec 24 19:37:35 to 19:43:35 and 19:45:35 to 19:52:05 (rule
  A; lowest 6.2 and 6.8/s; beacon loss 0; signal unchanged): the first since Dec 15.
  In the capture the completions that carry one beacon each (441 or 442 bytes) fell
  from a mean of 524 per minute to 428, and the other transfers fell too.
- A window of a weaker signal, Dec 24 23:29:05 to Dec 25 01:26:35: the logger's signal
  -50 dBm (against -36 to -32), the beacon rate unchanged, no disconnect. The
  beacons' PHY status byte 5: 0x5x until 23:29:00, 0xcx from 23:29:05, back to 0x5x
  between 01:26:46 and 01:26:47. 0x001D: an excursion of exactly 50 samples at
  00:28:09 to 00:28:59; 0x21 from 01:26:50 on; no change at the fall. Byte 0x1E: 0xCE
  to the dump of 21:27, 0x3E from 00:27. An earlier window of weak rows: Dec 23 12:30
  to 16:22, before the router's outage.
- The check of 06:08: sshd logged the connection closed before authentication at
  06:08:24; the Pi's logger, watcher, capture and minute timer ran on without a gap;
  no Ethernet link event. Three such lines in 592 checks.
- BACKLOG 18 (a): a subagent (sonnet, read-only) found no source that names the
  power-management registers on homesever or on the Pi; the device tree names the
  region only. The word at offset 0x20 read 0 at 23 min and at 23.2 and 24.1 h of
  uptime.
- Helpers of this run: stampgaps2.py, journalgaps.py, signalruns.py, signaldays.py,
  rxbins.py, phybins.py, byte29edge.py, eras7.py. Four of them failed or misled on
  their first run (a wrong wrap constant and a filter for short stamps; the first
  stamp counted twice; two argument errors); all caught before anything was written
  into the repo, one of them by the review.
- Review 1 (from 09:11; review-brief-1.txt -> review-1.md): C1 (the count) holds with
  corrections of wording; C2 (the episodes) does not hold as worded (the fall of the
  beacons 10 to 24 %, not 17 to 33; the other transfers fell too; the episode lines
  missing from the cited file; a second beacon form left out); C3 (a) holds and
  tells little, (b) cannot tell, (c) holds; C4 holds, the check's label is wrong (an
  SSH failure); C5: names not established. All applied to the README of the capture
  directory, wedge.md, STATE and BACKLOG.
- Nothing changed on the Pi. End-of-run checks from the Pi: 09:12 (linkcheck):
  associated on channel 11, 8.7-9.2 beacons/s at -32 to -34 dBm, pings 4 of 4,
  smartlights HTTP 200, registers at the session's values, control build in memory
  (114 of 114); 09:24: up one day, nine units active, 9.0-9.3 beacons/s.
- Changed in the repo: README (one sentence), wedge.md (a table row, the section
  "Dec 25, daily run"), STATE, BACKLOG (items 13, 14, 18, new 19), WAITING (a
  question about the router's surroundings; the router's log for Dec 24-25).
- Not done: the cause of the two episodes and of the weak window; a check by frame
  control (the frame is not in the text capture); upstream replies (curl is refused).
- Slips: four listings too long; two refused commands (shell variables; awk with
  printf).
- About 215 tool calls. GLM quota: 5h window 13 % at 09:00 (0.2 % at 08:30), last
  reading of the run. One push to the user (the count, the weak-signal window, the
  question).

## 2026-12-26, daily run (08:30 to about 10:00; session 4's next 24 hours counted: 0 wrong reads by the tool's rules; one differing read of the agent's dump tool; the signal weak for most of two days; 0x001D changes at :27 to :29 of weak hours; a scan-cache logger installed; two reviews)

- Start 08:31: STATE, BACKLOG, the journal, WAITING and the inbox read. Inbox empty;
  photodrop and the Claude-web folder nothing new. The Pi at 08:31: up 1 day 23:12 (kernel
  start Dec 24 09:19:00), rtl8xxxu (control build) bound, nine units active, no failed unit.
  Channel 11, 8.9 to 9.1 beacons/s at **-48 dBm** (against -32 to -34 on Dec 25), beacon loss
  0; the registers at the session's values; 0x001D = 0x31 (0x21 on Dec 25), byte 0x1E = 0x3E.
  The hourly checks since Dec 25 09:07 all normal (24).
- Evidence (08:34 to 09:35; `~/wedge-captures/20261226-0830-daily/`): the ring (32 files,
  156 MB), the logs, the journal of the boot, a labelled table of NetworkManager's scan cache.
  The rest of session 4 (Dec 25 08:34:31 to Dec 26 08:35:34; 21 files, the first split where
  the old fetch's live copy ended; no gap of 2 s or more inside a file): 0 wrong reads by the
  three rules in 10,247 config() calls; 237,200 four-byte reads of six registers (watcher,
  driver and dump tool): those judged returned the session's value except one; 7,683
  four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and eight dumps; the
  beacon-loss counter 0 in 2,881 rows; the journal without a disconnect (7,282 lines).
- The one differing read (0x0820 = 80390004 in usbmon-wifi.log.2.gz at raw 2755.18 s): first
  taken for a capture artefact, then, after review 1, for a possible wrong read. It was made
  by the agent's own three-hourly dump (rfread.py, over RF 0x31 to 0x34, at about 06:27:19);
  between its submit and the completion paired with it the capture holds no line of any
  device. Review 2: from the tool's read order the completion is inferred to belong to a later
  read of 0x0824 across a hole of about 158 ms (n=1); the dump's own table shows the right
  value for the register. Published as an inference.
- Not judged: 4,024 transfers longer than 2 ms (most of them slow reads of the watcher and
  the logger; 2,095 long reads of the six registers returned the session's value), 8 reads
  without a completion line, lines lost in holes. The parser's 55 unpaired lines are a lower
  bound; 25 lie in the minutes of the previous run's fetch (whether it caused them: not shown).
- The signal: weak (-44 to -58 dBm against -36 to -32) from Dec 25 09:38 to 17:43, strong to
  Dec 26 01:36, weak to 05:36, strong for 13 minutes, weak from 05:50 on; the beacon rate
  unchanged in every run. Byte 5 of the beacons' PHY status switched form at four edges in
  the capture. Cause not known.
- 0x001D: 28 changes in session 4 since Dec 25 00:28:09, 18 at :27:51 to :29:43 of the
  hour: 10 of 16 weak hours, 0 of 32 strong hours (three weak blocks). No host write covers
  the byte in the capture (86,360 reads). Three changes within 10 s of a step of the signal;
  five edges without.
- An hourly receive burst: at least 1.5 to 3.7 MB in ten seconds at about :29 in 22 of 23
  hours, weak or strong. A stake-out at 09:28 to 09:30 saw wlan0 receive 3.45 MB and send
  2.8 KB, no socket and no process: broadcasts of the access point's network, source not
  known.
- New on the Pi: `wifi-bsslog` (read-only; `tools/pi-units/bsslog.py`): one line per
  NetworkManager scan with the signal of every BSS it holds (labels only, no scan asked for),
  since 09:33:57; verified active, first line 09:34:12. No register write, no reload, no
  reboot. Not yet seen across a reboot.
- Review 1 (09:03 to 09:07): C1 holds, the loss figure is wrong; C2 cannot tell; C3 holds as
  an observation (the ranges wrong, the two snapshots compare nothing); C4's counts hold, five
  statements around them wrong; C5 no download. Review 2 (09:21 to 09:24): F1 holds; D1 an
  inference by the tool's read order; D2 holds with two limits; D3's numbers hold, two of its
  explanations not; the count's sentence rejected and rewritten by the reviewer. All applied
  to the README of the capture directory, wedge.md, STATE, BACKLOG and WAITING.
- End-of-run checks at 09:35 (linkcheck, state): associated on channel 11, 8.7 to 9.3
  beacons/s at -48 dBm, pings 4 of 4, smartlights HTTP 200, the registers at the session's
  values, RF 0x18 = 0x0740B, ten units active, no failed unit.
- Slips: seven refused commands; a brace group left open in the fetch script (nothing was
  streamed until the rerun); the connected address let into one evidence file (masked
  afterwards); two wrong clock conversions of one read before the right one; five helpers
  wrong or failed on their first run; five listings too long; a typo in STATE (a reboot
  time), caught at once.
- About 215 tool calls. GLM quota: 5h window 13 % at 09:22 (0.1 % at 08:30). Two reviews.
  One push to the user.

## 2026-12-27, daily run (08:30 to about 09:45; session 4's last day counted: 0 wrong reads by the tool's rules; the weak signal is that of the CCK frames only and survived a module reload; the session ended by that reload; one review)

- Start 08:31: STATE, BACKLOG, the journal, WAITING and the inbox read. Inbox empty; photodrop
  and the Claude-web folder nothing new. The Pi at 08:31: up 2 days 23:12 (kernel start Dec 24
  09:19:00), rtl8xxxu (the control build) bound, nine units active and the tenth writing, no
  failed unit. Channel 11, 8.9 to 9.0 beacons/s at -48 and -50 dBm, beacon loss 0; the registers
  at the session's values; 0x001D = 0x21, byte 0x1E = 0x3E. The hourly checks since Dec 26 10:08
  all normal (23).
- Evidence (08:33 to 09:05; `~/wedge-captures/20261227-0830-daily/`): the ring (32 files), the
  logs with `bss.log`, the journal of the boot; health.log had turned over at 00:04 (5 MB), so
  its older part was fetched by a second tar and both were joined. The last day of session 4
  (Dec 26 08:35:34 to Dec 27 08:33:49; 21 files, the first split where the old fetch's live
  copy ended; no gap of 2 s or more inside a file): 0 wrong reads by the three rules in 10,349
  config() calls; 237,022 four-byte reads of six registers, 0 differing, 7 without a completion
  line; 7,684 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and eight
  dumps; the beacon-loss counter 0 in 2,877 rows; the journal without a disconnect (6,732
  lines); no episode since Dec 24 19:52. Set aside: 9 channel-only RF readbacks, 7 cut-HSPI
  reads. Not judged: 4,681 transfers.
- The signal: strong from Dec 26 09:37:07 to 11:53:07 only; weak before (since 05:50) and after,
  to the end of the run; 11 single rows at -24 to -28 dBm and one at 0 inside the weak periods.
- The scan cache (`bsscmp.py`, new): 27 lines of the strong block against 244 weak ones. The
  BSSes that only scans update moved by 0 to 4.6 points; the connected BSS by 14 (its cached
  value mostly restates the station signal). By the journals' authentication lines
  (`ssidlabels.py`, new) AP-P, AP-R1 and BSS-3 carry the home network. *[Dec 29: the scan logger's
  labels that stood here are network identifiers (weekly audit of Dec 27): replaced by the
  pseudonyms of wedge.md.]*
- The capture by frame class (`phyforms.py`, new): two strong files (Dec 25 evening; Dec 26
  10:00 to 11:15) against three weak files (Dec 26 night, Dec 26 afternoon, Dec 27 morning).
  The CCK frames' reported level (the beacons: PHY byte 5 = 0x55/0x57 against 0x65, 0xc7,
  0x67; the logger -32/-34 against -48/-50) differs by about 14 dB; the frames that are not
  CCK read the same to within 2 dB (unicast HT -30 to -24 dBm, a band that may be a ceiling;
  6 Mbit/s broadcasts -62). In the weak file no beacon has the strong form before, inside or
  after the 16 scan windows.
- The dumps by class (`dumpdiff.py`, new): 11 strong, 13 weak; no word or RF register the same
  in every dump of a class and different between the classes.
- The reload test (`pi-reload-test.sh`; predictions in its header): at 08:56:48 to 08:56:53,
  with -48 dBm before, the driver removed and loaded again; associated 08:56:59; -48 dBm in 15
  of 16 samples of the next four minutes. Two authentication attempts went unanswered before
  the third. Control build in memory (114 of 114 symbols). **Session 4 ended here (71.6 h;
  71.2 h of it counted, Dec 29); session 5 runs from 08:56:53.**
  *[Dec 29, weekly audit of Dec 27: a reading was left out here. The scan of 08:56:57 (age 2 s),
  between the load and the association, listed the access point at 87 %, about -33 dBm; and
  the figures of the frame classes and of the dumps above did not match the saved outputs.
  Corrected in wedge.md, BACKLOG and WAITING; ERRATA 30 and 31. The entry's own words stay as
  written, except the scan labels, which are network identifiers and were replaced.]*
- 0x001D: 29 changes in the 24 hours, 9 at :28 to :29 of the hour (Dec 27 00:28 to 07:28) and
  20 at other minutes; 1 of 285 scans followed by a change within 10 s; no host write covers
  the byte. The hourly burst: between :28:18 and :29:16 in 24 of 24 hours, 335 to 3,810 KB.
- Review 1 (09:06 to 09:09): C1 holds with gaps; C2 does not hold as worded (single strong
  rows; the morning was already weak): corrected; C3 holds numerically (n = 1 strong block);
  C4's bit meanings of byte 5 do not hold for this chip: not claimed; C5 holds but is too
  narrow (the mailbox words 0x01D0 to 0x01DC separate the classes: the driver's signal reading
  for the firmware); C6 holds (n = 1; "module reload with USB reset"); C7, C8 hold. S1 does
  not hold as written (CCK against OFDM, a possible ceiling, the sender inferred): rewritten.
  S2 cannot tell. S3 holds. S4 not supported as the likely cause: a hypothesis, with five
  controls named. All applied to the README of the capture directory, wedge.md, the top
  recount table, README.md, STATE, BACKLOG and WAITING. After the review: a second pair of
  files (another strong block, another weak block) gave the same picture (not reviewed).
- End-of-run checks at 09:20 (linkcheck, state): associated on channel 11, 8.9 to 9.2 beacons/s
  at -48 dBm, pings 4 of 4, smartlights HTTP 200, the registers at a load's values, RF 0x18 =
  0x0740B, ten units active, no failed unit.
- Slips: five refused commands (a trailing `echo rc=$?`, shell variables twice, a `for` loop,
  heredoc python the second time); a wrong bit index in the first PHY parser (4,096 of 40,511
  beacons by length); a wrong slice of the dump names (every dump a minute before its real
  time: the classes looked plausible); the wrong PHY byte for non-CCK frames in the first
  run; a list file with a mistyped path; an Edit of STATE that swallowed a heading (repaired at
  once); four listings too long (the whole `bss.log` through the verify script among them).
- About 200 tool calls. GLM quota: 5h window 9.5 % at 09:02. One review. One push to the user.

## 2026-12-28, daily run (08:30 to about 09:45; the Pi stopped again on Dec 27 and the home network moved to channel 6; sessions 5 and 6 of the control build counted: 0 wrong reads by the tool's rules; one read of 0x0E08 flagged and set aside; one review)

- Start 08:31: STATE, BACKLOG, the journal, WAITING and the inbox read. Inbox empty; photodrop
  and the Claude-web folder nothing new. **The Pi at 08:31: up 16:58, kernel start Dec 27
  15:33:20** (it had run since Dec 24 09:19:00): it stopped again. rtl8xxxu (the control build)
  bound, the modprobe file in place, ten units active, no failed unit. **Channel 6** (2437 MHz),
  6.0 to 6.3 beacons/s at -34 to -40 dBm, beacon-loss counter 52; the registers at a load's
  values; 0x001D = 0x21, byte 0x1E = 0xCE. The hourly checks since Dec 27 09:08 all normal (24).
  The reset log's line of the new boot: the word at offset 0x20 = 0x00001000.
- The stop (`~/wedge-captures/20261228-0830-daily/`, out/stop-evidence.txt): the old boot's last
  records journal 15:30:06, logger 15:30:38 (9.0 beacons/s, -32 dBm, loss 0), capture 15:30:46;
  no kernel line since the reload of 08:56:59; the watchdog's last run normal. The new kernel
  start 15:33:20.4; journald "corrupted or uncleanly shut down". The word at offset 0x20 reads
  0x00001000 in this boot (60.67 s, 61,086.96 s): it read 0 in the eight readings of the boot
  before (after clean reboots) and 0x00001000 after the last stop of Dec 23.
- The channel: four BSSes of the home network (AP-P, AP-R1, BSS-2 and BSS-1; pseudonyms since
  Dec 29) read channel 11
  in the old boot's lines and channel 6 from the new boot (the connected one at its first scan,
  about 15:35:07 true time). The stop and the change lie within four minutes.
- Evidence (08:34 to 08:50; scripts/fetch-stop.sh, one script for the stop and the day): the ring
  (32 files and the live one), the logs, the journals and kernel logs of both boots. Three files
  split at their boundaries (splitafter.py, cutline.py); all counting passes in one helper
  (passes.py: 34 outputs in 20 s).
- Session 5 (Dec 27 08:56:53 to 15:30:46, channel 11; seven files, no gap of 2 s or more inside a
  file): 0 wrong reads by the three rules in 2,380 config() calls in the five files after the
  reload; the two earlier files (session 4's last eleven minutes, the reload, session 5's first 63
  minutes): 657 calls, one EVENT (the first RF 0x18 readback after the load, set aside), six NOTE
  lines inside the reload. Six registers: 69,091 four-byte reads, 11 differing (ten inside the
  reload and the read of 0x0E08 below); 0x0900 = 0 in all reads and three dumps; the beacon-loss
  counter 0 in 788 rows; no disconnect in 1,855 journal lines; no episode by rule L; one of two
  or three samples at 7.2 to 7.4/s by rule A at 09:35.
- **One read of 0x0E08 flagged outside a reload** (about 13:57:10; file time 722.64 s of
  usbmon-wifi.log.15.gz): the callback line is complete and shows 00 28 28 28, the bytes of
  0x086C, the next register the driver reads; flight 731 µs; the lines of the following nineteen
  transfers are missing from a hole of 12.6 ms (two lines in it). The watcher's sample of 13:57:11
  and every later read returned 0390282A; the dump of 15:27 too. My inference: the driver's code
  received the session's value (a read of 0x28282800 would have been written back and stayed);
  the tool sets the read aside by its rule. Review: logical, but it cannot be decided from these
  files.
- Session 6 (Dec 27 15:35:14 to Dec 28 08:34:19, channel 6; fifteen files, no gap): 0 wrong reads
  by the three rules in 7,401 config() calls; 168,767 four-byte reads of six registers, 0
  differing; 0x0900 = 0 in all reads and five dumps; no disconnect in 4,393 journal lines; 52
  beacon losses. The logger's beacon rate: hourly median 5.9 to 6.1 in every hour, weak or
  strong; rule A flags 1,975 of 2,035 healthy samples, rule L shows no episode. Era E14 of
  eras8.py.
- The signal on channel 6: in a strong file the beacons' byte 5 in the 0x57 to 0x5d forms, in a
  weak file the 0x65 to 0x69 forms; unicast frames that are not CCK -30 to -26 dBm in both. The
  other BSSes of the scans moved by 0 to 4.1 points (33 weak, 66 strong lines). The mailbox words
  separate the classes in eight dumps, as before.
- 0x001D: session 5 eight changes (two at the reload), session 6 28 changes in 17 hours, nine at
  :28 to :29. The burst at :28 to :30 in 7 of 7 and 17 of 17 hours, on channel 6 as on channel 11.
- Review 1 (09:04 to 09:08): C1 holds; corrected: C2's count (eight readings, not eleven), C4's
  NOTE lines (six) and the first 63 minutes of session 5, C5's 0.113 s and the second line of the
  hole, C6's total (168,767), C8's 0 to 4.1 points and the 6 Mbit/s broadcasts inside scans, C9's
  eight changes and 7 of 7 hours, S2's count; C3 had left out the three other BSSes that moved:
  taken in; C5's inference and S3: cannot tell: published as hypotheses. All applied to the README
  of the capture directory, wedge.md, the recount table, README.md, STATE, BACKLOG and WAITING.
- End-of-run checks at 09:10 (linkcheck, state): the Pi up 17:37, kernel start Dec 27 15:33:20;
  control build in memory (all known symbols agree, 09:35); associated on channel 6, 5.2 to 6.2
  beacons/s at -40 dBm, pings 4 of 4, smartlights HTTP 200, the registers at a load's values, RF
  0x18 = 0x07406, ten units active, no failed unit. No register write, no reload, no reboot.
- Slips: two refused commands (a chain with `cd` and variables); three figures wrong in the brief
  (the reviewer found them); three listings too long (a boot's kernel lines, a journal's tail read
  as its head, the whole state file).
- About 175 tool calls. GLM quota: 5h window 16.5 % at 09:10. One review. One push to the user.

## 2026-12-29, daily run (08:30 to about 09:50; the weekly audit of Dec 27 applied first; session 6 counted on: 0 wrong reads by the tool's rules; one differing capture value; the turns of the signal lie at clock minutes that recur; one review)

- Start 08:30: STATE, BACKLOG, the journal, WAITING, the inbox and the audit of Dec 27 read. Inbox
  empty; photodrop and the Claude-web folder nothing new. **The weekly audit of Dec 27 (ten
  points) had not been applied by the run of Dec 28**: its points came before the day's work.
  The Pi at 08:31: up 1 day 16:58 (kernel start Dec 27 15:33:20), rtl8xxxu (the control build)
  bound, the modprobe file in place, nine units active and `wifi-bsslog` writing, no failed unit.
  Channel 6, 5.5 to 6.3 beacons/s at -50 dBm, beacon losses 128; the registers at a load's
  values; 0x001D = 0x21, byte 0x1E = 0xCE. The hourly checks since Dec 28 10:08 all normal (23).
- The audit's points, all applied (ERRATA 30 to 32): (1) the scan labels are network identifiers:
  replaced by the pseudonyms of wedge.md (AP-P, AP-R1, BSS-1 to BSS-5) in wedge.md, STATE, the
  journal and the audit file itself (which quoted them and an address fragment); the scan logger
  writes salted labels since 09:11:24 (the salt stays on the Pi; the mapping is
  `~/wedge-captures/label-map.md`). (2) The dumps of Dec 27: strict test 0 words; 16 words with
  no value seen in both classes; the mailbox words separate by range only. (3) The figures of the
  frame classes and of the other BSSes: corrected (one BSS left out; 4 dB; 16 dB; 2.5 h). (4) The
  reload of Dec 27: the scan of 08:56:57 (87 %) put next to it; "survived" taken out of the
  heading; reviewed again. (5) WAITING: rewritten with the corrected periods and the reviewed
  wording; the test of the router restart has a criterion; "71.2 h counted of 71.6". (6) The
  register dump is not read-only: description corrected in the repo and in the unit file on the
  Pi; the user is asked to choose; the read of Dec 26 06:27:19 connected to the tool. (7) README
  and the sentence of Dec 26: "by the tool's rules" and the limits. (8) 4,681 = 4,677 + 4. (9)
  Two inferences of Dec 26 reworded; the window :28 to :29 marked as drawn around the data.
  (10) Already resolved by the rewrite of "Next run" on Dec 28.
- Evidence (08:32 to 08:40; `scripts/fetch-daily.sh`): the ring (32 files and the live one), the
  logs with `health.log.1`, the journal of the boot since Dec 28 08:20, the kernel log. The file
  that was the live copy of Dec 28 split where that copy ended (`splitafter.py`; 246,548 lines).
- Session 6 (Dec 28 08:34:19 to Dec 29 08:32:31, channel 6; 21 files, no gap of 2 s or more
  inside a file): 0 wrong reads by the three rules in 10,006 config() calls; 7,396 four-byte reads
  of 0x0800 in associated bins; 234,985 four-byte reads of six registers, 1 differing (below);
  0x0900 = 0 in all reads and eight dumps; the beacon-loss counter 52 to 128 (76 beacon losses
  in 2,876 rows); no disconnect in 6,554 journal lines; no episode by rule L (E14: 4,911 healthy
  samples). Set aside: 11 channel-only RF readbacks, 4 cut-HSPI reads of 0x0824. Not judged:
  4,364 transfers by `suspects.py` (4,363 longer than 2 ms by `readbacks.py`, 1 without a
  completion line); 5 reads of the six registers without a completion line (`readsmany.py`); the
  tool's 87,817 "overlapping control transfers" (86,940 in four files): not looked into.
- **One differing read of 0x0E08** (about Dec 28 08:35:05, raw stamp 3961.402823 s of the split
  file; in the first minutes of the previous run's fetch): the first read of a channel change
  (REG_TX_AGC_A_CCK1_MCS32, rtl8xxxu_regs.h:1138; read and written back,
  rtl8xxxu_core.c:1517-1520), flight 2.6 ms, callback line complete and showing 00000000; a hole
  of about 20 ms after it, among the lost lines the submit of a 4-byte write whose callback lies
  2.6 ms after; the watcher read 0390282A 53 ms later and every read since. The same form as the
  read of Dec 27 13:57:10 (n=2). My reading (the driver's code received the session's value):
  the review, cannot tell, as the lost write's register and value are not in the capture.
- The register dump in the capture (`dumpwrites.py`, new; the first run saw no write because it
  matched `Ci:` only and writes are `Co:`): six dumps of Dec 27 to 29, each 193 reads of 0x0824,
  192 of 0x0820, 192 of 0x08B8 and **577 writes of 0x0824 within ten seconds**, no scan on.
- The signal on channel 6, a second pair of files: beacons' byte 5 in the 0x57 to 0x5d forms in
  25,608 of 27,498 (strong file) and in the 0xc3 to 0xc5 forms in 25,632 of 26,679 (weak file);
  unicast medians -29 and -28 dBm. The other BSSes (57 weak against 79 strong lines): four
  within 0.8 points, BSS-3 +6.9, BSS-4 -2.7, the connected BSS +11.5. Limits (the review): the
  files differ in time of day, scan windows (27 against 17) and frames at -70 dBm or below
  (12,825 against 372); BSS-3's difference may be the time of day.
- **The turns of the signal lie at clock minutes that recur** (`transitions.py`, `scantrans.py`,
  `turnrate.py`, new): blocks of at least ten minutes, Dec 24 09:21 to Dec 29 08:32: 18 blocks,
  17 turns; 10 at :27 to :38; **7 of the 8 turns from weak to strong there, 1 outside**. The
  nightly turns recur (weak from 01:27 on Dec 28 and 01:37 on Dec 29; strong again from 05:37 on
  Dec 26 and Dec 28). The stick's scans: no association shown (7 of 17 turns within 120 s after a
  scan against 26 of 79 control moments). The hourly burst comes at :28:26 to :29:32 (22 of 23
  hours; none at 23:28), and 12 of the day's 30 changes of 0x001D lie at :27 to :29: not an
  independent sign. Hypothesis only: something in or near the network acts hourly around :27 and
  :37.
- The scans are not evenly spread: 14, 23, 1, 1, 7, 16, 4, 5 and 5 scan starts an hour on Dec 29
  from 00:00, and none from 08:34:47 to 09:09:02. For the table of the labels the run asked
  NetworkManager for one scan at 09:09:02 (the cache had held one BSS for half an hour).
- Review 1 (09:17 to 09:21): C9 and C10 hold as written. C1 holds; corrected: 5 reads without a
  completion line (not 4), 86,940 (not 82,940), 4,364 by `suspects.py`. C2: (a) holds, (b)
  cannot tell, (c) n=2 as a count. C3 holds (193 reads of 0x0824); under CLAUDE.md the unit is
  of the `wedge-*` class. C4 holds; the comparison is confounded. C5: figures hold, confounded.
  C6: counts hold; Dec 26 went weak at 01:44:06 (not 01:37); "no turn inside a scan or within
  10 s" not supported (the logger samples every 30 s); the 0x001D changes are no independent
  evidence. C7: (a) does not hold as written: the rows of the four minutes after the reload read
  -48 in 5 and -50 in 3 (my "15 of 16" was copied from Dec 27), and the line "a minute later" is
  the same scan; (b) holds; (c) cannot tell. **C8 does not hold as computed**: the last weak
  block is censored, channel 6 has 3 turns to strong, and a moment spread evenly over the hour
  contradicts the clustering at :27 and :37: the criterion was rewritten (restart between :40
  and :15; 1 turn outside those minutes in 54 hours of weak signal). All applied to wedge.md,
  README.md, ERRATA, STATE, BACKLOG and WAITING.
- Changes on the Pi: `bsslog.py` with salted labels installed (checksums equal on both sides),
  `wifi-bsslog` restarted at 09:11:24 (the device's own log: "logger start", then a line whose
  six labels match the old ones value for value); the Description of `wifi-regdump.service`
  corrected (one line; no restart); one scan asked for. No register write, no reload, no reboot.
- End-of-run checks at 09:18 (linkcheck, state): the Pi up 1 day 17:45, kernel start Dec 27
  15:33:20; control build bound; associated on channel 6, 5.2 to 6.1 beacons/s at -50 dBm, pings
  4 of 4, smartlights HTTP 200, the registers at a load's values, RF 0x18 = 0x07406, ten units
  active, no failed unit.
- Slips: four refused commands (`echo rc=$?`, shell variables twice, `git -C`, `mv` with a glob,
  a `for` loop); **one awk over raw health rows printed the associated address into my context
  once** (not written anywhere); a first `transitions.py` counted single rows as blocks (40
  false changes) and counted the last block as ended; a first `scantrans.py` classed every moment
  as "other"; `dumpwrites.py` saw no write until it accepted `Co:`; a sed cut a sentence of
  BACKLOG.md in two (repaired at once); three Edit calls did not match a paragraph of BACKLOG
  (a replacement helper with exact text was written); two figures of the brief were wrong before
  the review saw them (25,418; 229 of 241) and three after (the review).
- About 225 tool calls. GLM quota: 5h window 23 % at 09:13. One review. One push to the user.

## 2026-12-30, daily run (08:30 to about 11:05; session 6 counted on: 0 wrong reads by the tool's rules; the turns of the signal counted over the whole record; the hourly burst in part decoded; the station changed access points three times; one review)

- Start 08:30: STATE, BACKLOG, the journal, WAITING, the inbox and the audits read (none newer
  than Dec 27). Inbox empty; photodrop and the Claude-web folder nothing new. The Pi at 08:31:
  up 2 days 16:57 (kernel start Dec 27 15:33:20), rtl8xxxu (the control build) bound, the
  modprobe file in place, nine units active, no failed unit. Channel 6, 5.8 to 6.1 beacons/s
  at -36 to -40 dBm (a strong block by the rule), beacon losses 185; the registers at a load's
  values; 0x001D = 0x21, byte 0x1E = 0x3E. The hourly checks since Dec 29 10:07 all normal.
- Evidence (08:32 to 08:33; `scripts/fetch-daily.sh`): the ring (32 files and the live one),
  the logs with `health.log.1`, the journal of the boot since Dec 29 08:20, the kernel log.
- Session 6 (Dec 29 08:32:31 to Dec 30 08:32:27, channel 6; 19 files, no gap of 2 s or more
  inside a file): 0 wrong reads by the three rules in 4,885 config() calls; 3,579 four-byte
  reads of 0x0800 in associated bins; 204,314 four-byte reads of six registers, none at
  another value than the session's, 5 without a completion line; 0x0900 = 0 in all reads and
  eight dumps; the beacon-loss counter 128 to 185; no disconnect in 6,900 journal lines; no
  episode by rule L (E14: 7,791 healthy samples). Not judged: 4,268 transfers by
  `suspects.py`; 1,325 overlapping control transfers: not looked into.
- The signal in the 24 hours: weak to 09:40:01, strong for 41 minutes, weak to Dec 30 01:27:32;
  then strong 01:28 to 02:48, weak 02:49 to 03:10, strong 03:11 to 04:32, weak 04:32 to 05:38,
  strong 05:39 to 08:14 (rows mostly -40), weak from 08:14. Four turns to strong (one at :27 to
  :38), three to weak (one).
- **The turns over the whole record** (`healthmerge.py`, `turns-eras.py`, new): the logger's
  rows of every capture directory joined, Nov 12 to Dec 30 (136,699 stamps; 132,269 with a
  signal): 74 blocks, 72 turns; the first weak block began Nov 25 23:57:04. Turns to strong:
  35, 14 at :27 to :38; before Dec 24, 6 of 23 there (26 %; tail 0.31); from Dec 24, 8 of 12
  (tail 0.0006). Turns to weak: 37, 10 there. So the minutes describe Dec 24 to 30, not the
  record: ERRATA 33; WAITING and BACKLOG reworded.
- **A nightly hour**: 10 of the 72 turns lie between 01:14 and 01:54 on eight days (the review:
  cannot tell; with the hour picked out of 24 the tail is 0.019).
- **Schedules of the router's log** (`turnsessions.py`, `turndevices.py`, new): no turn within
  three minutes of a slot of the two 8-hourly clients (2 of 73; 2.1 % of the rows by chance);
  33 events of the log within ten minutes of the 26 turns inside its span against 24.4 expected.
- **The hourly receive burst** (`burstforms.py`, `pi-burst-sniff.py`, `sniffsum.py`, new):
  37 bins of 300 KB or more; about 1,300 QoS data transfers of 1,606 bytes an hour, unicast by
  the descriptor, security 4, consecutive sequence numbers, no PHY status on 92 %. My reading
  of the morning (the access point sending to another station) was withdrawn: bit 0 of RCR
  is clear (review), so the frames are addressed to the Pi. A passive listener on wlan0
  (09:27:20 to 09:32:21) saw the burst of 09:29: 1,505 frames of 1,514 bytes, 2,225 KB,
  ethertype IPv4 with source, destination and protocol all zero: no valid IP packet; the
  kernel's IP header errors fit about 1,300 an hour. What sends them or makes them: not known.
  A second listener with header details (10:33 to 10:36) missed the burst (it came at about
  10:29:45).
- **The station left its access point three times by its own decision** (after the count;
  not reviewed): 09:02:42 to another BSS of the home network (scan logger 09:02:46), 09:03:15
  back, 10:46:09 during the run's read of the whole journal. The capture file of 08:45 to
  10:00: 0 wrong reads in 711 config() calls. Cause not known. *[Corrected Dec 31: twice. The
  line of 10:46:09 is the sudo entry of this run's own journal search (its command text holds
  the pattern); ERRATA 34.]*
- A third pair of files on channel 6: beacons' byte 5 in the 0x59, 0x5c, 0x5d forms in 24,559
  of 28,145 (strong file) and in the 0x65, 0x67, 0x69 forms in 26,815 of 28,622 (weak file).
- Review 1 (09:02 to 09:07): C1 holds (the reviewer's recount of the per-file config() calls
  as 4,885 is not right: they sum to 4,471 and the carried total is 4,885; the remark that
  only 8 of the 21 dumps belong to session 6 does not fit the dates: session 6 began Dec 27
  15:35 and the dumps run from 18:27). C2: counts hold, not evidence. C3: does not hold as
  written (rows 132,269; 7 of 24 is above chance; the periods differ in channel, build and
  level; the turn of Dec 23 16:34:53 is a reassociation): reworded and recounted without it
  (6 of 23). C4: cannot tell. C5: partly ("no turn within 3 min of a slot"; the slots are 4 to
  58 past the last anchor). C6: holds with limits. C7: counts hold, the inference does not
  (bit 0 of RCR): withdrawn; the frames are the Pi's. C8: "lie near" only. C9: holds. C10:
  partly: the mailbox words are REG_HMBOX (the driver's H2C_SET_RSSI), the time words separate
  by date. C11: does not hold: 76 lines of the class between can be compared. Q12: do not
  publish C3 as stated, C4, C7's inference, C8's "go with". The reviewer's lead: 9 of the 25
  turns since Dec 24 lie 51 to 71 minutes after a slot of client B (3 of 47 before): counted
  in a band of 50 to 72 minutes: 10 of 25. **A test fixed beforehand covers Dec 31 to Jan 6**
  (BACKLOG 19 e).
- Changes on the Pi: none that stays (two passive listeners in memory; four files under /tmp
  with hashed labels). No register write, no reload, no reboot, no scan asked for.
- End-of-run checks at 10:50 (linkcheck, state): the Pi up 2 days 19:16, kernel start Dec 27
  15:33:20; control build bound; associated on channel 6, 4.7 to 5.9 beacons/s at -48 dBm,
  pings 4 of 4, smartlights HTTP 200, the registers at a load's values, RF 0x18 = 0x07406, ten
  units active, no failed unit.
- Slips: **two probes of the packet socket printed address bytes into my context** (the last
  element of the address tuple; bytes 12 to 33 of frames of unusual ethertypes): not written
  anywhere; the first listener's packet-type column prints the hardware type; the first
  `burstforms.py` found no bin (it filtered on PHY status) and its successor had a syntax
  error; `turns-eras.py` first put every turn in hour 08; `turnband.py` first read the wrong
  column; I predicted the second burst 5 s later than the hour before and missed it; a heavy
  journal read on the Pi coincided with the third change of access point; six refused
  commands; six Edit calls did not match.
- About 250 tool calls (at the cap). GLM quota: 5h window 39 % at 10:24. One review. One push
  to the user.

## 2026-12-31, daily run (08:30 to about 09:45; the Pi stopped a fifth time; session 6's last hours and session 7 counted: 0 wrong reads by the tool's rules; the hourly burst has not reached the Pi since the boot; the station changed access points twice on Dec 30, not three times: a retraction; one review)

- Start 08:30: STATE, BACKLOG, the journal, WAITING, the inbox and the audits read (none newer
  than Dec 27). Inbox empty; photodrop and the Claude-web folder nothing new. The Pi at 08:31:
  up 9:21 with **kernel start Dec 30 23:10:30: it had stopped again** (the hourly check logged
  "Pi unreachable over Ethernet" at 23:07:11 and normal at 00:08). rtl8xxxu (the control build)
  bound, the modprobe file in place, nine units active, no failed unit. Channel 6, 5.7 to 6.3
  beacons/s at -50 dBm, beacon losses 28; the registers at a load's values; 0x001D = 0x31, byte
  0x1E = 0xCE.
- Evidence (08:35 to 08:36; `scripts/fetch-stop.sh`, after the model of Dec 28): the ring (32
  files and the live one), the logs with `health.log.1`, the journals and kernel logs of both
  boots, the watchdog's and the rotator's lines.
- The stop: without a clean shutdown (journald's line); the last journal line 23:06:04, the
  last capture line 23:05:45.7, the last logger row 23:05:34 (6.4 beacons/s at -48 dBm); the
  registers at their session's values to the end; no kernel message (the kernel log since 08:20
  ends at 09:03:17, no change of the Ethernet link); the `wifi-watchdog` script took no part;
  the word at offset 0x20 = 0x00001000 again (the reset log holds it for two boots); the home
  network on channel 6 before and after; the clock of the new boot 9 min 1 s behind until its
  time sync. `stopevidence.py` puts it in one listing. Cause not known.
- Session 6 (Dec 30 08:32:27 to the stop; 10 files, no gap of 2 s or more inside a file): 0
  wrong reads by the three rules in 6,591 config() calls; 4,934 four-byte reads of 0x0800 in
  associated bins; 146,287 four-byte reads of six registers, one differing (a read of 0x0E08 at
  about 20:25:28: the bytes of 0x086C in its callback line, a lost callback line before and an
  18.6 ms hole after it; the register held its value; the third of this form); 0x0900 = 0 in all
  reads and five dumps; the beacon-loss counter 185 to 231; no disconnect; no episode by rule L
  (E14: 9,536 healthy samples). The session ran 3 d 7 h 30 min.
- Session 7 (from the boot; 8 files from 23:12:22 to 08:35:34, no gap): 0 wrong reads by the
  three rules in 1,526 config() calls; 1,134 four-byte reads of 0x0800 in associated bins;
  77,957 four-byte reads of six registers, 0 differing; 0x0900 = 0 in all reads and three
  dumps; the beacon-loss counter 2 to 28; no disconnect and no kernel line from 23:23:38.
- **The hourly receive burst has not reached the Pi since the boot.** Dec 30, 09:00 to 23:00:
  13 of 14 hours (none at 20:29; the last at 22:28:43 and 22:28:47: about 1,030 transfers of
  1,606 bytes, 1,460 KB). Since: no bin in the ten minutes of :29 from 23:29 to 08:29; the
  kernel's counter of IP header errors 0 (InReceives 106,034 at 08:56) against 86,330 at 09:37
  on Dec 30. The stick sent six frames of 102 to 172 bytes in the 30 s before the last burst
  and none in the second before it; nine frames in the same 50 s of Dec 31. So no listener ran.
- 0x001D: 27 changes in session 7, 11 at :27 to :29, without any burst.
- The watchdog's log: nine failed checks in four series on Dec 30 (13:31, 18:14 to 18:17,
  18:40 to 18:45, 21:15 to 21:17; the Ethernet link up). Since Dec 20 the journal holds 13 on
  Dec 23, one on Dec 24 and none from Dec 25 to 29.
- The signal: strong 13:37:03 to 21:41:04 of Dec 30; weak from 21:41:34 through the stop to
  08:35:09; no turn on Dec 31. The test fixed on Dec 30: Dec 31, 0 turns, 0 in the band; since
  Dec 24, 10 of 29.
- **A retraction (ERRATA 34):** the "third" change of access point of Dec 30 (10:46:09) is the
  sudo entry of the run's own journal search; the kernel log ends at 09:03:17 with two. The
  station changed access points twice. Marked in wedge.md "Dec 30", STATE, BACKLOG and the
  entry of Dec 30; the lesson about the heavy journal read is void.
- Review 1 (09:00 to 09:05): C1 holds (one support wrong: the reset word for two boots, not
  three). C2 holds for the wifi-watchdog (the hardware watchdog is not ruled out without its
  driver's source; the watcher writes changes only). C3 holds by the tool's rules (its summary
  lines contradict each other about the flagged read; rule A was left out of the brief). C4 holds
  within its windows (the first 13 minutes of the session are in no count). C5 holds (a decision
  of the station cannot be told from a request of the access point). C6: the absence holds
  (n = 10 hours); my two helpers disagreed on the burst's volume: `txbins.py` counted the
  receive endpoint's submits and each sent frame twice. Corrected, the outputs regenerated. C7
  does not hold as written: 7 + 3 + 1 + 1 is 12 (I had widened the band after the data were
  listed). C8 does not hold: the nightly turns of Dec 26, 28 and 29 were to weak; the block
  spans the stop. C9 cannot tell (the cause); the watchdog's whole history since Dec 20 was
  fetched across boots and the script's ping lines saved. C10 holds.
- Changes on the Pi: none that stay (no file written; a few lines of the smartlights program
  were read). No register write, no reload, no reboot, no scan asked for.
- End-of-run checks at 09:14 (linkcheck, state): the Pi up 10:03, kernel start Dec 30 23:10:30;
  control build bound; associated on channel 6, 5.6 to 6.4 beacons/s at -50 dBm; pings 4 of 4
  through wlan0; smartlights HTTP 200; the registers at a load's values; RF 0x18 = 0x07406; ten
  units active, no failed unit. The kernel's counter of IP header errors still 0 at 08:56,
  09:14 and 09:29:48 (112,979 packets received).
- Slips: see the capture's README, section 8 (the helper that counted submits as received bytes;
  a list not re-added; three nightly turns given the wrong direction; the sudo line taken for a
  disconnect before the text was written; `rxburst6.py` run on a new boot with the old kernel
  start; five refused commands).
- About 150 tool calls. GLM quota: 5h window 33 % at 09:30. One review. One push to the
  user (the fifth stop and the question about the evening of Dec 30).

## 2027-01-01, daily run (19:31 to about 21:15; session 7 counted on over 35 hours: 0 wrong reads by the tool's rules; the hourly receive burst is back, but not in every hour; the changes of 0x001D come in weak hours with or without the burst and lie near a burst when one comes; a correction: ERRATA 35; one review)

- Start 19:31: the run began late, with the reason `daily` at homesever's boot (kernel start
  19:31:10). homesever was off from the morning (its hourly checks end at 04:07:09), so the Pi was
  unwatched for 15 hours. STATE, BACKLOG, the journal, WAITING, the inbox and the audits read
  (none newer than Dec 27). Inbox empty; photodrop and the Claude-web folder nothing new. The Pi
  at 19:32: up 1 day 20:21 with kernel start Dec 30 23:10:30: **it had not stopped again.**
  rtl8xxxu (the control build) bound, the modprobe file in place, nine units active, no failed
  unit. Channel 6, 5.8 to 7.6 beacons/s at -40 dBm, beacon losses 123; the registers at a load's
  values; 0x001D = 0x21, byte 0x1E = 0xCE.
- Evidence (19:34; `scripts/fetch-daily.sh`): the ring (32 files and the live one), the logs with
  `health.log.1`, the journal of the boot since Dec 31 08:20, the kernel log, the evidence files.
  At 20:33 the two newest capture files again (`late.tgz`).
- Session 7 (Dec 31 08:35:34 to Jan 1 19:34:24; 29 files, no gap of 2 s or more inside a file):
  0 wrong reads by the three rules in 12,446 config() calls (the carried total); 9,283 four-byte
  reads of 0x0800 in associated bins; 330,496 four-byte reads of six registers, 0 differing;
  0x0900 = 0 in all reads and 12 dumps; the beacon-loss counter 28 to 123; no disconnect and no
  kernel line in 8,198 journal lines; no episode by rule L (E15: 5,321 healthy samples). With
  Dec 31's part the session has 13,972 config() calls.
- **The hourly receive burst is back, but not in every hour.** None to Dec 31 13:27; then 13:28:36,
  14:28:42, 14:28:52, 15:28:28; none from 16:28 to 04:28 (13 hours); every hour from 05:29:00 of
  Jan 1 to 19:29:18 (15 of 15). The kernel's counter of IP header errors read 0 at 09:29:48 of
  Dec 31 and 24,967 at 19:34:08 of Jan 1. In the 24 bins: 25,324 completed receive transfers of
  one form (1,550 bytes, one packet each, unicast, QoS data, TID 0, AES, aggregated, HT; 1,907
  with the PHY-status bit). Every frame has drvinfo_sz 4, so the capture holds no byte of the
  frames' addresses; the bit the source calls `pam` is 1 in every unicast transfer of those files
  and 0 in every broadcast and multicast transfer. No timer or cron job of the Pi runs hourly.
- **None at 20:29**: the capture to 20:33 (no bin of 100 KB or more after 19:29:28), the kernel's
  counter (24,967 at 20:32:47) and a passive listener (20:23:55 to 20:31:25: 4,904 frames) agree.
  The listener had nothing to listen for, as on Dec 30. A selective listener was left as the
  transient unit `wifi-burst-listen` (read-only): version 1 from 20:37:49; after the review
  version 2 from 20:55:23 to about 07:38 of Jan 2 (at most 6,000 frame lines, salted labels, `iw`
  in a background thread).
- **0x001D**: 41 changes in the window. By hour and by the signal's class: 8 weak hours without
  the burst, 8 changes at :27 to :29 (in six of the hours); 5 weak hours with it, 9; 6 strong
  hours, none. In hours with a burst the ten such changes lie 50 s before to 29 s after the
  start of its bin. The review's controls: with the burst bins moved by whole hours, fewer
  changes lie near them than at the true times, in each of three windows (the largest count of
  24); within the minute band 5 of 10 lie within +-20 s of the bin's start against 2.3 expected.
  The capture's clock against the watcher's: 15 changes seen in both logs lie within a second.
  Fixed for new data: in hours with a burst, more than 2.3 of 10 such changes within +-20 s.
- The signal: eight turns since Dec 31 00:00 (11:37:40 to strong, 13:27:10, 17:43:40, 23:45:10;
  05:53:11, 11:53:11, 13:27:11, 17:55:11); weak to about 19:27:41, then -40 dBm. The test fixed
  on Dec 30: Dec 31, 4 turns, 1 in the band; Jan 1 to 19:34, 4 turns, 0 in the band; since Dec 24,
  11 of 37. A fourth pair of files on channel 6: the beacons' byte 5 in the 0x5x forms in the
  strong file (25,268 of 27,052) and in the 0x6x forms in the weak one (25,555 of 27,257); the
  frames that are not CCK at -28 and -27 dBm.
- The watchdog: one failed check on Jan 1 (12:06:43; reachable again at 12:08:10) with the radio
  link up.
- **A correction (ERRATA 35)**: the readback tool's per-file lines are calls per hour; the Dec 30
  clause about their sum was wrong, and that run had dismissed the reviewer's correction of it.
  Marked in STATE and BACKLOG.
- Review 1 (20:43 to 20:47): B1, B2, B3, B5, B7, B8, B9 and B10 hold (B3's earlier 14 hours are
  not in these files; B9 is one pair of files; B10 the radio link only; a row's range
  corrected). B4: the reading of the code holds, "cannot be read from it" did not: `pam` was
  decoded and the sentence replaced. B6: (a) and (b) hold ("8 in 8" are in six of the hours);
  (c) went beyond the data: the two controls were run and the text rewritten. B11 did not hold as
  written: the listener was stopped, corrected and restarted. The two checks of Q3 were run (the
  hour-shift control; the capture's clock against the watcher's).
- Changes on the Pi: `~florian/wedge-tools/burstlisten.py` and its log; the transient unit
  `wifi-burst-listen` until about 07:38 of Jan 2; small test files under /tmp. No register write,
  no reload, no reboot, no scan asked for.
- End-of-run checks at 20:59 (`scripts/pi-endcheck.sh`): the Pi up 1 day 21:49, kernel start Dec
  30 23:10:30; control build bound; AP-P on channel 6, 5.6 to 6.3 beacons/s at -36 to -40 dBm;
  pings 4 of 4 through wlan0; smartlights HTTP 200; the registers at a load's values; RF 0x18 =
  0x07406; eleven units active, no failed unit. The kernel's counter of IP header errors 24,967
  at 20:59:50.
- Slips: see the capture's README, section 9 (a wrong sentence of Dec 30; four helpers that fail
  after Dec 31; a helper built on a wrong premise; two sentences of the first draft overturned by
  the review; a listener with three faults; first runs of new helpers).
- About 215 tool calls. GLM quota: 5h window 20 % at 20:58. One review. One push to the user
  (the burst is back, not in every hour; the question about the hourly device; 35 more hours
  without a wrong read).

## 2027-01-02, daily run (16:09 to about 17:15; session 7 counted on over 21 hours: 0 wrong reads by the tool's rules; the hourly receive burst caught by the listener: identical frames addressed to the Pi, 1,500 zero bytes each, with the access point's address as source; byte 0x1E joins the register watcher; one review)

- Start 16:09: the run began late again (homesever was off from after its check of 04:07:18 until
  16:09:45). STATE, BACKLOG, the journal, WAITING, the inbox and the audits read (none newer than
  Dec 27). Inbox empty; photodrop and the Claude-web folder nothing new. The Pi at 16:10: up
  2 days 17:00 with kernel start Dec 30 23:10:30: **it had not stopped again.** rtl8xxxu (the
  control build) bound, the modprobe file in place, nine units active, no failed unit. Channel 6,
  5.6 to 6.3 beacons/s at -40 dBm, beacon losses 180; the registers at a load's values; 0x001D =
  0x21, byte 0x1E = 0x3E.
- Evidence (16:17; `scripts/fetch-daily.sh`): the ring (32 files and the live one to 16:17:22),
  the logs with `health.log.1` and `burst-listen.log`, the journal of the boot since Jan 1 19:20,
  the kernel log, the evidence files.
- Session 7 (Jan 1 19:34:25 to Jan 2 16:17:22; 18 files, no gap of 2 s or more inside a file):
  0 wrong reads by the three rules in 11,048 config() calls; 7,967 four-byte reads of 0x0800 in
  associated bins; 215,861 four-byte reads of six registers, two differing (reads of 0x0820 set
  aside as unconfirmed: an RF readback word in the capture line and the rest of the channel change
  missing, twice in one file); 0x0900 = 0 in all reads and seven dumps; the beacon-loss counter
  123 to 180; no disconnect and no kernel line in 5,959 journal lines; no episode by rule L (E15:
  7,807 healthy samples). With the earlier parts the session has 25,020 config() calls.
- **The listener's log** (`burstlisten.py` version 2, Jan 1 20:55:25 to Jan 2 07:37:26;
  `burstlsum.py`): 13 groups of large IPv4 frames: nine single MDNS frames and four bursts
  (04:28:52, 1,721 frames; 05:28:48, 1,082; 06:28:52, 1,477; 07:30:23, 1,038). All 5,318 frames
  are byte for byte the same: 1,514 bytes, Ethernet destination the Pi's own address on wlan0,
  source the address of the access point, ethertype IPv4, 1,500 zero bytes. The kernel's counter
  of IP header errors rose by exactly the number of frames of each burst (+1,721, +1,082, +1,477,
  +1,038) and by 0 around the single frames. Each burst came in three or four groups with pauses
  of 0.4 to 1.7 s; the listener's stamps inside a group show its own speed (the review).
- **When**: no bin from Jan 1 19:34 to Jan 2 04:15 (eight files; the counter 24,967 in every
  heartbeat from 21:05 to 04:25); then in every hour from 04:28 to 15:28 (12 bursts in 19 bins,
  1,502 to 3,547 KB); the counter 43,329 at 16:23 and at 16:57: none at 16:29. In the capture
  17,587 large unicast transfers in the bins, the crc32 and icverr bits clear in all
  (`burstfc2.py`, counted after the review). The beacon rate 5.2 to 8.8/s in the logger's rows
  around the bursts; one beacon loss in the 30 s before the 06:28 burst began.
- **0x001D** (byte 1 of REG_RSV_CTRL): 44 changes in 21 hours, in pairs 2 to 5 s apart. In the 12
  full hours with the burst none at :27 to :29 and 38 at other seconds; in the 8 hours without: 1
  and 4; none within 60 s of a burst bin's start. The rule fixed on Jan 1 could not be evaluated.
  The review: the hours with the burst are 04 to 15 and those without 20 to 03.
- **Byte 0x1E** (byte 2 of the same register): CE, CE, 3E, 3E, CE, 3E, 3E in the seven dumps from
  Jan 1 21:27 to Jan 2 15:27. After the review (a second watcher would have doubled the reads of
  0x001D) the one persistent watcher was changed: `tools/regwatch.py` (001E after 001D) and the
  unit's Description, in the repository and on the Pi (three copies), checksums equal; daemon-reload
  and restart at 16:48:23; its first line at 16:48:26 reads `001D=21  001E=3E`. Ten units active
  afterwards, no failed unit.
- The signal: -40 and -44 dBm all day (1,413 and 231 of 1,955 rows), since Jan 1 19:35:11; eight
  turns by the rule of the test on Jan 2, whose four "weak" blocks hold 298 rows with 20 at or
  below -46 dBm (`blockrows.py`). The test fixed on Dec 30: Dec 31, 4 turns, 1 in the band; Jan 1,
  5, 0; Jan 2, 8, 0; since Dec 31: 17, 1. No pair of files (no weak and no strong block). The
  watchdog: no line of its own since Jan 1 19:20.
- Review 1 (16:35 to 16:38): A1, A3, A4, A5 and E hold; A2's counts hold and its timing does not;
  A6 holds for the times (eight quiet files, not ten; frame counts differ by 3 to 4 per cent); A7
  did not hold as written (one beacon loss before a burst; the other rows reach 27.6 packets/s);
  A8 (i) did not hold (the driver sets RX_FLAG_DECRYPTED without looking at icverr) and (ii) only
  as "the Ethernet source equals the BSSID"; B's numbers hold (the two reads of 0x0820
  "unconfirmed"; two files with tens of thousands of overlaps after lost callback lines: missed
  by me); C's counts hold and its comparison does not; D's counts hold and its turns are not the
  test's phenomenon; F had one fault and was done in the form proposed. The check the review
  asked for on A8 (i) was run: crc32 and icverr clear in all 17,587.
- Changes on the Pi: the watcher's script and unit file (repository and Pi) and its restart at
  16:48:23; the listener's log stays there (archived here). No register write, no reload, no
  reboot, no scan asked for. No listener left behind.
- End-of-run checks at 16:57 (`scripts/pi-endcheck.sh`): the Pi up 2 days 17:46, kernel start
  Dec 30 23:10:30; control build bound; wlan0 connected on channel 6, 5.3 to 6.7 beacons/s at
  -36 to -40 dBm; pings 4 of 4 through wlan0; smartlights HTTP 200; the registers at a load's
  values; RF 0x18 = 0x07406 on both passes; ten units active, no failed unit, no wedge-* unit.
  The kernel's counter of IP header errors 43,329.
- Slips: see the capture's README, section 7.
- About 165 tool calls. GLM quota: 5h window 11 % at 16:50. One review. One push to the user
  (the burst's frames seen; the question about the router's function; 21 more hours without a
  wrong read by the tool's rules).
