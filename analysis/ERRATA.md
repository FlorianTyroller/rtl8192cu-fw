---
title: "Errata"
redirect_from:
  - /analysis/ERRATA.md
---

# Errata

Claims made during the investigation that were later corrected. Kept
for transparency; each entry cites the final correct state.

1. **Dispatch table pairing (first pass).** Hand-read from a desynced
   linear sweep, every id was paired with the wrong handler (shifted by
   one trampoline hop). Fixed by recursive descent + mechanical table
   parsing; SETPWRMODE(1) and MACID_PS_MODE(7) were "missing" only in
   the misread table.

2. **"Second H2C dispatch".** Did not exist. The 0x5002 switch is a
   bitmask TX/queue scheduler (ROM-entered), and the 0x6C30 cluster is
   the dispatch staging feed.

3. **seq_lut tables "decoded from zero padding".** Wrong. The
   0x4050–0x41D5 descent gap holds the rate-adaptation data tables
   (318 non-zero bytes, byte-verified). Static descent cannot reach
   register-computed MOVC reads. Lesson: **a descent gap is only
   padding after a byte check.**

4. **0x41BA limit table "all-zero".** Wrong; it holds live RA limits
   1–12. (Same root cause as #3.)

5. **"Roam-only rate divergence" (emulator).** An invalid control
   (out-of-ring box write — see firmware.md, ring-strict service)
   produced a spurious 1700-vs-346 step comparison and an apparent
   roam-only INIDATA_RATE_SEL write. Withdrawn: RA_MASK always
   programs it.

6. **Nov 6 01:09 event initially narrated as a firmware wedge.**
   Reclassified as environment-side: the watchdog's own log shows the
   gateway reachable through the "outage" window and the capture shows
   7,031 data frames flowing; the traffic drop was the quieter
   repeater BSS. The AP-P beacon stop at 01:09:27.7 (capture-proven)
   closed the case.

7. **"8051 hang" wedge model.** The H2C path stayed responsive through
   the entire 16-minute Nov 6 event (all 771 mailbox reads returned
   0x00). The hang model applies only to the three intentional spin
   points (0x4503/0x4506 error traps, 0x62F1 clock-off park).

8. **Vector table "two slots".** The vector page has four entries
   (0x4000, 0x4013, 0x4043, 0x404B); the scan window was too small.
   Also corrected an off-by-one in a reader report (0x4042 → 0x4043).

9. **RA worker trigger "FWISR1.b1".** Byte-verified as FWISR2.b1
   (handler reads the masked byte-2 copy, IDATA 0x2E, and W1Cs
   0x0136). All seven enabled interrupt sources now have handlers; no
   orphans.

10. **lib_reg_read / lib_reg_cpy mislabels.** 0x4220 is a Keil
    generic-pointer read (register read only in the null-pointer
    special case); 0x435F is `DPTR += A*B`. Several first-pass
    "register accesses" inside H2C handlers are param-block reads.

11. **"Calibration wipe" root cause (Nov 10–12).** The all-0xFF
    cluster at 0x0DA2-0x0DA9/0x0F80+ was interpreted as power-domain
    state loss because no software writes those registers. External
    review (2026-11-12) showed they are 16-bit OFDM PHY error
    counters (ROFDM_PHYCOUNTER1/2/3) saturating at 0xFFFF after ~1 h
    — the "no software writer" proof was vacuous because the PHY
    hardware writes them. The signature-based auto-reload fired 31
    times on a healthy link (watchdog journal, Nov 10 16:39 – Nov 12
    08:51; first reported as 35, a miscount). Root cause of the real Nov 10 wedge is
    open again. Lesson recorded: the "name the cluster via the
    datasheet" step flagged as optional was the cheap falsification
    that would have prevented this.

12. **Registers dismissed as "values the driver itself writes per
   state" (Nov 26).** The comparison of wedged and healthy dumps left
   0x0884 and 0x0E08–0x0E0B out because writes to them appear in the
   capture. The driver writes both once, in its PHY init table at
   probe (`{0x884, 0x000004d5}`, `{0xe08, 0x03902a2a}`,
   rtl8xxxu_core.c), and afterwards only reads them, changes one field
   and writes the word back (bit 10 of 0x0884; bits 15–8 of 0x0E08), so
   those writes carry whatever the register holds. Redone on
   2026-11-30: 0x0884 reads 0x00000400 and 0x0E08 0x01802 80x in all
   seven wedged dumps (Nov 10, 25, 28) and the driver's values in all
   thirteen healthy dumps. "The only register that differs is 0x001D"
   was therefore incomplete. What changes them, and whether it matters,
   is open (wedge.md, Nov 30 section). Later the same day: the wedged
   values are not specific to the wedge either — on Nov 25 the driver
   read them back for four hours before the wedge while the link
   worked. Lesson: a register the driver rewrites is not a register the
   driver controls, and a value found only in wedges is not yet a
   cause.

13. **"0x001D = 21 only in wedges"; "after a reload the first attempt
   is answered" (Nov 28–29).** 0x001D read 21 on the healthy,
   associated stick on 2026-11-30 (06:17, 09:01, 09:15): it is not
   specific to the wedge, and the planned write of 0x31 to a wedged
   stick (playbook step W1) was withdrawn before it was ever used. The
   second sentence holds for the six reloads that ended the
   beacon-loss episodes and for the manual reload of Nov 29 (no
   retransmission, success within the second), but in the watchdog's
   other 197 reloads in the same journals the first authentication
   frame went unanswered: a retransmission was logged and the answer
   came 2–5 s after the first `send auth`. One unanswered frame is not
   the wedge; a link on which nothing is ever answered is.

14. **0x0884 and 0x0E08 as wedge candidates (Nov 30 section; ERRATA
   #12).** On 2026-12-01 the watcher recorded the change of 0x0884 in a
   healthy session: at 23:53:21 one of the driver's reads of the
   register returned 0x00000000 and the driver's read-modify-write
   (read, OR bit 10, write; rtl8xxxu_core.c:1237–1239) wrote
   0x00000400, which then stayed. The link worked for 20 min 37 s after
   it, and on the healthy stick 0x00000400 did not affect the link.
   "What changes 0x0884" is settled: a wrong read, made permanent by the
   driver; it is not a marker of the fault. In the Dec 1 wedge 0x0E08
   read the driver's value throughout, so its changed bytes are not
   needed for a wedge either. What does mark that wedge, and the Nov 28
   one, is a wrong value in the RF register RF6052_REG_MODE_AG — the
   same pattern, a wrong readback written back by the driver (wedge.md,
   Dec 1 section).

15. **Bits 12–17 of RF6052_REG_MODE_AG called "the capacitor field";
   "Nov 28" and "the Nov 29 read" counted as two wedges (Dec 1, before
   review).** Nothing in the kernel sources names those bits for this
   chip (`rtl8xxxu_regs.h:1335–1340` names the channel and bandwidth
   bits; the crystal-capacitor code of rtl8xxxu is for other chips), so
   they are unnamed. The wedged stick read on Nov 29 15:02 is the Nov
   28 wedge, still unrecovered: the value is present in one earlier
   event, not two. Lesson: a field name borrowed from other chips is a
   guess, and an event is not a second event because it was read twice.

16. **"In all three wrong reads of that evening the driver's periodic H2C
   mailbox code ran inside the same channel-switch sequence; that is so in
   about 5 % of switches (75 of 1,560 in the healthy files)" (Dec 1
   section, wedge run).** The count came from a script that took the
   register watcher's reads of 0x0E08 for the driver's and did not require
   the mailbox read to be near a channel change. Recounted in the daily run
   of Dec 1 with an adjacency limit of 2 ms: of 16,388 mailbox reads in the
   ten files of that night, 24 were adjacent to a `rtl8xxxu_config()` call
   (21 inside a call, 3 at its end); three of the 21 were followed by a
   wrong read. The night holds four wrong reads, not three; a fifth that
   the first version of the counting tool reported was a lost-line
   artefact. With Nov 6 and Nov 29 21:15 there are six, and one more that
   was harmless (Dec 1, daily run section). *[Dec 1, later: "one more
   that was harmless" is withdrawn, see #17.]* In the same text, 0x0820 holds
   0x01000100 (`{0x820, 0x01000100}`, rtl8xxxu_core.c:124), not 0x00010001,
   and the event called "23:10:45" is at 23:12 by the file's rotation
   time. Lesson: a count of coincidences needs a distance limit, and a
   check of who issued each transfer.

17. **"The driver reads registers wrong in healthy sessions … six such
   reads are now known from healthy sessions" and "a seventh, harmless"
   (Dec 1, daily run section of wedge.md, README, STATE, BACKLOG and the
   journal entry of that run; committed 2026-12-01 12:50, corrected the
   same day before any push).**
   (a) It is six *reads* in two driver sessions, not six sessions, and
   one of the six (Dec 1 00:13:42) is the moment the wedge began, which
   the first reviewer had pointed out. Another (Nov 6) fell 0.35–0.37 s
   after the AP's frames had stopped, at the start of the Nov 6 outage,
   not on an undisturbed link. Four reads happened with the link going
   on working.
   (b) The seventh case (Dec 1 07:13), called harmless, cannot be told
   from lost capture lines (review 3): that channel change shows one
   write to 0x0840 instead of two and lacks the second read-modify-write,
   and lost lines produce exactly that. It is not counted any more.
   (c) Not published, for the record: in the same run "four of the seven
   reads in the home channel's pass" was taken for a finding (about
   0.09 % under an even spread). Review 3 rejected the test: the mailbox
   code runs every 2.07 s, about five scan slots, so its checks sit on
   every fifth slot, and the test ignored which changes had a check at
   all.
   (d) In the same run a script that did not unwrap the capture's 4096-s
   stamp reported a 10-s gap in the AP's beacons before the read of
   Nov 30 23:53; the health log showed none. A capture file longer than
   4096 s holds every stamp twice.
   Lesson: say what was counted (reads, sessions, changes); an event in
   a capture that loses 0.36 % of its lines is not an event until its
   lines are accounted for; and a test of "where in a periodic sequence"
   must start from what else in that sequence is periodic.

18. **"All six fell while the scan was on channel 11 or 12" (Dec 1,
   daily run section of wedge.md; README, STATE, BACKLOG and the journal
   of that run; committed 2026-12-01).** Does not hold. Events 7 and 8
   fell in slot 4 (the return from channel 4, home channel 11) and slot
   5 (the dwell on channel 5, home channel 6). Over 14 files (Dec 1
   22:45 to Dec 2 07:15) the mailbox reads inside channel changes
   spread over all 13 slots (1:10, 2:6, 3:0, 4:5, 5:3, 6:5, 7:3, 8:4,
   9:1, 10:5, 11:8, 12:4, 13:2; `out/exposure.txt` of the Dec 2 capture
   directory). The mailbox code's period is 2.080 s against scan slots
   of 423 ms, so where it lands drifts through the scan; three of Dec
   1's events lie within one hour. Lesson: a grouping by slot needs the
   exposure of every slot, counted in the same files.

19. **"Mutex at priv+424, buffer at priv+436" (journal of Dec 2, first
   half; never in wedge.md).** The offsets were taken from the kernel
   header of another version in `~/fwre/kernelsrc/`. The running module
   has the mutex at +392 and the buffer at +404, read from its code
   and, while it ran, through the page tables; `struct mutex` is 12
   bytes on this uniprocessor build. Found by the second review of Dec
   2, before publication. Lesson: offsets from a header are a guess
   about the binary; read them from the code that runs.

20. **"Which side reads wrongly cannot be told" and "what changes 0x0884
   and 0x0E08 is not known" (Dec 1, daily run section; Nov 30
   observations at the top of wedge.md).**
   (a) The two registers are written by the driver itself after a lost
   read: events 1, 4, 7 (0x0884) and 10, 12, 14 (0x0E08) in the Dec 2
   section, each with the read before it in the capture.
   (b) The wrong word is the host's buffer content from before the
   read: six of the seventeen words carry the two CRC16 bytes of the
   preceding 1-byte packet, which no register holds; and with the
   buffer moved off the mutex’s cache line the wrong reads stopped
   (0 in 38,508 channel changes against 8 in 21,380 with the unmodified
   module, same load, driver sessions 2 min to 68 h old). Dec 2
   section; still a hypothesis by the third review's verdict.
   Lesson: "a value the driver writes while scanning" was right about
   the write and wrong about the cause.

21. **"40 BF has no source in either hypothesis" (Dec 1, daily run
   section).** `40 bf` are the two bytes of the USB CRC16 of the
   preceding 1-byte mailbox packet (CRC-16/USB of the data byte 0x00 is
   0xBF40, low byte first). They are in the host's buffer because the
   DMA of a 1-byte packet writes three bytes (inferred). Six of the
   seventeen wrong words have this form.

22. **"The Nov 10 and Nov 25 wedges did not carry the value" (said of
   RF 0x18, Dec 1 section) and 0x0824 dismissed in the Nov 26 summary
   as a value the driver writes while scanning.** The dumps of those
   two wedges hold 0x0824 = 0x80000400 (Nov 10: the wrong-word form
   built from that session's 0x0884 value) and 0x80BF4000 (Nov 25: the
   form with the mailbox byte and the CRC bytes). Both are forms that
   only a lost read produces. *Hypothesis, not tried on those days:*
   the same fault as the wedge of Dec 2 11:31, which one write of
   0x0824 = 0x80390004 repaired (n=1). Dec 2 section.

23. **"Event 2 is why RF 0x18 read 0x0740B at 18:17 and 0x0040B at
   21:17 on Nov 29 (observed)" (Dec 1, daily run section).** Stated as
   an observation; it is an inference from two facts: the capture of the
   wrong read of Nov 29 shows the driver reading 0x08A0 instead of
   0x08B8 and writing RF 0x18 with bits 12–19 clear right after it, and
   the three-hourly readbacks go from 0740B to 0040B between 18:17 and
   21:17. Relabelled Dec 16 on the reviewer's remark (third review of
   that day). The same entry of the agent's run of Dec 16 had three
   figures wrong before its reviews (a capture file, a sum of channel
   changes, two time spans) and a baseline built from captures kept
   because a wedge followed; none of that reached this record. Dec 16
   section.

24. **"55,458 channel changes" beside "seven in 13,649 channel changes
    ... 28 were expected" (Dec 16 section and the status block above
    it).** Two counters are called channel changes there. 55,458 (the
    control build's thirteen nights), 52,488 (the scan load of Dec 2) and
    4,217 (the night before the A/B test) are what `tools/readbacks.py`
    calls config() calls: transfers closer than 5 ms, so a scan's hop to a
    channel and its return count as one. 13,649 (the archives' wholly
    associated files) and 45,125 count reads of 0x0800.
    **Dec 23 correction.** The Dec 20 recount for thirteen nights
    yielded 41,496 associated reads of 0x0800 across all lengths.
    Multiplying by 7/13,649 gives about 21, superseding 28 and the
    preliminary estimate of 22. Multiplying by 3/7,857 gives about 16
    for the subset kept independently of outages. Both extrapolations
    are descriptive because the faults cluster and exposure varies.
    See entry 27 for the count restricted to four-byte requests.

25. **"20-60 frames/s at first" from the stick after the wrong write of
    Dec 18 (Dec 18 section, the chain's table).** The helper of that run
    (`bulkcount.py`) counts every device of USB bus 1, the Pi's USB Ethernet
    adapter included, whose frames flowed while the agent worked over the
    cable. Counted for the stick alone: 17-25 frames a second in the 40 s
    after the wrong read, then 2-20 a second in bursts while it scanned for
    the reconnect attempts. The sentence keeps its substance (the stick went
    on receiving after the wrong write of RF 0x18; `tools/scanstats.py`
    reads the stick's transfers only and is unaffected). The same helper
    gave the first figures of the wedge of Dec 19 before they were
    recounted (`scripts/bulkcount2.py`,
    `~/wedge-captures/20261219-1707-wedge/`). Found by the second review of
    Dec 19. Dec 19 section.

26. **"bits 8, 9, 11, 12, 13, 15 and 24, 25, 31 are candidates" for the
    single-bit test of 0x0884 (BACKLOG item 3, `agent/STATE.md` and the
    capture README of Dec 19).** The word the driver wrote back on Dec 19 was
    0x83BF4400, the healthy value 0x000004D5: they differ in bits 0, 2, 4, 6,
    7 (the low byte), 14, 16 to 21 and 23 (byte 2 is 0xBF), and 24, 25, 31
    (byte 3 is 0x83). The list numbered byte 2 as 8 to 15 and left one bit
    out; its bits 8, 9, 11, 12, 13 and 15 do not differ at all. Right: bits
    16, 17, 18, 19, 20, 21, 23, 24, 25 and 31 (ten); bit 14 differs too and
    did nothing together with bit 10 (0x00004400, n=1). Nothing was tested on
    the wrong list, and this record names no bits ("which single bits of the
    two upper bytes matter"). Found by arithmetic in the daily run of Dec 20;
    held by its review. Dec 19 section.

27. **Dec 23. Exposure and state in the December A/B test.** The old
    0x0800 counts included eight-byte dumps. The Dec 19 association bin
    also contained 161 four-byte requests after the fault. The original
    stock totals 3,046, 3,351 and 3,182 become 3,043, 3,186 and 3,179
    through the respective cutoffs. Retire the pooled 9,579 figure.
    The control's 44,679 over fourteen nights included 42 dumps, leaving
    44,637 four-byte requests in associated bins. See [the recount and
    commands](wedge.md#dec-23-recount).

    Three wrong reads were captured. The two additional events proposed
    from logs were inconclusive. The 0x0900 change occurred before the
    first stock night and its cause is unknown. The Dec 19 0x0884 test
    took place with both 0x0900 and 0x0E08 altered. The natural failure
    occurred once on Dec 19. Nine frames arrived over 71 minutes.
    See the [Dec 20 audit](https://github.com/FlorianTyroller/rtl8192cu-fw/blob/e6a48fb01206d4306aaa9cebb04bc49ebf54ce62/agent/audits/2026-12-20.md).

28. **Dec 23. Scope of the alignment experiment.** Aligning the start of
    the four-byte buffer separates it from the preceding mutex on this
    host. The next union can still occupy the same cache line. The
    original patch comment overstated both the isolation and the
    certainty of the timing mechanism. See [the upstream comparison](upstream.md).

29. **Dec 23. Duration of the Dec 2 comparison.** The stock windows in
    `20261202-0830-daily/out/callcounts.txt` span 1,857 and 3,617 s,
    totaling 91 min 14 s. This replaces the earlier 92 min summary.
    The two control windows span 10,803 and 2,707 s (225 min 10 s).
    These intervals specify analysis cutoffs. The request logs include
    additional short runs, and individual scan requests often took
    longer than the configured five-second interval. The event counts
    for the four windows are unchanged.

30. **Dec 27. "The weak signal survived a module reload."** After the
    reload of Dec 27 08:56 the station's signal read −48 dBm in 5 and −50 dBm
    in 3 of the eight rows of the next four minutes, and the one scan
    between the load and the association
    (`bss.log` 08:56:57, scan age 2 s) listed the access point at 87 %,
    about −33 dBm. The sentence left that reading out, and "survived"
    said more than one reload can show. (The "15 of 16 samples" that stood
    here and in the Dec 27 section were the review's correction of Dec 29.)
    The heading of the [Dec 27
    section](wedge.md#dec-27-daily-run-session-4s-last-day-counted-the-weak-signal-is-that-of-the-cck-frames-only-after-a-module-reload-the-station-read-weak-one-scan-strong),
    STATE, BACKLOG and WAITING were corrected on Dec 29 after the weekly
    audit; the commit headline of Dec 27 and the journal entry keep their
    words and carry a note. The weak-period scan lines at 84 to 95 % stay
    unexplained.

31. **Dec 27. Figures of the frame classes and of the dumps (wedge.md
    "Dec 27").** "Other BSSes moved by 0 to 4.6 points" left out one BSS
    seen in three strong lines (6.9 points lower in the weak lines). "The
    same to within 2 dB" for the frames that are not CCK: the unicast
    medians spread over 4 dB (−25 to −29 dBm). "About 14 dB" for the CCK
    frames: the logger's values are 16 dB apart. "Three hours of two
    strong blocks": two files of 75 minutes (2.5 hours). The dumps: no
    word passes the strict test; the mailbox words separate the classes by
    range only, among 16 words that vary inside each class. "4,681
    transfers not judged" was the count of `suspects.py`: 4,677 longer
    than 2 ms and 4 without a completion line. Session 4 lasted 71.6
    hours; 71.2 were counted. All corrected on Dec 29.

32. **Dec 27 and 28. Scan labels in the repository.** The BSS labels of
    the scan log (`bss.log`) are the first 24 bits of the hash of a real
    address: with a guess at the first bytes they can be reversed, so
    they are network identifiers. They stood in the Dec 27 section of
    wedge.md, in STATE and in the journal, with channels and the note
    which of them carry the home network. Replaced by the pseudonyms of
    wedge.md (AP-P, AP-R1, BSS-1 to BSS-5) on Dec 29; the scan logger
    writes salted labels since then, with the salt kept on the Pi. The
    git history keeps the labels: it was not rewritten.

33. **Dec 29, corrected Dec 30. "The turns of the signal lie at clock minutes
    that recur."** The note of Dec 29 counted the turns of Dec 24 to 29 (ten
    of 17 at :27 to :38; seven of eight from weak to strong) after those
    minutes had been noticed in the same data, and WAITING.md and BACKLOG 19
    read them as a property of the signal: the text put to the user said
    "most of the turns happen at the same clock minutes", and the time
    window for the restart of the router was justified with "almost only
    around :27 and :37". The same count over the whole logger record (Nov 12
    to Dec 30; 72 turns) shows the concentration in that period only: before
    Dec 24, 6 of the 23 turns from weak to strong lie at :27 to :38 (26 %,
    where chance puts 20 %); from Dec 24, 8 of 12; and three of the four
    turns to strong of Dec 29 and 30 lie outside. Marked and reworded on
    Dec 30 in the Dec 29 section, STATE, BACKLOG and WAITING. The nightly
    turns (10 of 72 between 01:14 and 01:54, on 8 days) were noticed after
    the data were listed as well: no test. The review of Dec 30 found a
    rhythm that fits the turns since Dec 24 (10 of 25 lie 50 to 72 minutes
    after a session slot of the router's 8-hourly client B; 3 of 47 before):
    also found after the fact. A test with the band and the criterion fixed
    beforehand covers Dec 31 to Jan 6 (BACKLOG 19 e).

34. **Dec 30, corrected Dec 31. "The station left its access point three
    times on Dec 30."** The third event, "at 10:46:09, in the seconds of
    this run's read of the whole journal", was not an event of the station.
    The journal line is the sudo entry of that run's own search, whose
    command text holds the pattern "for new auth to"; the same line was the
    one match of "CTRL-EVENT-DISCONNECTED" in the journal count of that day.
    The kernel log of the boot since 08:20 ends at 09:03:17 with two such
    requests. wedge.md "Dec 30", STATE, BACKLOG 14 and the journal of Dec 30
    said "three times"; STATE's lesson that a heavy read of the journal
    coincided with a reassociation is void. Marked on Dec 31 in the Dec 30
    section, STATE and BACKLOG. The rule now in STATE, "Next run" 3: count
    events of the journal from lines of the kernel or the supplicant, in an
    extract made on homesever without `sudo` lines. The review of Dec 31
    also found that "by its own decision" cannot be told from a request of
    the access point (a transition request), which nothing logs here.
    Two figures of the first draft of the Dec 31 section were corrected
    before it was written: 11 changes of 0x001D at :26 to :29 were 12 (the
    band had been widened after the data were listed; published for :27 to
    :29), and the nightly turns of Dec 26, 28 and 29 were turns to weak, not
    to strong.

35. **Dec 30, corrected Jan 1. "4,885 config() calls (the carried total; the
    per-file lines sum to 4,471: the difference is calls that straddle a
    file's end)."** The per-file lines of `tools/readbacks.py` ("per hour:
    config() calls N") are a rate: calls per hour of capture in that file
    (`counts['windows'] / hours`, readbacks.py:673-675). Their sum is no
    count of anything. The carried totals stand, for that day and for every
    session (a call is counted once, with the state carried from file to
    file). The clause stood in BACKLOG 14, STATE and the journal of Dec 30.
    In the journal it was the answer to the review of that day, which had
    found that the per-file counts add up to 4,885 and not 4,471: the
    reviewer was right, and the reply that called the recount "not right"
    was wrong. Found on Jan 1, when the same sum (10,139 against 12,446 over
    35 hours) could not pass for calls that straddle. Marked in STATE and
    BACKLOG; the journal is append-only and keeps the entry.
