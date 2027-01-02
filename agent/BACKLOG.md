# Experiment backlog (top = next)

**Jan 2, 2027.** Start with [STATE](STATE.md), item 14 for the
interrupted comparison (session 7 runs from the boot of Dec 30 23:10:30 on channel 6; no stop of
the Pi since Dec 30 23:06), item 18 for the
stops of the Pi (a fifth on Dec 30), item 19 for the weak signal of the CCK frames (a hypothesis
only; since Dec 29: the turns of the signal lie at clock minutes that recur; the test fixed on
Dec 30 runs to Jan 7) and item 20 for the changes of 0x001D at :28 to :29
of weak hours and the hourly receive burst (back since Dec 31, but not in every hour; its frames
were seen by a listener on Jan 2: identical, addressed to the Pi, 1,500 zero bytes each). The [linux-wireless report](../analysis/upstream.md)
has been sent. Item 2(vi) tracks the open backport and validation work.
The dated notes below describe what was known at each review. Use the
[recount](../analysis/wedge.md#dec-23-recount) for current counts.

Revised 2026-12-02 (daily run, after its third review of the day). Read
the "Dec 2, daily run" section of `analysis/wedge.md` first. Seventeen
wrong register reads by the driver are known (Nov 6 to Dec 2); each word
is the content of the driver's register buffer from before the read, and
the buffer shares a cache line with the driver's register mutex. A build
with the buffer off the mutex’s cache line gave no wrong read under a load
that gave eight on the unmodified driver. By the third review this is a
strongly supported hypothesis, not the cause: item 2 says what is
missing. Two wedges were reproduced under the load and repaired with one
register write each (item 1).

**After the long test (2026-12-16, daily run). Items 1-13 keep their
numbers.** The test's result and its three reviews: wedge.md "Dec 16"
section and `~/wedge-captures/20261216-0830-daily/` (review-1.md to
review-3.md). Twenty wrong reads of the unmodified driver were known then
(three were found in the archives of Nov 25 and Nov 30), ten of them
without the agent's load, all while the stick was associated.

14. **A/B nights, interrupted (updated Dec 23).** Keep the local control
    build loaded. The original plan and stop rules are preserved in
    the [Dec 20 revision](https://github.com/FlorianTyroller/rtl8192cu-fw/blob/e6a48fb/agent/BACKLOG.md).
    A wrong read or outage on the control build would count against the
    hypothesis. Preserve evidence and follow playbook 1.
    - The stock session ran Dec 17–20. On Dec 18 RF 0x18 and on Dec 19
      0x0884 were repaired without a reload. Three wrong reads were
      captured. The two additional events inferred from logs remain
      hypotheses (review inconclusive). Dumps put 0x0900 at 0x83040000
      in all three stock windows and during the 0x0884 experiment.
    - See [Dec 23 recount](../analysis/wedge.md#dec-23-recount) for
      exact cutoffs, four-byte exposure counts and the historical totals.
      Use the repo's `tools/assocsplit.py` in place of archived helpers.
      Check reload windows for missing initialization transfers (STATE).
    - The scheduled Dec 21 and 22 fetches never completed. Check surviving
      dumps and watcher logs, including 0x0900 in the dumps. Count any
      later control nights separately. Review the result with gaps marked.
      Do not infer a rate from the three stock blocks.
    - The upstream fix uses a separate allocation. See the [follow-up
      plan](../analysis/upstream.md) before considering any module change.
      No module swap or email is scheduled by this document.
    - **Dec 23, daily run: the control build's first three days counted**
      (`~/wedge-captures/20261223-0830-daily/`, one review). Dec 20 08:40 to
      Dec 23 08:36: no reload, no register write, no wrong read, no outage;
      the beacon-loss counter 0 in 8,625 samples. The captured night of Dec
      22-23 (channel 1): 0 wrong reads in 3,319 four-byte reads in associated
      bins; six registers at their session's value in every read. 0x0900 read
      0 in 24 dumps and 3,346 reads ([wedge.md](../analysis/wedge.md)).
      The AP moved to channel 1 on Dec 22 at 18:15 without a disconnect
      (era E9, `scripts/eras4.py` of that directory). Next: count each day
      again, channel by channel. The ring keeps 40 h since Dec 23 09:08: a
      run fetches the files rotated since its last fetch.
    - **Dec 23, wedge run: that session ended at 16:28:06** by the
      Pi's wifi-watchdog, which reloaded rtl8xxxu twice and swapped to the
      vendor driver rtl8192cu during an outage of the router (16:24:04 to
      16:34:03); the Pi also rebooted without a clean shutdown (cause
      unknown). No wrong read and no wedge on the control build in the
      outage: it associated with the repeater within 4 s of the loss and
      received 1,872 broadcast transfers in the four minutes after it. Its
      last day (08:35 to 16:28): 0 wrong reads in 3,616 config() calls,
      0 differing reads of six registers in 79,380 (`20261223-1708-wedge/`,
      one review; wedge.md "Dec 23, wedge run"). **Session 2 of the control
      build runs from Dec 23 17:34:49 on channel 11 (era E10,
      `scripts/eras5.py` of that directory): count it separately.** Of
      session 1 only 18.4 of 79.8 h were captured.
    - A run that the hourly check starts as a "wedge" now has three other
      known causes: the watchdog's fallback after an outage of the router
      (the vendor driver gives the logger no beacon rate), a reboot of the
      Pi, and a real wedge. Read the bound driver, the modprobe file, the
      uptime and the watchdog's journal lines before the playbook; restore
      with `restore-control.sh` of `20261223-1708-wedge/scripts/` when
      rtl8192cu is bound.
    - **Dec 24, daily run: sessions 2 and 3 of the control build counted**
      (`~/wedge-captures/20261224-0830-daily/`, one review: the counts hold).
      Session 2 (Dec 23 17:34:49 to the stop of the Pi at about 22:46, channel
      11): 0 wrong reads in 3,040 config() calls, 0 in 1,622 four-byte reads,
      six registers with 0 differing reads after the load, watcher and dumps
      quiet, no episode by rule L or A. Session 3 (Dec 23 22:57 to Dec 24
      08:41, channel 11): 0 wrong reads in 3,038 config() calls, 0 in 3,048
      four-byte reads, 24,601 reads of six registers with 0 differing, no
      episode. Session 4 runs from Dec 24 09:20:42: count it separately (split
      era E11 at 09:19). The three monitors are persistent units since Dec 24
      09:07 (`tools/pi-units/`): nothing to recreate after a reboot.
    - **Dec 25, daily run: session 4's first 23 hours counted**
      (`~/wedge-captures/20261225-0830-daily/`, one review: the count holds).
      Dec 24 09:20:49 to Dec 25 08:34:31, channel 11, 20 files without a gap
      inside a file: 0 wrong reads in 9,820 config() calls; 229,083 reads of
      six registers, 0 differing; 7,367 four-byte reads of 0x0800 in
      associated bins; 0x0900 = 0 in all reads and eight dumps; the
      beacon-loss counter 0 in 2,787 rows; no disconnect. The same night
      held two beacon-rate episodes (19:37 to 19:52, item 13) and a window
      of a weaker signal (item 19). **Count the rest of session 4 from the
      files rotated since this fetch** (the file `.1.gz` of that fetch was
      rotated Dec 25 at 08:30:05; the numbers shift by the day): fetch with
      `scripts/fetch-daily.sh`, split the first file at the boot if there
      was one, then `runlist.py LIST tools/readbacks.py --carry`,
      `assocsplit.py --device 1:004`, `readsmany.py` (both older helpers as
      on Dec 24), `eras7.py`, `markersince.py`, `signaldays.py`.
    - **Dec 26, daily run: session 4's next 24 hours counted**
      (`~/wedge-captures/20261226-0830-daily/`, two reviews). Dec 25 08:34:31 to Dec 26
      08:35:34, channel 11, 21 files without a gap inside a file: 0 wrong reads by the three
      rules in 10,247 config() calls; 7,683 four-byte reads of 0x0800 in associated bins;
      0x0900 = 0 in all reads and eight dumps; the beacon-loss counter 0 in 2,881 rows; no
      disconnect; no episode since Dec 24 19:52. **The limits, as the reviews wrote them:**
      4,024 transfers longer than 2 ms are not judged (2,095 long reads of the six registers
      returned the session's value); 8 reads have no completion line; lines are lost in holes
      that the parser counts as one. The totals of 0x0820 and 0x0824 include the agent's dump
      tool. One long read of 0x0820 by the dump tool at 06:27:19 differed in the capture; from
      the tool's read order its completion is inferred to belong to a later transfer across a
      hole of about 158 ms (n=1). **Count the rest from Dec 26 08:35:34** the same way (STATE,
      "Next run" 3: with `suspects.py` and `reg1d.py` of that directory).
    - **Dec 27, daily run: session 4's last day counted, and the session ended by a test
      reload** (`~/wedge-captures/20261227-0830-daily/`, one review). Dec 26 08:35:34 to Dec 27
      08:33:49, channel 11, 21 files without a gap inside a file: 0 wrong reads by the three
      rules in 10,349 config() calls; 237,022 four-byte reads of six registers, 0 differing;
      7,684 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and eight
      dumps; the beacon-loss counter 0 in 2,877 rows; no disconnect; no episode since Dec 24
      19:52. **The run reloaded the driver at 08:56:48 of Dec 27 for the test of item 19 (the
      station's signal stayed weak; one scan read strong: item 19): session 4 ended after 71.6
      hours, 71.2 of them counted, and session 5 runs from 08:56:53.**
      Count session 5 separately (STATE, "Next run" 3: the file of the ring that holds the
      reload has two parts; `eras7.py` has no E13 yet).
    - **Dec 28, daily run: the Pi stopped again; sessions 5 and 6 counted**
      (`~/wedge-captures/20261228-0830-daily/`, one review). The Pi stopped on Dec 27 between
      15:30:46 and 15:33:20 without a clean shutdown (wedge.md "Dec 28, daily run"; item 18), and
      the home network moved to channel 6 in the same minutes. Session 5 (Dec 27 08:56:53 to the
      stop, channel 11): 0 wrong reads by the three rules in 2,380 config() calls in the five files
      after the reload, nothing else flagged in the two earlier files besides the first RF readback
      after the load; 69,091 four-byte reads of six registers, 11 differing (ten inside the
      reload, one read of 0x0E08 at about 13:57:10 that the tool set aside: the register never
      held the other word); no episode by rule L. Session 6 (from Dec 27 15:35:14, channel 6, to
      Dec 28 08:34:19): 0 wrong reads in 7,401 config() calls; 168,767 reads of six registers,
      0 differing; no episode by rule L (rule A is not usable on channel 6: 6 beacons/s, 52 beacon
      losses in 17 hours). **Count session 6 on from Dec 28 08:34:19, channel 6 (era E14 of
      `eras8.py` of that directory).**
    - **Dec 29, daily run: session 6 counted on; the weekly audit of Dec 27 applied first**
      (`~/wedge-captures/20261229-0830-daily/`, one review). Dec 28 08:34:19 to Dec 29 08:32:31,
      channel 6, 21 files without a gap inside a file: 0 wrong reads by the three rules in 10,006
      config() calls; 7,396 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads
      and eight dumps; the beacon-loss counter rose by 76 (52 to 128) in 24 hours; no disconnect in
      6,554 journal lines; no episode by rule L (E14: 4,911 healthy samples, 1.71 days). Of 234,985
      four-byte reads of six registers one differed, a read of 0x0E08 at about 08:35:05 of Dec 28
      (below). Not judged: 4,364 transfers by `suspects.py` (4,363 longer than 2 ms, 1 without
      a completion line); 5 reads of the six registers have no completion line (`readsmany.py`);
      the tool's 87,817 "overlapping control transfers" (86,940 in four files): not looked into.
      **Count session 6 on from Dec 29 08:32:31, channel 6
      (era E14).**
      The differing read (observed; what the driver received: cannot tell): the first read of a
      channel change, 0x0E08 (`REG_TX_AGC_A_CCK1_MCS32`, rtl8xxxu_regs.h:1138; the driver reads it
      and writes it back), flight 2.6 ms, its callback line complete and showing 00000000; the
      lines of the transfers that follow it are lost from a hole of about 20 ms, among them the
      submit of a 4-byte write whose callback lies 2.6 ms after the read's; the register watcher
      read the session's value 53 ms later, and every read since. The same form as the read of
      Dec 27 13:57:10 (n=2); this one lies in the minutes of the previous run's fetch (the Pi
      under load), that one does not. The tool's three rules do not cover 0x0E08: the six-register
      count shows it.
    - **Dec 30, daily run: session 6 counted on; the turns of the signal over the whole record**
      (`~/wedge-captures/20261230-0830-daily/`, one review). Dec 29 08:32:31 to Dec 30 08:32:27,
      channel 6, 19 files without a gap inside a file: 0 wrong reads by the three rules in 4,885
      config() calls (the carried total *[Jan 1: "the per-file lines sum to 4,471" was wrong: those
      lines are calls per hour in a file; ERRATA 35]*); 3,579 four-byte reads
      of 0x0800 in associated bins; 0x0900 = 0 in all reads and eight dumps; the beacon-loss
      counter rose by 57 (128 to 185); no disconnect in 6,900 journal lines; no episode by rule L.
      Of 204,314 four-byte reads of six registers none returned another value than the session's;
      5 have no completion line. Not judged: 4,268 transfers by `suspects.py` (4,267 longer than
      2 ms); 1,325 "overlapping control transfers" (764 outside config()): not looked into.
      **Count session 6 on from Dec 30 08:32:27, channel 6 (era E14).** After the window, the
      same day: **the station left its access point three times by its own decision**
      (09:02:42 to another BSS of the home network on channel 6, 09:03:15 back, 10:46:09
      during a read of the whole journal by the run; the journal since Dec 18 holds no other
      line of the kind). *[Dec 31: twice, not three times (ERRATA 34): the line of 10:46:09
      is the sudo entry of that run's own journal search. The capture file holds both.]* The
      capture file of 08:45 to 10:00, which holds the first two: 0
      wrong reads by the three rules in 711 config() calls; 0x0884 and 0x0E08 at their
      session's values; the signal -40 dBm before and after; no "CTRL-EVENT-DISCONNECTED".
      What made the supplicant change access points: not known (wedge.md "Dec 30"; not
      reviewed). The logger's per-station counters restart at each reassociation.
    - **Dec 31, daily run: the Pi stopped a fifth time; session 6's last hours and session 7
      counted** (`~/wedge-captures/20261231-0830-daily/`, one review). The Pi stopped on Dec 30
      at about 23:06 (item 18), so session 6 (channel 6) ended after 3 days 7 h 30 min. Its last
      part, Dec 30 08:32:27 to the stop: 10 files without a gap inside a file, 0 wrong reads by
      the three rules in 6,591 config() calls; 4,934 four-byte reads of 0x0800 in associated
      bins; 0x0900 = 0 in all reads and five dumps; of 146,287 four-byte reads of six registers
      one differed (a read of 0x0E08 at about 20:25:28, the third of its form: the register held
      its value); the beacon-loss counter rose by 46; no episode by rule L. Session 7 runs from
      the boot (kernel start Dec 30 23:10:30; associated 106 s later), channel 6: its first
      9.4 hours, 8 files without a gap: 0 wrong reads by the three rules in 1,526 config() calls;
      1,134 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and three
      dumps; 77,957 four-byte reads of six registers, 0 differing. **Count session 7 on from
      Dec 31 08:35:34, channel 6 (era E15 of `eras9.py` of that directory).**
    - **Jan 1, daily run (begun 19:31: homesever was off from the morning): session 7 counted on
      over 35 hours** (`~/wedge-captures/20270101-1931-daily/`, one review: the counts hold). The
      Pi did not stop again. Dec 31 08:35:34 to Jan 1 19:34:24, channel 6, 29 files without a gap
      inside a file: 0 wrong reads by the three rules in 12,446 config() calls (the carried
      total: the tool's per-file lines "per hour" are calls per hour, ERRATA 35); 9,283 four-byte
      reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and 12 dumps; of 330,496
      four-byte reads of six registers none differed; the beacon-loss counter rose by 95 (28 to
      123); no disconnect in 8,198 journal lines and no kernel line; no episode by rule L (E15:
      5,321 healthy samples). Not judged: 6,015 transfers by `suspects.py`. **Count session 7 on
      from Jan 1 19:34:24, channel 6 (era E15).**
    - **Jan 2, daily run (begun 16:09: homesever was off from 04:07 to 16:09): session 7 counted on
      over 21 hours** (`~/wedge-captures/20270102-1609-daily/`, one review: the numbers hold). The
      Pi did not stop again. Jan 1 19:34:25 to Jan 2 16:17:22, channel 6, 18 files without a gap
      inside a file: 0 wrong reads by the three rules in 11,048 config() calls; the tool set aside
      2 differing reads of 0x0820 as unconfirmed (an RF readback word in the capture line and the
      rest of the channel change missing; twice in one file, both inside a channel change: what the
      driver received: cannot tell); 7,967 four-byte reads of 0x0800 in associated bins; 0x0900 = 0
      in all reads and seven dumps; of 215,861 four-byte reads of six registers those two differed;
      the beacon-loss counter rose by 57 (123 to 180); no disconnect in 5,959 journal lines; no
      episode by rule L (E15: 7,807 healthy samples). Not judged: 4,333 transfers by
      `suspects.py`; 69,949 "overlapping control transfers" (68,211 of them in two files after two
      lost callback lines each: found by the review). With the earlier parts the session has 25,020
      config() calls without a wrong read by the tool's rules. **Count session 7 on from Jan 2
      16:17:22, channel 6 (era E15).**
    - Open since the reviews: what would decide a differing read without a capture hole. A
      capture that drops no lines (usbmon's binary interface with a larger buffer; BACKLOG 12),
      or the dump tool logging every value it receives with a timestamp, or 0x08A0 read in all
      dumps right after an RF read. None is scheduled.

20. **0x001D changes at :27 to :29 of hours of weak signal; the hourly receive
    burst** (Dec 26, daily run; wedge.md "Dec 26, daily run";
    `~/wedge-captures/20261226-0830-daily/`, review 1). Observed: the register watcher
    logged 28 changes of 0x001D between 0x21 and 0x31 in session 4, none before Dec 25
    00:28:09; 18 lie between 27:51 and 29:43 of their hour, in 10 of the 16 hours of weak
    signal (three weak blocks) and in none of the 32 hours of strong signal. The host wrote
    nothing that covers the byte (86,360 reads in the capture; the driver's source writes it
    only at a firmware load). Three changes lie within 10 s of a step of the signal, five
    edges have none within 60 s. In the same minute an hourly receive burst brings 1.5 to 3.7
    MB to the stick in 22 of 23 hours, weak or strong; the host sends nothing during it and no
    socket of the Pi receives it. What changes the byte, and why in weak hours: not known.
    The reviewer's control: more than the three episodes, weak hours with and without a
    change against strong hours with a burst. Next, cheap, every daily run: `sig001d.py` and
    `scanr.py` of that directory on the fetched logs; the same table over a longer time
    (markers.log goes back to Nov 30: 290 changes, :28 20, :27 13, :29 13 of them). Possible,
    not planned: read 0x001D and 0x001E every second for the minutes around :29 by the watcher
    (0x001E is in no watcher: add it), and who sends the burst (a second receiver, BACKLOG 7;
    the router's client list: only the user can see it).
    *[Dec 27: in the next 24 hours (nearly all weak) 29 changes of 0x001D, 9 at :28 to :29 of
    the hour (Dec 27 00:28 to 07:28) and 20 at other minutes; 21 of the 29 between Dec 27
    00:04 and 08:08: the concentration of Dec 26 (18 of 28) did not stay at that strength. 1
    of 285 scans is followed by a change within 10 s of its end. The burst came in 24 of 24
    hours, 335 to 3,810 KB in a bin of ten seconds between :28:18 and :29:16. After the
    reload of Dec 27 08:56 the first lines of the watcher read 0x001D = 0x31 again.]*
    *[Dec 28: session 5 (6.5 hours): eight changes, two at the reload and six later (one at :27),
    none in the strong block of 13:27 to the stop. Session 6 on channel 6 (17 hours): 28 changes,
    nine at :28 to :29 and nineteen at other minutes; 2 of 207 scans followed by a change within
    10 s. The burst came in 7 of 7 hours of session 5 and 17 of 17 hours of session 6, 641 to
    3,117 KB in a bin of ten seconds between :28:18 and :30:02: on channel 6 as on channel 11.]*
    *[Dec 29: session 6, the next 24 hours: 30 changes of 0x001D, 12 at :27 to :29 (Dec 28 13:27 to
    Dec 29 08:29) and 4 at :36 to :38; 2 of 277 scans followed by a change within 10 s. The burst
    came in 22 of 23 full hours (no bin of 300 KB or more at 23:28 of Dec 28), 357 to 2,594 KB in
    bins of ten seconds between :28:26 and :29:32. The minutes :27 and :37 are those at which the
    signal turns too (item 19, note of Dec 29).]*
    *[Dec 30: session 6, the next 24 hours: 54 changes of 0x001D, 29 at :27 to :29 (6, 19 and 4)
    and 5 at :22; 0 of 133 scans followed by a change within 10 s. The burst came in 23 of 23
    hours, :28:14 to :29:26 (its start lies about 5 s later every hour). Against the burst's bins
    instead of the clock: 6 of the 54 changes lie inside a burst bin (0 to 10 s after its start,
    0.004 of the seconds of the window) and 17 within -20 to +20 s of one (0.013 of the seconds),
    5 of them before it; the changes come in pairs seconds apart (about 30 episodes), one inside a
    scan (07:08:10). The review: "lie near", not "go with"; the baseline has to be conditional on
    the minute. What the burst's frames are: item 19, note of Dec 30, (d).]*
    *[Dec 31: no burst since the boot of Dec 30 23:10 (item 19, note of Dec 31). In session 7
    (23:23 to 08:36) 27 changes of 0x001D: :27 7, :29 3, :28 1, :26 1, the others spread over
    the hour; 38 scans. So the changes at :27 to :29 do not need the burst's frames.]*
    *[Jan 1, daily run: with the burst back in some hours, the changes by hour and by the
    signal's class (`regburst2.py` of 20270101-1931-daily; the rules written before the tables).
    41 changes in 35 hours: :28 9, :27 5, :29 4, :26 3, the others spread over the hour. Of 34
    full hours: 8 weak hours without the burst, 8 changes at :27 to :29 (in six of the hours);
    5 weak hours with it, 9; 7 mixed hours with it, 1; 8 mixed hours without, none; 6 strong
    hours (5 with the burst, one stretch of five), no change at all. So the changes at :27 to
    :29 come without the burst. In hours with a burst the ten such changes all lie 50 s before
    to 29 s after the start of its bin, five of them 0 to 18 s after it. The review set aside
    the baseline against the whole window (both lie at :27 to :29); its controls: with the burst
    times moved by whole hours, fewer changes lie near them than at the true times (4 against 0
    to 2 within 10 s after a bin's start; 5 against 0 to 4 within +-20 s; 10 against 0 to 8
    within +-60 s: the largest count of 24 in each), and within the shared minutes 5 of 10 lie
    within +-20 s of the bin's start against 2.3 expected. So the changes do not need the
    burst's frames, and a burst comes at their minute: whether one hourly event lies behind both
    is a hypothesis. Fixed for new data: in hours with a burst, more than 2.3 of 10 changes at
    :27 to :29 lie within +-20 s of the bin's start. The capture's clock against the watcher's:
    15 changes seen in both logs lie within a second. 344 scans, none followed by a change
    within 10 s.]*
    *[Jan 2, daily run: 44 changes in 21 hours, in pairs 2 to 5 s apart (about 28 events). In the 12
    full hours with the burst none at :27 to :29 and 38 at other seconds; in the 8 full hours
    without it one (00:29:56) and 4. No change within 60 s of a burst bin's start (1.3 expected).
    Every hour of the class between the lines. The rule fixed on Jan 1 could not be evaluated: no
    change at :27 to :29 in an hour with the burst. The review: the hours with the burst are 04 to
    15 and those without 20 to 03, so the comparison of the two counts says nothing about the
    burst. The two bytes are bytes 1 and 2 of `REG_RSV_CTRL` (0x001C, rtl8xxxu_regs.h:72). Byte
    0x1E changed three times between the dumps of Jan 2 (CE, CE, 3E, 3E, CE, 3E, 3E at steps of
    three hours); the watcher reads it once a second from 16:48:26 of Jan 2. Next, from the
    watcher's lines: whether the changes of 0x001D and of 0x001E go together, and at which second
    of the hour 0x1E changes.]*

19. **Windows of a weaker signal** (Dec 25, daily run; wedge.md "Dec 25,
    daily run"; `~/wedge-captures/20261225-0830-daily/`, one review). The
    logger's signal read -50 dBm from Dec 24 23:29:05 to Dec 25 01:26:35
    (-36 to -32 dBm before and after) at an unchanged beacon rate and
    without a disconnect; the beacons' PHY status byte 5 in the capture
    switched form in the same seconds (probably the same measurement, by
    the review). An earlier window: Dec 23 12:30 to 16:22, before the
    router's outage of 16:24. What it was is not known: the access point's
    transmit power, the path, or the receiver. Next, cheap, every daily
    run: `scripts/signaldays.py HEALTH "YYYY-MM-DD HH:MM:SS" "YYYY-MM-DD
    HH:MM:SS" -46 -29` on the fetched health.log (windows of rows at or
    below -46 dBm and single strong rows). To tell the causes apart: the
    user's answer whether anything was moved or switched on near the router
    (WAITING.md); the router's event log of Dec 24-25; a second receiver.
    Not done: which frames the logger's single strong rows (-25 dBm) come
    from (not visible in a 32-byte text capture). The logger's signal is
    the driver's value for one frame every 30 s: a change of it alone is
    no sign of a fault of the stick.
    *[Dec 26: five more periods, and weak for most of the 24 hours counted: Dec 25 09:38 to
    17:43; Dec 26 01:37 to 05:36; from 05:50 on (-48 dBm at 09:35); strong runs -36 to -32,
    weak runs -44 to -58 dBm; the beacon rate unchanged in every run. Since Dec 26 09:34 a
    read-only logger on the Pi (`wifi-bsslog`, `bss.log`) writes the signal of every BSS of
    each NetworkManager scan (labels, no addresses): the other BSSes are the comparison that
    tells the stick's receiver from the access point or the path. Next: per label the mean
    percent inside and outside the weak periods, after more than three episodes. Two snapshots
    of Dec 26 fall in one weak period and compare nothing (review 1).]*
    *[Dec 27, daily run: the change is in the CCK frames only; after a module reload the station
    read weak and one scan strong (wedge.md "Dec 27, daily run";
    `~/wedge-captures/20261227-0830-daily/`, one review; figures and wording corrected on Dec 29
    after the weekly audit of Dec 27: ERRATA 30 and 31). Weak since Dec 26 11:54:37; one strong
    block Dec 26 09:37 to 11:53. Observed: (1) in `bss.log` the BSSes that only scans update moved
    by 0 to 4.6 points between the strong block (27 lines) and the weak ones (244) among the five
    with at least eleven strong lines (BSS-1, BSS-2, AP-R1, BSS-4, BSS-3); BSS-5, with three strong
    lines, by 6.9 (35.0 against 41.9); the connected BSS by 14 (but its cached value mostly
    restates the station signal); (2) in the capture, two files of 75 minutes from two strong
    blocks (2.5 h) against three files of three weak blocks: the logger's level of the CCK frames
    (the AP's beacons and the 1 Mbit/s broadcasts) 16 dB apart (-32/-34 against -48/-50 dBm), that
    of the unicast frames that are not CCK with medians from -25 to -29 dBm (a band of -30 to -24
    that may be a ceiling; 6 Mbit/s broadcasts -62); (3) in 24 dumps no word or RF register passes
    the strict test (the same in every dump of a class, different between the classes); 16 words
    vary inside each class with no value seen in both, the mailbox words 0x01D0 to 0x01DC among
    them (first byte 0x2D to 0x36 weak, 0x41 to 0x45 strong), which are inferred to hold the
    driver's signal reading for the firmware; (4) a module reload with USB reset at Dec 27 08:56:
    the station's signal read -48 dBm in 5 and -50 dBm in 3 of the eight rows of the next four
    minutes, and the one
    scan between the load and the association (08:56:57, scan age 2 s) listed the access point at
    87 %, about -33 dBm (n=1; whether the reload changed anything: cannot be told).
    Hypothesis only (review): what the access point sends for its CCK frames or their path, or
    the stick's CCK receive path for strong frames; broadcast against unicast and CCK against
    OFDM are not separated. What would decide it: a second receiver next to the stick through
    a change of the signal (item 7), a restart of the router while weak (asked of the user, with
    a criterion fixed beforehand: the note of Dec 29 below), a reload and a USB power cycle
    during a strong period, a capture that holds the frame's address (item 12), the router's logs
    of Dec 26 09:37 and 11:53. Not explained: 12 of 244 weak scan lines read 84 to 95 percent,
    most right after scans (the line after the reload is of this kind), and the capture of those
    minutes holds no frame that gives that level. Helpers of that directory: `bsscmp.py`,
    `phyforms.py`, `dumpdiff.py`.]*
    *[Dec 28, daily run: the same split on channel 6, after the boot that followed the stop of
    the Pi (one pair of files; not comparable with the channel-11 files by level; one review). In
    a strong file (-36 and -40 dBm) the access point's beacons carried byte 5 in the 0x57 to 0x5d
    forms, in a weak one (-50 and -52) in the 0x65 to 0x69 forms; the unicast frames that are not
    CCK read -30 to -26 dBm in both. The other BSSes of the scans moved by 0 to 4.1 points (33
    weak against 66 strong lines). Limits: the two files differ in scan load; the 6 Mbit/s
    broadcasts lie inside scan windows and are no reference. The reviewer's control stands: a
    second receiver. The restart of the router asked for on Dec 27 did not fall in a weak period:
    the signal was strong from 13:27 to the stop, and the channel changed with it.]*
    *[Dec 29, daily run (`~/wedge-captures/20261229-0830-daily/`, one review: the counts hold; three
    readings corrected). (a) A second pair of files on channel 6: in a strong file (Dec 28 10:00 to
    11:15) the access point's beacons carried byte 5 in the 0x57, 0x59, 0x5c and 0x5d forms (25,608
    of 27,498), in a weak one (Dec 29 02:15 to 03:30) in the 0xc3 to 0xc5 forms (25,632 of
    26,679); the unicast frames that are not CCK read medians of -29 and -28 dBm. Limits (the
    review): the two files differ also in time of day, in scan windows (27 against 17) and in
    frames at -70 dBm or below (12,825 against 372). (b) The other BSSes of the scans, 57 weak
    against 79 strong lines of the day: BSS-1 +0.3, BSS-2 +0.3, AP-R1 +0.8, BSS-5 +0.1 points;
    BSS-3 +6.9 (a BSS on channel 9 whose value falls from about 44 in the morning to 17 to 30
    later: perhaps the time of day, as the strong lines lie in the daytime); BSS-4 -2.7; the
    connected BSS +11.5 (a cached value that follows the station signal). So the comparison is
    confounded; the reviewer's control (a second receiver) stands. On channel 6 a third class of
    rows is large (129 of 265 scan lines at -44 to -38 dBm). (c) **The turns of the signal lie at
    clock minutes that recur** (observed; the minutes were noticed after the data were listed, the
    window not fixed beforehand: no test): blocks of at least ten minutes, Dec 24 09:21 to Dec 29
    08:32, 18 blocks, 17 turns; 10 of the 17 turns were first seen in the twelve minutes :27 to
    :38 (four at :27:00 to :27:08, five at :37:00 to :37:08, one at :38:01), where chance would
    put 3.4. **Seven of the eight turns from weak to strong lie there and one outside** (Dec 25
    17:43:36); three of the nine turns from strong to weak. The nightly turns recur across days
    and channels: weak from 01:44 (Dec 26), 01:27 (Dec 28) and 01:37 (Dec 29); strong again from
    05:37 (Dec 26 and Dec 28); the strong block of Dec 25 began at 01:27:05. The stick's own scans
    show no association with the turns (7 of 17 within 120 s after a scan's end against 26 of 79
    control moments from the same blocks): no association shown, not an exclusion, as the logger
    samples every 30 s. The hourly receive burst (item 20) comes one to two minutes after those
    minutes (:28:26 to :29:32), and 12 of the day's 30 changes of 0x001D lie at :27 to :29 and 4
    at :36 to :38: inside the burst's minutes, so no independent sign. Hypothesis only:
    something in or near the network acts hourly around :27 and :37, and three readings of the
    stick respond to it; what acts is not known (the capture holds 32 bytes of a frame). Controls
    wanted: the same count over the earlier eras (the health logs of Dec 3 to 23), a day with the
    repeaters or the other devices off (only the user can), the sender of the burst (items 7 and
    12), fresh scans (age 2 s or less) recorded in weak and in strong blocks. (d) **The criterion
    for the restart of the router, corrected after the review** (in WAITING.md): since the signal
    turns strong by itself almost only around :27 and :37, the restart is made between :40 and
    :15, in a weak block at least an hour old. Strong within ten minutes after each of three
    restarts in three weak blocks: outside those minutes the signal did that by itself once in 54
    hours of weak signal (about 3 in 1,000 for one ten-minute window: one turn, a small number).
    Weak until :20 after each of three drops "a restart clears it". The first draft's arithmetic
    (0.06 cubed from a moment spread evenly over the hour) was wrong: the review. Scripts:
    `transitions.py`, `scantrans.py`, `turnrate.py` (the last one has the counts).]*
    *[Dec 30, daily run (`~/wedge-captures/20261230-0830-daily/`, one review). (a) A third pair of
    files on channel 6: in a strong file (Dec 30 05:30 to 06:45; the logger at -40) the access
    point's beacons carried byte 5 in the 0x5d, 0x59 and 0x5c forms in 24,559 of 28,145; in a
    weak one (Dec 29 15:45 to 17:00; -50) in the 0x65, 0x67 and 0x69 forms in 26,815 of 28,622;
    the unicast frames that are not CCK read medians of -28 and -27 dBm. Limits: time of day,
    scan windows (17 against 2), broadcast frames at -70 dBm or below (353 against 2,248); the
    strong file holds the last eight minutes of the weak block before it. The other BSSes, 60
    weak lines against 76 lines of the class between (the review's reading): the connected BSS
    moves from about 70 to 80 while the other BSSes on channel 6 stay at 66 to 69; its
    percentage follows the driver's signal (within +-2 of dBm + 120 in 55 of the 60), so it is
    no independent reading. (b) **The turns over the whole record** (wedge.md "Dec 30"; ERRATA
    33; `healthmerge.py`, `turns-eras.py`): the logger's rows of every capture directory joined
    (Nov 12 to Dec 30; 132,269 rows with a signal): 74 blocks, 72 turns (the reassociation after
    the outage of Dec 23 left out); the first weak block began Nov 25 23:57:04. Turns to strong:
    35, 14 at :27 to :38; before Dec 24, 6 of 23 there (26 %; chance 20 %; tail 0.31), from
    Dec 24, 8 of 12 (tail 0.0006). Turns to weak: 37, 10 there. In the last 24 hours three of
    four turns to strong were outside. Ten of the 72 turns lie between 01:14 and 01:54 on eight
    days (the review: cannot tell; the hour was picked after the data were listed, tail 0.019;
    two of the ten are the second of a short pair). (c) **Two schedules of the router's log
    against the turns**: no turn within three minutes of a slot of the two 8-hourly clients (2 of
    73 in a window of 180 s after or 120 s before a slot, against 2.1 % of the rows); every
    event of the log within ten minutes of the 26 turns inside its span: 33 against 24.4
    expected (`turnsessions.py`, `turndevices.py`). The slots after Dec 11 are extrapolated: a
    fresh export of the router's log would anchor them. (d) **The hourly receive burst in part
    decoded** (observed; what sends it: not known; `burstforms.py`, `pi-burst-sniff.py`,
    `sniffsum.py`): in its bins the stick completes about 1,300 transfers an hour of 1,606
    bytes (a packet of 1,550), QoS data, unicast by the descriptor's bits, with no PHY status on
    92 % of them; those with one read -27 or -28 dBm (HT). Bit 0 of RCR (`RCR_ACCEPT_AP`,
    rtl8xxxu_regs.h:749) is clear in all 388 reads of the watcher and is set by the driver only
    with `FIF_OTHER_BSS` (rtl8xxxu_core.c:6978-6981): the frames are addressed to the Pi (the
    agent's reading of the morning, a transmission to another station, is withdrawn). A passive
    listener on the Pi's own interface (09:27 to 09:32) saw the burst of 09:29: 1,505 frames of
    1,514 bytes, 2,225 KB, all of one form, ethertype IPv4 with source, destination and
    protocol all zero: no valid IP packet. (The listener's "bcast" column prints the hardware
    type: it says nothing.) The frames carry consecutive sequence numbers of the access
    point's space, traffic identifier 0 and security 4 (AES): ordinary encrypted QoS data. A
    second listener with header details (10:33:25 to 10:36:26) missed the burst, which the
    logger places at about 10:29:45. The kernel's counter of IP header
    errors (86,330 in 66 hours) fits about 1,300 an hour. Whether a device sends such frames or
    the stick's receive path makes them: not known; a second receiver would decide. (e) **A test
    fixed beforehand** (the review's lead of Dec 30, found after the fact; `turnband.py`): since
    Dec 24, 10 of the 25 turns lie 50 to 72 minutes after a session slot of the router's
    8-hourly client B (0.40; the band is 4.6 % of the cycle), 6 to strong and 4 to weak; before
    Dec 24, 3 of 47. **Prediction for Dec 31 00:00 to Jan 7 00:00: at least 4 turns lie in the
    band, among at least 10 turns** (chance: 0.46 of 10; the slots by the fitted line of
    `turnsessions.py`, extrapolated from the last anchor of Dec 11). Fewer than 4 in the band
    among at least 10 turns: the rhythm is not kept. Fewer than 10 turns in the week: too few,
    carried on. Every daily run until Jan 7: `healthmerge.py`, then `turnsessions.py` and
    `turnband.py`, and the count of turns and of those in the band since Dec 31 00:00. The next
    listener with header details (`pi-burst-sniff2.py`) around any burst: what the frames hold.]*
    *[Dec 31, daily run (`~/wedge-captures/20261231-0830-daily/`, one review). (f) **The hourly
    receive burst has not reached the Pi since the boot of Dec 30 23:10**: no bin of 300 KB in
    the ten minutes of :29 from 23:29 to 08:29 of Dec 31, and the kernel's counter of IP header
    errors 0 at 08:56 (106,034 packets received) against 86,330 at 09:37 the day before. On
    Dec 30 it came in 13 of 14 hours from 09:00 to 23:00 (none at 20:29; the last at 22:28:43:
    about 1,030 transfers of 1,606 bytes, 1,460 KB, in two seconds). The stick sent six frames
    of 102 to 172 bytes in the 30 s before it and none in the second before; the same kinds go
    out now. Whether something is still sent that no longer reaches the Pi: cannot tell from
    the Pi; a second receiver on channel 6 at :29 would tell. So no listener ran. (g) 0x001D
    still changes at :27 to :29 without the burst (11 of the 27 changes of session 7; the
    first count said 11 for :26 to :29, which was 12: ERRATA 34). (h) The signal: weak from
    Dec 30 21:41:34 to the stop and from the first rows of the new boot on (to 08:35:09); no
    turn on Dec 31: the test's count for Dec 31 is 0 turns, 0 in the band; since Dec 24, 10 of
    29. The nightly turns of Dec 26, 28 and 29 were to weak and that of Dec 30 to strong: no
    turn came on Dec 31 at all. (i) Four series of failed gateway pings on Dec 30 (13:31,
    18:14, 18:40 to 18:45, 21:15 to 21:17) with the stick associated and the Ethernet link up:
    the router's answering or the WiFi path: cannot tell from the Pi. A fresh export of the
    router's log (asked since Dec 16) would show whether it restarted then.]*
    *[Jan 1, daily run (`~/wedge-captures/20270101-1931-daily/`, one review). (j) **The test's
    count**: Dec 31, 4 turns, 1 in the band (the turn to strong of 17:43:40, 64.97 minutes after
    a slot of client B); Jan 1 to 19:34, 4 turns, none in the band (the turn to weak of 17:55:11
    lies 75.55 minutes after one). Since Dec 31 00:00: 8 turns, 1 in the band; since Dec 24: 11 of
    37 after client B, 3 of 37 after client A. (k) A fourth pair of files on channel 6 (one
    pair; they differ in time of day): in a strong file (Jan 1 07:15 to 08:30; the logger at
    -36) the access point's beacons carried byte 5 in the 0x57, 0x59 and 0x5c forms in 25,268 of
    27,052, in a weak one (01:00 to 02:15; -50) in the 0x67, 0x65 and 0x69 forms in 25,555 of
    27,257; the unicast frames that are not CCK read medians of -28 and -27 dBm. In the 12 dumps
    of the window (six weak, six strong) no register passes the strict test; the other BSSes of
    channel 6 read means within 1.7 points in 110 weak and 154 strong scan lines. (l) **The
    hourly receive burst is back, but not in every hour**: none from Dec 31 08:35 to 13:27; the
    first bin at 13:28:36 of Dec 31, then 14:28:42, 14:28:52, 15:28:28; none from 16:28 of Dec 31
    to 04:28 of Jan 1 (13 hours); in every hour from 05:29:00 of Jan 1 to 19:29:18 (15 of 15): 18
    of 31 hours. The kernel's counter of IP header errors read 0 at 09:29:48 of Dec 31 and 24,967
    at 19:34:08 of Jan 1; the 24 bins hold 25,324 completed receive transfers of one form by the
    capture (packet length 1,550 bytes, one packet each, unicast, QoS data, TID 0, security 4,
    aggregated, HT; 1,907 with the PHY-status bit). The capture holds no byte of the frames'
    addresses (every frame has drvinfo_sz 4); the counter rose by 357 fewer than these frames, so
    they probably were addressed to the Pi (the reviewer's inference, not tested). No timer or
    cron job of the Pi runs hourly. (m) **None at 20:29 of Jan 1**: the capture to 20:33 has no
    bin of 100 KB or more after 19:29:28, the kernel's counter read 24,967 at 20:32:47, and a
    listener on the Pi's own interface (20:23:55 to 20:31:25, 4,904 frames) saw none. A
    selective listener was left as the transient unit `wifi-burst-listen` (read-only): its first
    version ran 20:37:49 to 20:55 and was stopped after the review (no bound on its log, unsalted
    hashes of addresses, `iw` calls in the loop); version 2 runs from 20:55:23 to about 07:38 of
    Jan 2 and writes the frames before and inside a burst whenever one comes. What the frames
    hold and whose address they carry: still open.]*
    *[Jan 2, daily run (`~/wedge-captures/20270102-1609-daily/`, one review). (n) **The listener
    caught four bursts** (04:28:52, 05:28:48, 06:28:52 and 07:30:23 of Jan 2; 1,721, 1,082, 1,477
    and 1,038 frames): all 5,318 frames are one frame as the Pi's stack receives it: 1,514 bytes,
    Ethernet destination the Pi's own address on wlan0, source the address of the access point,
    ethertype IPv4, 1,500 zero bytes; the kernel's counter of IP header errors rose by exactly the
    number of frames of each burst. The capture holds 17,587 such transfers in the bins of twelve
    bursts, the crc32 and icverr bits clear in all. No beacon loss at a burst (one in the 30 s
    before one began). Not shown: whether the access point originates the frames (only "the
    source address equals the BSSID" holds), whether the zeros are the sender's or the stick's
    decryption (the driver sets RX_FLAG_DECRYPTED without looking at icverr,
    rtl8xxxu_core.c:6430-6432; the review), which function sends them and why only in some hours:
    none from Jan 1 20:55 to Jan 2 04:15, then in every hour from 04:28 to 15:28. The hours with
    the burst since Dec 30 lie between 04 and 19 o'clock. The listener's stamps inside a burst are
    its own (the smallest gap equals the median, 2 ms). What would decide: a sniffer on channel 6,
    or a capture that keeps the whole transfer (item 12). (o) The signal has read a third level
    since 19:35:11 of Jan 1: -40 and -44 dBm. By the rule of the test Jan 2 has eight turns, which
    delimit blocks of rows between the two lines (298 rows, 20 at or below -46 dBm). The test's
    count: Dec 31, 4 turns, 1 in the band; Jan 1, 5, 0; Jan 2, 8, 0; since Dec 31: 17, 1 (nine of
    the 17 turns are of blocks at a class line, eight of rows between). No pair of files (no weak
    and no strong block).]*

18. **The stops of the Pi of Dec 23** (16:43; and 22:45 to 22:55: the boot from
    16:43 stopped between 22:45:56 and about 22:46:20, two boots of seconds
    followed, the boot that lived began 22:55:26). Cause not known; each stop
    is marked by journald's "uncleanly shut down" in the boot after it, none
    of the two clean reboots of Dec 24 is; no kernel message before any stop;
    the link and the registers were healthy to the last record (no wedge).
    The stops end the control build's sessions and remove nothing now that
    the monitors are persistent. What could tell the causes apart (the
    review's list of Dec 24; wedge.md "Dec 24, daily run"):
    (a) The words at offsets 0x00, 0x10, 0x1C, 0x20, 0x24 of the SoC's
        power-management block, logged at every boot by `wifi-rstslog`
        (`/var/log/wifi-calmond/rsts.log`). The word at 0x20 read 0x00001000
        in the boot after the night's last stop and 0x00000000 after clean
        reboots (one reading each, at 9.9 h and 23 min of uptime): look up the
        register names and bits in a source before reading anything into them
        (the review and the agent remember different offsets). References to
        collect: a power-cycle by hand (asked of the user, WAITING.md), a
        deliberate watchdog expiry (`wdt` module; with the driver unloaded or
        not: decide and ask-opus first, it is an unclean reset by design), and
        the word at 0x20 at a late uptime after a clean reboot (is it
        constant within a boot?).
    (b) The supply voltage from outside (the Pi 1 has no detector).
    (c) A serial console on the UART or pstore/ramoops for a panic message:
        both are changes to the Pi's boot configuration that the user should
        make.
    (d) The user's answer whether the Pi's power was touched at about 16:43
        and 22:45 on Dec 23 (WAITING.md).
    *[Dec 25: (a) looked for, not found: no source on homesever or on the Pi
    names the registers (the kernel headers on the Pi have no `drivers/`;
    `bcm2835-pm.h` holds only a struct); the live device tree names the
    region only ("pm", 0x114 bytes, compatible `brcm,bcm2835-pm` and
    `brcm,bcm2835-pm-wdog`; `out/pm-device-tree.txt` of that directory). The
    source files `drivers/watchdog/bcm2835_wdt.c` and `drivers/mfd/bcm2835-pm.c`
    of the running kernel would settle the names (setup request in STATE).
    The word at 0x20 read 0x00000000 at 23 minutes and at 23.2 and 24.1 h of
    uptime after the clean reboot (four readings of one boot). No stop of
    the Pi since Dec 23 22:55; the check of Dec 25 06:08 that logged the Pi
    "unreachable over Ethernet" was an SSH handshake that did not complete:
    the Pi ran on through it (wedge.md "Dec 25, daily run").]*
    *[Dec 28: a fourth stop, on Dec 27 between 15:30:46 and 15:33:20 (wedge.md "Dec 28, daily run";
    `~/wedge-captures/20261228-0830-daily/`, one review). As before: journald's "uncleanly shut
    down", no kernel message, the link and the registers healthy to the last record, the watchdog
    took no part. New: the home network's four BSSes moved from channel 11 to channel 6 between the
    last row of the old boot (15:30:38, 9.0 beacons/s at -32 dBm) and the first scan of the new one
    (about 15:35:07): a common cause (the power, or the user's hand) is a hypothesis. The word at
    0x20 read 0x00001000 again: two boots after an unclean stop against one boot after clean
    reboots (eight readings). Asked of the user: what happened at 15:30 (WAITING.md). The
    reviewer's remark that older Pi trees call bit 0x1000 "had power-on reset" is from memory: look
    it up in a source first (Setup requests).]*
    *[Dec 31: a fifth stop, on Dec 30 between 23:06:04 and about 23:07:35 (kernel start of the
    next boot 23:10:30; `~/wedge-captures/20261231-0830-daily/`, one review). As before:
    journald's "uncleanly shut down", no kernel message, the link and the registers healthy to
    the last record, the `wifi-watchdog` script took no part, the home network on channel 6
    before and after. The word at offset 0x20 read 0x00001000 again (the reset log holds it for
    the two boots of Dec 27 and Dec 30; the reading after the stop of Dec 23 was the run's).
    New in that day's journal: nine failed checks of the watchdog (13:31 to 21:17, four series,
    the Ethernet link up), after 13 on Dec 23, one on Dec 24 and none from Dec 25 to 29. The
    stops of Dec 23 and Dec 30 lie on two of the three days with failed checks, that of Dec 27
    on a day without (one observation each). Asked of the user: what happened at 23:06
    (WAITING.md). Whether the hardware watchdog reset the Pi cannot be told without its
    driver's source.]*
    *[Jan 1: no further stop to the evening of Jan 1 (the Pi up 1 day 20 h at 19:32). One failed
    check of the watchdog on Jan 1 at 12:06:43, "reachable again" at 12:08:10, the Ethernet link
    up, the stick associated: 5.7 to 6.3 beacons/s at -48 dBm in the rows of 12:06:11 to
    12:08:11 (the radio link; the data path is not shown): the router's answering or the WiFi
    path, as on Dec 30.]*
    *[Jan 2: no further stop (the Pi up 2 days 17 h at 16:10, kernel start Dec 30 23:10:30). The
    hourly check of homesever logged "Pi unreachable over Ethernet (1)" at 16:09:49 and two SSH
    calls of the run ended with "server not responding" (16:21, 16:46) while the Pi ran on: the
    reason is not kept.]*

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
    *[Dec 23: (b) done, not reviewed (a sweep of 537 archived capture files;
    `~/wedge-captures/20261223-0830-daily/out/wrong0820-events-detail.txt`).
    Nine captured wrong reads of 0x0820 have the write's word (Nov 29, Nov 30
    twice, Dec 1 twice, Dec 2 three times, Dec 19). In all nine the driver's
    next write to 0x0840 carried bits 12-19 clear and the next readback of
    0x08B8, 13-14 control transfers later, showed them clear; the readback
    before showed 0x07 once (Nov 29) and 0x00 eight times. So the MODE_AG
    logger (it logs changes of bits 12-19) can show the first wrong read of
    0x0820 of a session and none of the later ones. Seventeen other differing
    reads of 0x0820 returned an RF readback word with the rest of their
    channel change missing from the capture (Dec 2: four on the unmodified
    build, twelve on the control build; Dec 4: the "unconfirmed" one on the
    control build): the form `tools/readbacks.py` sets aside, not wrong reads
    by its rule. Possible next step, a `wifi-*` logger change: log every
    write of 0x0840 whose bits 12-19 are not the session's value, not only
    changes. (a) is still open.]*
17. **Channel comparison, interrupted.** The AP switched to channel 1
    on Dec 16 at 03:46:46. The planned week of observations ended early
    when it returned to channel 11 on Dec 18 at 22:50:36 (a channel
    switch announcement, no disconnect). On channel 1 with the unmodified
    module (Dec 18 08:36 to 22:50): median 9.6, no sample below 8.0 in
    1,708. On channel 11 again, unmodified (Dec 18 22:51 to Dec 19 16:03):
    median 8.9, 18 samples below 8.0, 17 with a scan in the window, no
    episode by rule L: as with the control build. Eras in
    ~/wedge-captures/20261219-1707-wedge/scripts/eras4.py (E6: channel 1,
    unmodified; E7: channel 11, unmodified, same session). The sniffer
    was set to channel 11 at the last bench test.
    *[Dec 23: the AP moved back to channel 1 on Dec 22 at 18:15, a channel
    switch without a disconnect; era E9 (channel 1, control build) is in
    `scripts/eras4.py` of `~/wedge-captures/20261223-0830-daily/`: 1,715
    samples to Dec 23 08:32, no episode, median 9.4. Verify the channel
    again before a field test of the sniffer.]*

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
   *[Dec 23, wedge run: step 0 comes first. The check calls the link bad
   when the logger has no beacon rate. Read what is bound
   (`readlink -f /sys/class/net/wlan0/device/driver`), whether
   `/etc/modprobe.d/rtl8xxxu-edimax.conf` exists, `uptime`, and the
   watchdog's lines of the journal (`picheck.sh` of
   `~/wedge-captures/20261223-1708-wedge/scripts/`). With rtl8192cu bound
   the stick is not wedged: the wifi-watchdog replaced the driver during an
   outage of the router (STATE, "Setup requests"). After a reboot the three
   transient monitor units must be recreated (`pi-units-start.sh`, then
   `pi-regdump-start.sh`, same directory). The run of Dec 23 needed none of
   the steps a to f below.]*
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
   (`--regs 18:19`) until the driver is idle. On Dec 19 the `rfread.py` guard was
   tested and synced to both Pi copies. It checks RCR (0x0608) bits 6–7
   twice a second apart before allowing multiple registers. b. Done (0x0824 healthy twice, RF 0x18 = 0xF7401 twice).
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
      STATE. **A wedge on the alignment build would count against the
   hypothesis in item 2.** Copy the capture, dumps and trace before
   reloading.
2. **From hypothesis to cause: the list of the third review (Dec 2
   18:37).** Facts: 17 wrong reads; unmodified driver under scan load
   8 wrong reads and 2 wedges in 91 min 14 s of scan windows (driver sessions 17
   min and 68 h old at the first wrong read); control build 0 wrong
   reads in 180 load-minutes (38,508 channel changes); a thread queued
   on the register mutex during 14 register reads, 3 of them wrong
   (against 0 of 112,849 without, counting the readback after the
   corrupted write separately). For mailbox reads by the watchdog
   the comparison was 7 of 25 against 2 of 1,023. The verdict: supported, the shared cache line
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
   (vi) **Upstream report sent Dec 23.** Mainline `f7c98e720cad`
       allocates `usb_buf` separately. Florian reported the ARMv6
       observations and asked about 6.18.y. Keep replies and verified
       stable status in the [report record](../analysis/upstream.md).
       No duplicate patch or report is needed. The source check passed
       on a temporary copy of 6.18.50. An ARM build and a scan test on
       the same adapter remain open. A verified stale read on that
       build would challenge the mitigation. No swap is scheduled.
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
   The [ESP32](../tools/esp32-sniffer/README.md) was flashed and
   bench-tested on Dec 11 with serial output on channel 11. Confirm the
   AP channel, establish a baseline near the adapter and choose a field
   collector. The UDP path to `tools/snifferd.py` remains unverified.
   See “Setup requests” in STATE.md for future build permissions.
8. **Onset statistics:** with the v2.2 snapshots, collect the journal around
   each onset. Known: Nov 25 and Dec 1 began with an AP deauthentication
   (reason 4) and the first authentication attempt unanswered in the same
   second; in the provoked tests the AP deauthenticated 20 s and 49 s after
   the transmissions stopped; Dec 2 16:25: link bad 40 s after the wrong
   read, 29 activation attempts unanswered.
9. **Wedge frequency:** count onsets per week. Natural rate Nov 25 to Dec 1:
   three in six days. Under a scan every 5 s on the unmodified driver: two
   in 91 min 14 s of scan windows (Dec 2).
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
   *[Dec 25: two episodes on the control build inside a capture, Dec 24
   19:37:35 to 19:43:35 and 19:45:35 to 19:52:05 by rule A (lowest 6.2 and
   6.8/s; beacon-loss counter 0; signal -32 to -36 dBm; one review). In
   those minutes the completed receive transfers that carry one beacon
   each (441 or 442 bytes: descriptor 24 + PHY status 32 + frame 385/386)
   fell from a mean of 524 per minute to 428, and the other transfers fell
   too (about 934 to about 803 per minute): fewer frames of the network
   reached the host, beacons among them. A beacon is told by its length
   form and rate field only here (a text capture shows 32 bytes; the frame
   starts at byte 56): a frame-level check by frame control needs a
   capture that holds the frame's first bytes. Helpers: `rxbins.py`,
   `phybins.py`, `byte29edge.py` in `~/wedge-captures/20261225-0830-daily/scripts/`.]*
