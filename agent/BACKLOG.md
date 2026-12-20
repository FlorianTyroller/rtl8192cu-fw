# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

Revised 2026-12-02 (daily run, after its third review of the day). Read
the "Dec 2, daily run" section of `analysis/wedge.md` first. Seventeen
wrong register reads by the driver are known (Nov 6 to Dec 2); each word
is the content of the driver's register buffer from before the read, and
the buffer shares a cache line with the driver's register mutex. A build
with the buffer on a line of its own gave no wrong read under a load
that gave eight on the unmodified driver. By the third review this is a
strongly supported hypothesis, not the cause: item 2 says what is
missing. Two wedges were reproduced under the load and repaired with one
register write each (item 1).

**After the long test (2026-12-16, daily run). Items 1-13 keep their
numbers.** The test's result and its three reviews: wedge.md "Dec 16"
section and `~/wedge-captures/20261216-0830-daily/` (review-1.md to
review-3.md). Twenty wrong reads of the unmodified driver are known now
(three were found in the archives of Nov 25 and Nov 30), ten of them
without the agent's load, all while the stick was associated.

14. **A/B nights: the unmodified module against the control build in
    today's state** (the reviewers' control: the only fair test of the
    rate without a load and of the wedge rate; the old baseline rests on
    captures of which five of ten wrong reads come from windows kept
    because a wedge followed, and the reads cluster). Plan, written down
    before the first night (review 3 asked for that):
    - **Started Dec 17 08:40:27** (daily run; no "no" had come): the
      unmodified module loaded with `restore_stock.sh`; the control build's
      last night before the test was clean (0 wrong reads in 4,217 channel
      changes). Which code is in memory is checked with
      `tools/whichmodule.py` (the two builds share a srcversion; the
      kernel's symbol table matched the stock file at 114 of 114 known
      symbols, at 08:47 and 08:54).
    - Unmodified module on the nights Dec 17-18 and Dec 19-20; the control
      build on Dec 18-19 and Dec 20-21 and after. `restore_stock.sh` at the
      start of a daily run (a reload), `install_patched.sh` at the start of
      the next (a reload). STATE "Stick" names the module that is loaded.
      The daily runs switch after their fetch and checks.
    - Each night: the captured ten hours counted with
      `tools/readbacks.py`; the watcher and the RF logger read as usual.
    - Expected, from the Dec 16 counts: on the unmodified module about 2
      wrong reads a night (one per 1,950 channel changes of wholly
      associated files; the bound from files not kept because a wedge
      followed gives one per 2,600, about 1.6); on the control build 0 in
      thirteen nights. Wedges: the natural rate of the unmodified module is
      uncertain (four in 22 days without a load).
    - Stop rule: after two nights on each module; at the first wedge on the
      control build (evidence against the hypothesis: item 1); when the
      user says no. The Pi is on the control build at the end of the test
      and after any stop; in a stock window it stays on the unmodified module
      through wedge runs too. Every run ends with WiFi and smartlights up
      (the end-of-run check), whichever module is loaded. *[Dec 17: this
      sentence read "at the end of every run", which contradicted the
      schedule above; corrected on the day the test began.]*
    - Wrong if: the unmodified module gives no wrong read in two nights of
      about 4,300 channel changes (then the rate without a load is lower
      than the archives say and the long test's nights mean less by
      themselves), or the control build gives one.
    - **Night 1 (Dec 17-18, unmodified; one review; wedge.md "Dec 18"):**
      1 wrong read and 1 wedge in 22.9 h. The captured ten hours: 1 wrong
      read in 3,046 channel changes with the stick associated (reads of
      0x0800: the unit of the 1,950; 1.6 expected), 0 elsewhere; by
      `readbacks.py`'s grouping (the unit of the "4,300" and of the 55,458)
      4,010. The read (0x08B8 = 0x01BF4000, bracketed by the mailbox code)
      was the wedge of 07:34:31, repaired at 08:35:44 by one write of
      RF 0x18 (no reload; the window goes on until the daily run of Dec 18).
      *[Dec 18: the plan's counts mixed the two counters (ERRATA 24): a
      night has about 3,200 reads of 0x0800, so about 1.7 wrong reads a
      night were expected, 2.5 to 3.4 in two. The "wrong if" clause stands.
      To do at the end: recount the control build's thirteen nights by
      reads of 0x0800 with `configcount.py` (not done: 104 files).]*
      Evidence: `~/wedge-captures/20261218-0808-wedge/`.
    - Cost: a wedge on a stock night is possible; it lasts until the
      hourly check starts the wedge run (at most an hour) and the playbook
      (item 1) repairs it; smartlights are down meanwhile. Announced to
      the user on Dec 16 as an opt-out (WAITING.md).
    - The AP is on channel 1 since Dec 16. The era table while the test
      runs: `eras4.py` in `~/wedge-captures/20261217-0830-daily/scripts/`
      (E6: channel 1, unmodified, from Dec 17 08:40:27; a line per further
      window is to be added at each reload).
    - **Dec 19 (wedge run): the schedule slipped; the second stock night
      ran in the same session.** The daily run of Dec 18 was queued behind
      the wedge run of that day and did not start; the daily run of Dec 19
      did not take place (the hourly check logged nothing between 05:07 and
      15:02). The unmodified module ran on in one driver session, Dec 17
      08:40:27 to the wedge of Dec 19 16:03:54 (55 h 23 min): two wedges
      (Dec 18 07:34: RF 0x18; Dec 19 16:03: 0x0884), both repaired by one
      register write, no reload. Five wrong reads known: three captured
      (Dec 18 07:34:31; Dec 19 about 15:28, harmless; Dec 19 16:03:54) and
      two inferred from the logs (Dec 18 11:18:39, 0x0E08; Dec 18 11:28:51,
      RF 0x18 bits 12-19: review 1 of Dec 19, cannot tell). Captured and
      counted: the night of Dec 17-18 (1 wrong read in 3,046 channel
      changes) and Dec 19 06:00 to 16:03 (2 in 3,351; without the wedge's
      own read: 1): 3 in 6,397 with the stick associated. The capture of
      Dec 18 08:45 to Dec 19 06:00 was never fetched and is gone. Review 1
      (Q3): for the rate count captured hours only, by reads of 0x0800 on
      both sides, and leave the inferred reads out. Decisions taken in the
      run (STATE "Next run"): the unmodified module stays through the night
      of Dec 19-20 (the stock night 2 of the plan, in the same session,
      0x0E08 at 0x00BF2800 and RF 0x18 at 0x0040B); the daily run of Dec 20
      fetches and counts that night and then loads the control build
      (`install_patched.sh`); the control build stays for the nights of
      Dec 20-21 and Dec 21-22 (the daily run of Dec 21 does not switch);
      the daily run of Dec 22 counts both sides and ends the test with a
      review. The stop rule and "Wrong if" stand. The clause "the
      unmodified module gives no wrong read in two nights" did not come
      true (three captured in 6,397 channel changes, at the archives'
      rate); a wedge on the control build would still be evidence against
      the hypothesis. The hourly check found the wedge of Dec 19 with its
      second look: its rule (20 bad samples = 10 min) makes the run start
      10 to 70 min after an onset (16:04 onset; the check of 16:07:39 saw
      too few bad samples; the run began at 17:07).
    - **Dec 20 (daily run): stock night 2 counted, the stock window ended,
      the control build loaded again.** Night Dec 19 22:00:12 to Dec 20
      08:00:11 (the same session, channel 11; 0x0E08 at 0x00BF2800 and RF
      0x18 at 0x0040B, so not the state of a fresh load): 0 wrong reads in
      4,323 config() calls (`readbacks.py`); 3,182 reads of 0x0800 with the
      stick associated; no 4-byte read of 0x0824, 0x0884, 0x0E08, 0x0820,
      0x0800 or 0x0900 differed from the session's value (one review, as
      counts); no wedge, no disconnect, no beacon loss. The unmodified build
      ran Dec 17 08:40:27 to Dec 20 08:39:48 (71 h 59 min). Its captured
      blocks, each for itself (review of Dec 20, Q3: not a rate): night
      Dec 17-18 (channel 1) 1 in 3,046, the wedge's own read; Dec 19
      06:00-17:13 (channel 11) 2 in 3,351; stock night 2 0 in 3,182; the
      39.6 min before the reload 0. Sum 3 in 9,579 (arithmetic): the blocks
      differ in channel, register state and time of day, the first ends at
      its wedge read, and about 21 uncaptured hours with the two inferred
      reads are left out. The control build's fourteen captured nights
      (Dec 3-4 to Dec 16-17), recounted by reads of 0x0800 with the stick
      associated: 44,679 (41,496 + 3,183); its wrong-read count (0) is
      still the long test's. Nights Dec 20-21 and Dec 21-22 run on the
      control build; the run of Dec 21 does not switch; the run of Dec 22
      counts both sides and ends the test with a review. *[Dec 20:
      `tools/readbacks.py` on a file that holds a reload counts the first
      config() reads as events when the capture lost lines of the init -
      Dec 20: the first readback of RF 0x18 and one read of 0x0800, the
      latter the IQ calibration's saved value, whose write-back
      (rtl8xxxu_core.c:3372) is missing from the capture (inferred, review 1:
      likely; the capture of Dec 17 shows that write on the wire). Count
      files that start after a reload, or set those events
      aside with the reason.]* Evidence:
      `~/wedge-captures/20261220-0830-daily/`.
    - A wedge in a stock window: the wedge run follows playbook 1 and does
      not load the control build; the onset, the registers and what
      `readbacks.py` finds before it go into the journal and STATE.
    - To count at the end: the channel changes by association state
      (`configcount.py`, `assocsplit.py`), because the archives' rate of
      one per 1,950 holds for wholly associated files only.
15. **The single low samples: the logger against the Pi's periodic jobs.**
    The gaps between single samples below 8.0/s are mostly 56.0, 86.5 and
    142.5 min (56 + 86.5) in the eras of both drivers (367 gaps with the
    control build: 72, 52 and 22 times; 50 with the unmodified one: 13, 7
    and 3; `~/wedge-captures/20261216-0830-daily/out/lowruns.txt`). A
    detector that fires at a regular period is probably measuring itself
    (CLAUDE.md, Detectors 1).
    **Dec 17, partly done (one review; journal Dec 17; wedge.md "Dec 16"
    section; `~/wedge-captures/20261217-0830-daily/`, scripts
    `scanwindows.py`, `scanbeat.py`, `lowtriples.py`).** Observed in era E4:
    361 of the 559 samples below 8.0/s have a scan in their window (9.1 %
    of 3,977 such windows against 0.6 % of the 31,467 others); of the 387
    single low samples 334 do (213 with the scan starting 25-27 s into the
    window) and 53 do not; they
    cluster where the scan starts 25-27 s into the window, and there the
    next window counts the beacons again (296.6 against 266.9 before and
    224.0 in the low window; n=53): counted late. The gaps are 11, 17 and
    28 scan periods (305.3 s). The dips' onsets are not scan windows
    (8 of 9). Review: the timing holds; the mechanism and "not a property
    of the link" are "cannot tell". Next:
    (a) Offline, from the archived nights: the frame-level check on the
        other scan-caused low samples with a scan-free next window (Dec 10
        00:08:39; Dec 12 02:26:41 and 04:49:11; Dec 13 04:34:12; Dec 14
        03:23:13 and 05:45:43). To try: align the capture to the sample's
        second with the logger's reads of 0x01C4 in it (the file-start
        method of the READMEs is good to about a second). Done for Dec 16
        01:47:15 and 01:42:15 (n=2, by the file start): the beacons were on
        the USB wire during the scan.
    (b) The reviewer's controls: a read-only logger (`wifi-*`) reading the
        station's beacon counter once a second around about 50 scans (lost
        or counted late); one night with bgscan off or at a long interval
        (a NetworkManager change: `wedge-*`; passes if the single lows at
        56/86.5 min vanish and the dips remain); a second receiver; the
        mac80211 source next to the kernel sources (what counts a beacon,
        and what is deferred during a scan).
    (c) The isolated low samples without a scan (53 in E4, rates 7.1-7.9): against
        the Pi's periodic jobs (the capture rotation and its gzip every
        75 min, the three-hourly dump, the daily logrotate run).
    (d) For the A/B nights: judge dips by rule L (two or more low samples
        in a row), and run `scanwindows.py` on each night before quoting a
        count of samples below 8.0/s: an 8.9/s baseline crosses that line
        with a scan in the window, a 9.6/s one does not.
    Later: log the time after the station read in `wifi-calmond.py`; a
    second sampler at another period.
16. **Two old reads.** (a) Nov 25: in
    `~/wedge-captures/20261125-2047-wedge/usbmon-wifi.log.3.gz`
    (19:45:05-21:15:03), what did the stick transmit in the hour before
    the wrong read of 0x0824 at 20:47:19, and was it answered? The AP
    dropped the stick for inactivity 28 s after the read, but 0x0884 and
    0x0E08 had carried the wedged values since about 16:48 and the beacon
    rate had fallen at 18:46 (review 3: cannot tell whether the wedge
    began with the read). (b) For "a wrong read of 0x0820 probably leaves
    bits 12-14 of RF 0x18 clear" (n=1, Nov 29): list every wrong read of
    0x0820 (events 2, 3, 6, 8, 9, 11 and the two of Nov 30) with the
    driver's write to 0x0840 right after it and the next readback of
    0x08B8: in which did bits 12-19 change? Decides what the full-time
    monitors cover in the hours without a capture.
    *[Dec 19: one more, captured (Dec 19 about 15:28: 0x0820 = 0x80BF4000,
    the write to 0x0840 right after it with bits 10-19 clear, the next
    readback 3.6 ms later with the bandwidth bit set; bits 12-19 were
    already 0, so nothing changed), and one inferred (Dec 18 11:28:51:
    0x07 -> 0x00 in the MODE_AG logger). The list is still to be made.]*
17. **Channel 1 (era E5 since Dec 16 03:46:46).** 9.6-9.7 beacons/s against
    8.9 on channel 11; 0 samples below 8.0/s in 4.8 h. Observe for a week:
    medians, dips by the fixed rules (eras3.py), the baseline loss in a
    night's capture (rxint.py), the other beacons of the channel
    (rxforeign.py). The sniffer's fixed channel (11) would have to follow.
    No action before a week of data.
    *[Dec 19: the AP is back on channel 11 since Dec 18 22:50:36 (a channel
    switch announcement, no disconnect). On channel 1 with the unmodified
    module (Dec 18 08:36 to 22:50): median 9.6, no sample below 8.0 in
    1,708. On channel 11 again, unmodified (Dec 18 22:51 to Dec 19 16:03):
    median 8.9, 18 samples below 8.0, 17 with a scan in the window, no
    episode by rule L: as with the control build. Eras in
    ~/wedge-captures/20261219-1707-wedge/scripts/eras4.py (E6: channel 1,
    unmodified; E7: channel 11, unmodified, same session). The sniffer
    would be on its channel again.]*

Soak-mode notes (2026-12-04; the soak ended Dec 16; kept for what is still open in them):
- **An unconfirmed differing read** of 0x0820 on the control build (Dec 4,
  journal; `~/wedge-captures/20261204-0830-daily/README.txt` section 4):
  the word is what the next register read returned 22 ms later and the
  rest of the channel change is missing from the capture, so a mispaired
  callback line is the likely reading; a wrong read of a form not seen
  before is not excluded. Dec 16: ask-opus on it before any count of the
  long test; a rule for `tools/readbacks.py` that tells the two apart
  would need a capture with no lost lines around such a read.
- **The capture ring holds 10 h** (rotation every 75 min since Dec 2
  evening, 8 files kept). A daily readback check sees 10 of 24 h. In a run
  that may change the setup: keep more rotated files (32 would be 40 h,
  3.8 MB each compressed).
- Item 13: 8.3-8.5 beacons/s on channel 6 with the control build, 9.0/s
  since the AP's switch back to channel 11 (Dec 3 20:23; n=1,326 samples
  over 11.1 h).
- **Dec 16, before the review of the long test: the dip of Dec 15**
  (journal Dec 15; `~/wedge-captures/20261215-0830-daily/README.txt`): a
  dip inside a kept capture (14 samples at 6.2-7.9 beacons/s, one
  beacon-loss count). Run `rxslot.py`, `rxprev.py`, `rxpat.py` and
  `rxforeign.py` of `~/wedge-captures/20261206-0908-inbox/scripts/` on
  file `.3` (start "2026-12-15 04:15:06"; first 85 s of the dip) and file
  `.2` (start "2026-12-15 05:30:06") and compare with the third dip
  (README there, sections 3, 7, 10). `rxint.py` windows must not cross the
  TSF wrap (about 05:23:19) and need group frames. For the same review, as
  observations (n=1 each, not reviewed): two extra watcher lines (0x0608
  only) at 05:30:50 and 05:30:55; the dump of Dec 14 21:27 with 13 RF rows
  whose passes disagree (RF 0x18 read 07401, 07402, 0740B) and a low sample
  at 21:27:14; the rotation times of the capture move from day to day.
- **Four dips of the beacon rate since Dec 4** (cause not known; journals
  Dec 5 and Dec 6; wedge.md "Dec 5-6"). The third (Dec 5 23:57:35 to Dec 6
  00:08:35, 4.0-7.4 beacons/s, three beacon losses) and the fourth (Dec 6
  04:31:05 to about 04:32:52, 7.3-8.3) lie in the capture of the Dec 6
  daily run. The third was analysed in the inbox run of Dec 6 (one review;
  `~/wedge-captures/20261206-0908-inbox/README.txt`): the AP's beacon was
  delivered in 47.4 % of the beacon intervals against 91 % before and
  after; the AP's broadcast frames, sent 3.5 ms after each beacon with the
  same sequence counter, arrived as outside and never started before
  3.54 ms after the boundary, also when the beacon was missing; sequence
  numbers: 0.700 consumed but not delivered per interval against 0.245.
  *Inferred (review: cannot tell): the AP sent its beacons and the stick
  did not receive them.* On 70 delivered beacons of that night the PHY
  status is that of a weak frame (cck_agc_rpt 0xE0-0xEB with
  adc_pwdb_X[0] 0x00-0x03 and sq_rpt 0x39-0xA5; 42 in the dip): the beacon
  arrived weak, or the receiver was following a weak transmission of
  another sender - not separated, and not in the published record. Two
  other beacons on the channel (seen in the five-minute scans) were at
  least 19 ms from the AP's slot during both captured dips and passed
  through it three times that night without raising the loss (n=3).
  Helpers for the next dip inside a capture: `scripts/` of that directory
  (beacon lengths 385 and 386; the TSF wraps every 71.6 min). The router's
  event log was requested on Dec 6 (WAITING.md). Dec 16: list the dips
  (onset, length, lowest rate, beacon losses) with the exposure.
- **Dec 6, 12:32 run** (one review; `~/wedge-captures/20261206-1232-inbox/`):
  the router's event log cannot decide the dips (no beacon events; 4 of the
  stick's 10 logins and 2 of its 8 sign-offs logged). By one definition
  (`scripts/dipscan.py`, `erarule.py` there; not reviewed) there are seven
  dips outside reconnects since Dec 2 18:48 - among them Dec 4 17:23 (the
  journal's first dip began there), Dec 4 23:19 and Dec 5 09:56, which no
  daily run listed - and none in 3.07 healthy days on channel 11 with the
  unmodified driver before Dec 2. Item 13 (d)-(f) has the rest.
- **Dec 7, daily run** (nothing reviewed; journal Dec 7;
  `~/wedge-captures/20261207-0830-daily/README.txt`): a fifth dip, Dec 6
  23:00:06 to 23:06:36 (4.4-7.9 beacons/s, three beacon losses, in
  capture file .8): no wrong read, no callback with an error status; the
  received volume did not follow the beacon rate in its first part (437
  KiB in the minute 23:01, the most before 23:07; n=1; not read frame by
  frame). **Control to run when a run may (after Dec 16, or in an inbox
  run): register 0x001D** (byte 1 of REG_RSV_CTRL; bit 4 unnamed) left
  0x21 in three excursions of 8-165 s since Dec 3 20:23 (Dec 4 14:18:30;
  Dec 6 18:21:53; Dec 6 22:57:26, 2.2-2.7 min before the fifth dip).
  Compare every excursion of markers.log (104 since Nov 30;
  `scripts/reg001d.py` there) with the beacon rate before, inside and
  after it, and with as many random times. Result that would disprove an
  association: low rates inside excursions as often as in random windows.
  The eleven excursions of 29 s to 44 min on the night of Dec 3 are the
  first control. Also open from that run: readbacks.py counts 4,643
  "overlapping control transfers" in file .6 (Dec 7 02:15-03:30); Dec
  4's file .8 had 1,468.
- **Dec 8, daily run** (nothing reviewed; journal Dec 8;
  `~/wedge-captures/20261208-0830-daily/README.txt`): no new episode by
  rule L; one of two samples by rule A (Dec 7 21:24:37, 7.2 and 6.9/s),
  not near the 8-hourly clients. **0x001D has read 0x31 since Dec 7
  13:06:52** (after one excursion of at most 33 min from 12:27:31; five
  excursions since Dec 3 20:23 now); byte 0x1E (unnamed) 0xCE since the
  dump of 12:27. The beacon rate's median fell in steps that day (9.0 to
  8.7-8.8 from 10:00, two hours before the first excursion; 8.4 from
  20:00; 8.6 at night), with as many samples below 7.5/s as the day
  before (16 in the equal window of 19.5 h). The control of the Dec 7
  note stands. For Dec 16: list each night's median next to its rule-A
  count, since an absolute line sees more of an 8.6/s baseline than of a
  9.0/s one.
  The "overlapping control transfers" of readbacks.py are inferred from one
  file (n=1, not checked in other files, not reviewed) to be missing
  callback lines in the capture, not transfers in flight: in file .7 of
  Dec 8 (38,522) the transfer "in flight" was 25 min old at the median
  and 52 min at most (`scripts/overlaps.py` there); the overlapping
  submits are the register watcher's six control-IN reads a second and
  the usual traffic, and the tool's own lost-line count does not see
  them. Nothing to do in a daily run; for item 12: a lost-line count
  that sees these, and check Dec 13's file .3 spike (10,180 overlaps;
  covers the 05:14:53 DHCP renewal and the 05:15:42 low run; flagged in
  the Dec 13 audit).
- **Dec 9, daily run** (nothing reviewed; journal Dec 9;
  `~/wedge-captures/20261209-0830-daily/README.txt`): no new episode by
  either rule. **One watcher line with 0x001D = 0x21 at Dec 8 10:05:36**,
  between 0x31 lines 123 s before and 36 s after (otherwise 0x31 since
  Dec 7 13:06:52); **byte 0x1E 0x3E again since the dump of Dec 8
  12:27** (0xCE in the eight dumps of Dec 7 12:27 to Dec 8 09:27), so
  both changed inside one three-hour window. Rates 8.4-9.0/s around the
  line. The night's median 8.7 (8.6 the night before); in the equal
  clock window of 19.5 h 27 samples below 8.0/s against 70. The control
  of the Dec 7 note stands; add 0x1E from the dumps to it (by the
  dumps' times only, three hours apart).
- **Dec 10, daily run** (nothing reviewed; journal Dec 10;
  `~/wedge-captures/20261210-0830-daily/README.txt`): **two new
  episodes by rule A, none by rule L**: Dec 9 09:01:08 (two samples,
  6.3 and 7.4/s) and Dec 9 21:08:09 (five samples below 7.5 inside a
  run of eleven below 8.0/s, 7.1-7.9). No beacon loss, no disconnect,
  no wrong read; 0x0884, 0x0E08, 0x001D and RF 0x18 unchanged; neither
  lies in a capture; neither near a slot of the 8-hourly clients.
  0x001D 0x31 in every watcher line of the day, byte 0x1E 0x3E in the
  eight dumps; medians 8.8 by day and 8.9 at night (the equal clock
  window: 8.9, 41 samples below 8.0/s against 27). The capture files
  are not all 75 min long (.7 68.5 min, .6 81.3 min in the fetch; not
  looked into; item 12). The control of the Dec 7 note stands.

1. **Wedge run playbook** (when the hourly check starts `doorpi-agent@wedge`).
   With sudo, in this order. Evidence before any recovery. Dec 2: both
   repairs were done by hand with the logged tools; the two scripts named
   below have not yet run end to end.
   a. Interrogate with the template `tools/remote-interrogate-1626.sh`
      (on the Pi as `~florian/wedge-tools/remote-interrogate-1626.sh`;
      it prints a gzipped tar) into
      `~/wedge-captures/<date>-wedge/`. Change the journal window in it.
      Copy `/var/log/wifi-calmond/modeag.log`, `markers.log`,
      `scanload.log`, all rotated usbmon files (before rotation removes
      them) and the journal since the last good hourly check.
      `scanstats.py` on the usbmon tail: known wedge = probes sent, no
      `rx_uc`.
   b. Read `regread.py 0824:4 0824:4 0840:4 0884:4 0E08:4 08B8:4` and
      `rfread.py --regs 18:19` (two reads each; they must agree).
   c. **0x0824 (`REG_FPGA0_XA_HSSI_PARM2`) is not 0x80390004** (the value
      of every healthy session): once the evidence is copied,
      `sudo python3 -I /home/florian/wedge-tools/regwrite.py --write 0824:4=80390004 --expect <value read> --log /var/log/wifi-regwrite.log`,
      then `timeout 75 nmcli connection up <the home connection>` and
      watch 90 s (`linkcheck.sh`; `journalctl -k --since -2min | grep -E
      "send auth|authenticated"`). Observed Dec 2 (n=1): authentication
      answered 3 s after the write, after nine unanswered attempts and a
      failed reconnect. `tools/repair0824.sh` does archive, write,
      connect and link check, but with the old value of that day in
      `--expect`: change it or do the steps by hand.
   d. **Else, bits 12–19 of RF 0x18 hold anything but 0x00 or 0x07**
      (`rfread.py 18`, `regread.py 0840:4` = the last word the driver
      wrote, `modeaglog.py --once`): read the register twice outside a
      scan (REG_RCR reads `700060ce`), then
      `sudo python3 -I /home/florian/wedge-tools/rfwrite.py --write 18=<current value with bits 12-19 cleared, e.g. 401 or 40B> --expect <current value> --log /var/log/wifi-regwrite.log`
      and watch 90 s. rfwrite refuses unless two reads agree with
      `--expect`. Observed: Dec 1 02:03 and Dec 2 16:51:36 (n=2, one
      stick): authentication within a second to seconds. `tools/repair.sh`
      archives and does this; its mask was wrong until Dec 2 18:20
      (it would have kept bits 16-19) and the corrected script has not
      run on a wedged stick: check the value it prints before it writes,
      or do the steps by hand.
   e. **Else, or before any reload:** read 0x0884 too (`regread.py 0884:4`,
      twice). **0x0884 not 0x000004D5 → `sudo python3 -I
      /home/florian/wedge-tools/regwrite.py --write 0884:4=000004D5
      --expect <value read> --log /var/log/wifi-regwrite.log`, then
      `nmcli connection up` as in 1c, and watch 90 s.** Observed Dec 19:
      this repaired the wedge of 16:03 in 3 s (n=1); on the healthy stick
      the upper bytes of the wrong word stop the reception by themselves
      (wedge.md "Dec 19"). The register watcher logs 0x0884 at every
      change, so its line `0884=` with another value marks this kind.
      0x0E08 needs no write (0x00BF2800 in it for 28 h 45 min with the
      link working; the provocation ran with it in place). Before anything
      else run `python3 -I tools/readbacks.py --carry --context 16 <rotated
      capture files in order>` here (fetch them first) and read its
      events: which register was read wrong in the last channel changes.
      Other candidates (never tested): 0x086C to 0x00282800 and 0x0838 to
      0. Then `rcrwatch.py --seconds 60` (RCR bit 0), then reload as
      before.
      *[Dec 19: "0x0884 ... (tested once: no effect on a wedge)" was the
      Dec 1 wedge, where 0x0884 was not the fault: corrected. The order
      of the playbook: 0x0824 (1c), RF 0x18 (1d), 0x0884 (1e); a
      reviewer's remark of Dec 19: read RF 0x18 only after the two RCR
      readings that rfread.py now makes by itself (the guard is
      installed, 5 tests, both copies on the Pi synced). Judge recovery
      by the frames of the stick alone (scripts/bulkcount2.py in
      ~/wedge-captures/20261219-1707-wedge/: bulkcount.py of Dec 18
      counted the Ethernet adapter too, ERRATA 25). Not done in that run:
      the waiter trace (the driver was idle between NetworkManager's
      bursts and the mailbox code does not run while unassociated, so
      the condition of the wrong reads cannot recur while wedged).]*
   f. If the capture is running when the wedge is found, arm the waiter
      trace before repairing (`sudo -n sh
      /home/florian/wedge-tools/waitertrace.sh start`), take a clock
      anchor (`sudo -n python3 -I /home/florian/wedge-tools/clockmark4.py`),
      and let the scans of the reconnect attempts run a few minutes
      before `waitertrace.sh stop`: the wedge read itself is then gone,
      but reads under the same conditions are traced.
   g. ask-opus before any result of this playbook is published or pushed.
   h. Never write 0x001D (withdrawn Nov 30).
   *[Dec 18, the playbook run for the wedge of 07:34 (stock night 1; journal
   Dec 18): a. The template's `rfread.py --passes 3` is harmful while the
   driver scans: it interleaved with the driver's RF reads and the driver
   wrote three more values into MODE_AG. Read RF 0x18 only
   (`--regs 18:19`) until the driver is idle. **Next run: make rfread.py
   refuse more than one register unless RCR (0x0608) has bits 6-7 set over
   two reads a second apart, with a test** (the reviewer's Q7), and sync
   the Pi's copy. b. Done (0x0824 healthy twice, RF 0x18 = 0xF7401 twice).
   d. Done by hand: `--write 18=07401 --expect F7401`; authenticated 3 s
   later, on the first attempt after the write (n=1; the third repair of
   this kind; 0x07401 = the session's value, the earlier two wrote
   0x00401). repair.sh is still not run end to end. f. Done: 6.1 min of
   waiter trace during the wedge; the register mutex of the session was
   identified afterwards (0xc2e61928, with the stick associated); no
   waiter on it while wedged, 0 wrong reads in 4,676. The template's
   netdev step prints nothing (braces not expanded in that shell). The
   logger's event snapshot (events/20261218-073517) held the onset's files
   by itself.]*
   i. After a repair without reload the driver session stays; note it in
      STATE. **With the control build running (since Dec 2 17:14) a wedge
      should not occur; if one does, that is evidence against the
      hypothesis of item 2:** keep the capture, the dumps and the trace,
      and do not reload before they are copied.
2. **From hypothesis to cause: the list of the third review (Dec 2
   18:37).** Facts: 17 wrong reads; unmodified driver under scan load
   8 wrong reads and 2 wedges in 92 load-minutes (driver sessions 17
   min and 68 h old at the first wrong read); control build 0 wrong
   reads in 180 load-minutes (38,508 channel changes); a thread queued
   on the register mutex during 14 register reads, 3 of them wrong
   (against 1 of 112,848 without); on the watchdog's mailbox reads 7 of
   25 against 2 of 1,023. The verdict: supported, the shared cache line
   and a write into it during the DMA read; inferred, that the queuing
   thread is the one that writes; not explained, one differing read of
   0x0800 (16:04:41, its next step not in the capture, no thread queued
   within 6 ms); traced, one wedge (16:25); not traced, the other
   (11:31, 0x0824).
   Wrong if: the control build reads wrong at the unmodified rate over
   a comparable load; or the same stick on a host with coherent DMA
   reads wrong.
   (i) **Waiter trace under the control build, same load** (the
       reviewer's deciding control). Done 2026-12-02 18:46-19:31, 45
       min, after the review: 13,980 channel changes in 17:15-19:33, 0
       wrong reads; of 134,082 register reads 11 had a thread queued on
       the register mutex during the flight (+106 to +245 µs into flights
       of 190-370 µs): 0 wrong; of 1,293 mailbox reads 35 had one: all
       returned 0x00 (unmodified module: 3 of 14 and 7 of 25 wrong). So
       threads queue as often on the control build and nothing is lost
       there (`out/waitevents-B2.txt`, `out/mailboxcheck-B2.txt`). Not
       reviewed.
       Repeat when a daily run has an hour to spare: 45 min of
       `wedge-scanload`, `waitertrace.sh start` before it,
       `clockmark4.py` at start, middle and end, `waitertrace.sh stop`
       after; analysis with `tools/waitevents.py` (the register mutex
       is the address on which threads queue right after entering
       `rtl8xxxu_read8`; `tools/functrace.sh 60` finds it).
   (ii) One channel-change counter for all phases: done
       (`out/callcounts.txt` of the Dec 2 capture directory: reads of
       0x0800; it undercounts where usbmon lost lines). A better one
       would count the scans (scan requests) instead.
   (iii) **All times on one clock.** The alignment between the trace
       and usbmon cost the review its trust in the waiter times. Trace
       the kernel functions instead of usbmon's lines: ftrace function
       tracer on `usb_hcd_map_urb_for_dma` (entry = the mapping, after
       the invalidation), `usb_hcd_giveback_urb` (entry = the giveback)
       and `dwc_otg_hcd_urb_enqueue`, together with the waiter probe, in
       one buffer on the trace clock; the outcome of each read comes
       from usbmon by order (the driver's transfers are serialized by
       the mutex). That gives, per read, the mapping, the waiter and the
       giveback without any alignment, and bounds when the DMA data
       arrived. Needs the unmodified module for an hour of load, in a
       run that can repair a wedge (`restore_stock.sh`, item 1).
   (iv) **Cause it on purpose** (reviewer): a test build of the
       unmodified layout with a kernel thread that touches the cache
       line at chosen times relative to the driver's transfers (module
       parameter), so that the harm window can be measured instead of
       inferred. Wrong reads would have to follow at a predictable
       rate; if they do not, the line is not what matters.
   (v) **The 0x0800 read of Dec 2 16:04:41** (reviewer): its word is
       seven transfers old, its flight 1349 µs, no waiter within 6 ms.
       Settled after the review: a capture artefact. usbmon lost the
       callback line of that read and the callback of the read of 0x0884
       four transfers later was paired with its submit; the same pairing
       happened on the control build at 18:59:02 (with the read of
       0x0824). `tools/readbacks.py` applies its rule outside config()
       too since then (49 tests). Nothing to do.
   (vi) **Upstream.** The defect is in rtl8xxxu as such (one buffer for
       all register transfers, returned without looking at the
       transfer's result, in the line of its mutex; kernels before and
       after 6.18 alike). Prepare a patch for linux-wireless once the
       mechanism has its deciding control: at least
       `usb_buf ____cacheline_aligned` (the build of Dec 2), better a
       local DMA-safe buffer per call as `usb_control_msg_recv()`
       provides, and an error return when the transfer fails. Ask-opus
       on the text before sending.
3. **Finish the bit tests** (the reviewer's controls of Dec 1). All on the
   healthy stick with pings, restore in a `finally`, never without a way back:
   bits 12 and 13 alone (0x1040B, 0x2040B), bit 14 alone (0x0440B), bit 14 with
   one of bits 16/17 (0x1440B, 0x2440B), bits 16 and 17 without 14 (0x3040B).
   Hold 0xF440B for at least 10 min: does the stick stay wedged? Repeat the
   provoke-and-recover cycle at least three times at different uptimes.
   Scripts: `exp_modeag.py --bad-mask`, `exp_roundd.py` in the Dec 1 capture
   directory (copied to `~florian/wedge-tools/`). The same for 0x0824: which
   of the bits of 0x800004D5 / 0x80BF4000 break the serial interface?
   *[Dec 19: the same for 0x0884 (wedge.md "Dec 19"). Written by hand into
   the healthy, associated stick, one value per cycle with the write-back
   and `nmcli connection up` after 22 s: 0x83BF4400, 0x00BF4400 (byte 2
   together with 0x4400) and 0x83004400 (byte 3 together with 0x4400)
   stopped the reception each (0 to 5 frames from the stick in 33 s;
   n=1 each), 0x00004400 did not (30 s); the link came back each time.
   Open: which single bits of bytes 2 and 3; the low byte 0xD5 with the
   upper bytes; the same with 0x0E08 at 0x0390282A (it was 0x00BF2800
   throughout); several uptimes and a randomized order. Script:
   ~/wedge-captures/20261219-1707-wedge/scripts/provoke-0884.sh (about
   one minute of link down per cycle; a wedge run may do it).]*
   *[Dec 20: the candidate bits listed here until today (8, 9, 11, 12, 13,
   15 and 24, 25, 31) were wrong (ERRATA 26). 0x83BF4400 and 0x000004D5
   differ in bits 16, 17, 18, 19, 20, 21 and 23 (byte 2 = 0xBF) and 24, 25
   and 31 (byte 3 = 0x83): ten bits to try alone on the healthy value, as
   0x000004D5 | bit. Bit 14 differs too and did nothing with bit 10. Plan
   for the run that does it (after the A/B test, so that the nights of the
   control build run in a session without hand writes): on the control
   build after a reload, with 0x0E08 at its init value; the healthy value
   and 0x00004400 as controls in the same session; the order of the ten
   bits drawn at random with a noted seed; one value per cycle with the
   write-back and `nmcli connection up` as in the script; frames of the
   stick alone (`bulkcount2.py`) as the measure.]*
4. **Automatic repair?** `wifi-modeag-log` has run log-only since Dec 1
   02:30. With the control build a wedge should not occur, so leave it:
   an unattended write is justified only by wedges that happen with the
   control build. Shape if ever: link down for 2 min and 0x0824 or the
   last driver write of RF 0x18 outside the healthy range → one logged
   write as in 1c/1d; never a loop; not without an ask-opus review.
5. **Nov 10 and Nov 25:** their dumps hold 0x0824 values of the two
   wrong-word forms (Dec 2 section). Hypothesis, untested on those days:
   the same fault as Dec 2 11:31, one write of 0x0824 = 0x80390004
   would have repaired them. Nothing to do until such a wedge comes
   with both registers read (playbook 1b reads it).
6. **Why do healthy bits 12–14 of RF 0x18 read 7 after a reload** (Nov 29:
   0x0740B until 18:17)? Half settled: the change to 0 on Nov 29 (21:15) was
   a wrong read of 0x0820. Open: who sets 7 after a reload — the register
   does not hold the init table's 0xF401 (first read after the reload of
   Nov 29: 0x07401) — and whether that matters.
7. **Independent sniffer.** Do the stick's frames reach the air while bits
   14, 16, 17 are set, and do the APs answer? The USB capture cannot tell.
   Firmware and collector exist (`tools/esp32-sniffer/`, `tools/snifferd.py`)
   but were never built: blocked on "Setup requests" in STATE.md.
8. **Onset statistics:** with the v2.2 snapshots, collect the journal around
   each onset. Known: Nov 25 and Dec 1 began with an AP deauthentication
   (reason 4) and the first authentication attempt unanswered in the same
   second; in the provoked tests the AP deauthenticated 20 s and 49 s after
   the transmissions stopped; Dec 2 16:25: link bad 40 s after the wrong
   read, 29 activation attempts unanswered.
9. **Wedge frequency:** count onsets per week. Natural rate Nov 25 to Dec 1:
   three in six days. Under a scan every 5 s on the unmodified driver: two
   in 92 load-minutes (Dec 2).
10. **The :05/:35 ping failures of the reload era** have not recurred in the
   log-only era. Before reading anything into the pattern, check it against
   periodic jobs on the Pi and the router.
11. **Firmware reading to document (unreviewed).** Read from the
   disassembly on 2026-11-30, not published: `FUNC_7C4A`/`FUNC_7C50`
   writes TXPAUSE = 0xFF, saves 0x0878 (`REG_FPGA0_XA_RF_PARM`), 0x0C04
   (`REG_OFDM0_TRX_PATH_ENABLE`), 0x0800 (`REG_FPGA0_RF_MODE`) and
   0x0E70 (`REG_RX_WAIT_CCA`) and rewrites them with bits changed; the
   routine at 0x7D42 sets bits 0 and 3 of `REG_SPS0_CTRL` (0x0011) and
   writes the saved values back. It is called from the TX state engine
   (0x6786), from the beacon-loss area (0x4F6B, 0x4FA1) and from a
   transition helper (0x4AB7). So the firmware switches the RF front
   end and its supply itself; firmware.md calls 0x7D42 a "power-settle
   poll", which is at least incomplete. Check with ask-opus, then put
   it into firmware.md with the register names from rtl8xxxu_regs.h.
   For item 2 it matters less now: the wrong word is the host's.
12. **Capture quality.** usbmon drops about 0.36 % of its text events;
   under the scan load more (0.1–0.5 % of the lines of a file, in
   bursts: the lines after a wrong read are sometimes missing). `cat`
   on a Pi 1 does not keep up at times. A file longer than 4096 s holds
   every stamp twice: a script must unwrap the stamp and find an event
   by stamp *and* data (ERRATA #17 d). Rotation is by size, so files
   overlap snapshots and differ in length (15–75 min). *[Dec 17, observed:
   the capture is rotated by two logrotate runs: the `usbmon-rotate` unit
   every 15 min and the system's daily `logrotate.service`, which includes
   the same stanza (`/etc/logrotate.d/usbmon-wifi`; today 00:55:25-00:55:50,
   and it rotated the capture at 00:55:26: file .7 of the night is 70.3 min
   long). One file a night can end off the 15-minute grid; take file times
   from the "rotated" lines of modeag.log or from the journal.]* If counts from
   the capture matter, say so with the numbers; a faster reader (binary
   usbmon `1b`, or reading through the binary API) would need a tool on
   the Pi — propose it under "Setup requests" before building it.
   *[Dec 20, observed: the three-hourly register dump (`regread.py --dump
   0000:1000`) reads 8 bytes a transfer, so a count of the reads of one
   register must filter by length (three such reads of 0x0800 a night sit
   in `assocsplit.py`'s 3,182: 3,179 reads of 4 bytes). A raw usbmon stamp
   has two places in a file longer than 4096 s: I read three of them as
   23:18, 03:46 and 05:52 before seeing that they were the dumps of 00:27,
   03:27 and 06:27. Around a reload the text capture loses lines in bursts
   (Dec 20: 22 callbacks and 200 submits in a file of 45 min; Dec 17: 0 and
   12): the driver's init is where `readbacks.py` then counts events that
   are not wrong reads (item 14).]*
13. **Beacon rate.** 9.1/s before the AP's channel switch of Dec 1
   19:50:52 (11 to 6), 6.1–6.5/s on every session until Dec 2 17:14
   (with pings fine), 6–8.6/s since the reload of 17:14; 9.0/s on channel
   11 with 9 % of the beacons missing, and the dips since Dec 4 (soak
   notes above; wedge.md "Dec 5-6").
   The third dip in a capture localises its loss (inferred): the AP sent
   its beacons and the stick did not receive them, while frames from
   3.5 ms after the beacon boundary arrived. Wrong if: a second receiver
   shows the AP's beacon absent or corrupted on the air during a dip, or
   the router's log shows the AP skipping or delaying beacons *[Dec 6: it
   cannot - the log records no beacon events (one review)]*.
   Deciding controls: (a) the sniffer of item 7 next to the
   stick (what is on the air in the beacon's slot, and how the AP's
   beacon looks) - not run, the one still open; (b) the reviewer's: set
   bit ACRC32 of RCR (0x0608;
   rtl8xxxu_regs.h:760, FIF_FCSFAIL rtl8xxxu_core.c:6956) so that frames
   with a bad CRC reach the host and appear in the capture with the
   crc32 flag: corrupted beacons on the air become visible. A register
   write with the logged tools, in a run that may write; the driver
   rewrites RCR at every five-minute scan, so the bit must be set again
   after each scan, and mac80211 drops such frames (no effect on the
   link - not checked in the kernel source). Dec 6: with the bit clear,
   0 of 878,756 received frames of Dec 5-6 carried the crc32 bit, so the
   capture cannot say what a lost beacon looked like. It would show only
   frames whose header passed the address filter. Not done.
   (c) the router's event log: read Dec 6, cannot decide (wedge.md
   "Dec 5-6").
   (d) **The MAC's receive counters** (REG_RXERR_RPT 0x0664; fields named
   in reg.h:1112-1129; `tools/rxerrcal.py`, README of
   `~/wedge-captures/20261206-1232-inbox/` section 10). Calibrated Dec 6:
   the selector reads back, the counter is 16 bits here, types 0, 4 and 6
   were seen to count on while not selected, a read does not clear.
   Healthy rates at 13:00: CCK MPDU OK 144-148/s, CCK MPDU FAIL 3.2-3.7/s,
   CCK false alarm 57/s, CCK PPDU 2.55/s, OFDM MPDU FAIL 83.5/s, OFDM PPDU
   729/s. What the types count is not established. **For a run after
   Dec 16, with a new ask-opus first** (the review of Dec 6 did not allow
   the units that were proposed):
   1. log 24 h of healthy baseline (read-only logger, one type) and
      measure how much the block-to-block means move;
   2. a second receiver is still the real control - the counters cannot
      separate "the AP did not send" from "the stick did not receive",
      and a rising FAIL count does not locate the fault in the stick
      (co-channel interference or a repeater's collision looks the same);
   3. if they are used: cycle types 7, 5, 6 with shorter blocks than four
      minutes, a fixed end for the timer, a guard in the selector tool
      that refuses to write while health.log shows the link bad, and a
      first step in the wedge playbook that stops the timer and the
      logger; declared in STATE as part of whatever long test runs, since
      it adds a usbfs read per second and writes to a register;
   4. the naming: see "Two classes of units" under Setup requests in
      STATE.
   (e) **Two 8-hourly clients in the router's log** (hypothesis, n=1, not
   supported): the smallest dip (Dec 6 04:31) began when a session of one
   of them was due to end; none of seven larger dips lies near a session;
   3 of 43 low samples in sessions and their four minutes after (2.7 % of
   the time). Next: compare each new dip with the two schedules (STATE
   "Next run" 2a). A second case: ask the user what the devices are.
   (f) **The eras** (not reviewed): no dip by one definition in 3.07
   healthy days on channel 11 with the unmodified driver, five or six in
   2.51 days with the control build; the baseline loss per capture file is
   the same (about 7 %). Put before the review of the long test on Dec 16.
   (g) **The single low samples lie on a grid** (Dec 11, daily run; one
   review; journal Dec 11; `~/wedge-captures/20261211-0830-daily/`). Of
   the 16 gaps between the 17 runs of samples below 8.0/s since Dec 10
   08:30, 56.0 min five times, 86.5 min three times, 142.5 min five times
   (Dec 9: 56.0 seven and 86.5 five of 41): not random; whether the source
   is the link, the AP or the Pi cannot be concluded. In 13 of the 17 runs
   the next sample is high (9.6-10.4/s). Not reviewed (n=5): all five low
   samples inside the night's capture lie in a scan minute; the capture
   holds 106 scan minutes in 600. Before the list of dips for Dec 16:
   keep these single samples apart from the dips. Next, read-only, from
   the archived captures (the daily capture directories of Dec 7 to Dec 11
   hold one night each): for a low sample inside a capture, count the
   AP's beacons that the stick delivered over USB in the sample's window
   and in the one after (`window.py fine`, then the rx helpers of
   `~/wedge-captures/20261206-0908-inbox/scripts/`). Result that would
   disprove "counted late": the AP's beacons missing from USB in the low
   window and not extra in the next. Result that would disprove "lost on
   the air": every beacon of both windows on the USB wire. Then fold all
   single low samples of era E4 (E1 as the control) on 56 and 86.5 min,
   and read what schedules the five-minute scans. After Dec 16 (these
   change the setup): log the time after the station read returns in
   `wifi-calmond.py`; a second read-only sampler at another period; the
   Pi's scheduled jobs against the grid; the sniffer of item 7.
