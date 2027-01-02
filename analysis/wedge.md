---
title: "The wedge investigation"
redirect_from:
  - /analysis/wedge.md
---

# The wedge investigation

## Dec 23 recount

The Dec 21 and 22 jobs stopped before collecting the planned follow-up
nights. The A/B comparison is incomplete. The alignment control was
verified again on Dec 23 (the [daily run](#dec-23-daily-run-the-first-three-days-of-the-control-build-and-0x0900)).
Florian [reported the scan failures](https://lore.kernel.org/linux-wireless/010201a2a08b67e7-4a732f55-fa42-4db3-8d2c-ef1c4cf793f0-000000@eu-west-1.amazonses.com/)
on linux-wireless on Dec 23. The [report and validation plan](upstream.md)
track the open 6.18.y question. The upstream separate allocation has
only been checked against source here.

The table counts four-byte USB read requests for 0x0800, excluding the
eight-byte register dumps. These are exposure counts. The errors in the
next column include reads of other registers. For each outage the window
ends at the bad read's callback, even in the middle of a five-minute bin.
The Dec 19 control experiment after recovery is outside the window.

| Window | Four-byte requests | Dumps excluded | Wrong reads captured | Outages |
|---|---:|---:|---:|---:|
| Stock Dec 17–18 through RF readback fault | 3,043 | 3 | 1 | 1 |
| Stock Dec 19 from 06:00 through 0x0884 fault | 3,186 | 4 | 2 | 1 |
| Stock Dec 19–20 overnight | 3,179 | 3 | 0 | 0 |
| Alignment build Dec 3–16, thirteen nights | 41,457 | 39 | 0 counted | 0 |
| Alignment build Dec 16–17 | 3,180 | 3 | 0 counted | 0 |
| Alignment build, night Dec 22–23, channel 1 | 3,319 | 3 | 0 | 0 |
| Alignment build, day Dec 23 08:35–16:28, channel 1 | 2,596 | 3 | 0 | 0 |
| Alignment build, Dec 23 17:35–22:45, channel 11 (session 2) | 1,622 | 3 | 0 | 0 |
| Alignment build, Dec 23 22:57–Dec 24 08:41, channel 11 (session 3) | 3,048 | 0 | 0 | 0 |
| Alignment build, Dec 24 09:20–Dec 25 08:34, channel 11 (session 4) | 7,367 | 8 | 0 | 0 |
| Alignment build, Dec 25 08:34–Dec 26 08:35, channel 11 (session 4, the rest) | 7,683 | 8 | 0 | 0 |
| Alignment build, Dec 26 08:35–Dec 27 08:33, channel 11 (session 4, its last day) | 7,684 | 8 | 0 | 0 |
| Alignment build, Dec 27 08:45–15:30, channel 11 (session 5, with session 4's last eleven minutes) | 2,210 | 3 | 0 | 0 |
| Alignment build, Dec 27 15:35–Dec 28 08:34, channel 6 (session 6) | 5,583 | 5 | 0 | 0 |
| Alignment build, Dec 28 08:34–Dec 29 08:32, channel 6 (session 6, its next 24 hours) | 7,396 | 8 | 0 | 0 |

The row of Dec 23 08:35–16:28 ends at the wifi-watchdog's reload of Dec 23 16:28:06, which
ended that session during an outage upstream (the [wedge run](#dec-23-wedge-run-an-outage-upstream-the-watchdogs-fallback-and-a-reboot-of-the-pi) of Dec 23).
The two rows below it are the two sessions counted on [Dec 24](#dec-24-daily-run-the-pi-stopped-three-times-in-the-night-two-sessions-counted-monitors-made-persistent):
the first ended when the Pi stopped without a clean shutdown, the second began with
the boot after the third stop of that night (the Pi's stops are no wedges: the
link and the registers were healthy to the last record of each).
The next three rows are session 4 (from the boot of Dec 24 09:19, ended by the daily run's own
reload of Dec 27 08:56): its first 23 hours, counted on
[Dec 25](#dec-25-daily-run-the-first-23-hours-of-session-4-counted-two-beacon-rate-episodes-a-window-of-a-weaker-signal),
its next 24 hours, counted on [Dec 26](#dec-26-daily-run-the-rest-of-session-4-counted-the-signal-weak-for-most-of-two-days-0x001d-changes-at-27-to-29-of-weak-hours),
and its last day, counted on
[Dec 27](#dec-27-daily-run-session-4s-last-day-counted-the-weak-signal-is-that-of-the-cck-frames-only-after-a-module-reload-the-station-read-weak-one-scan-strong).
The last two rows are session 5 (to the stop of the Pi on Dec 27) and session 6 (the boot after
it, on channel 6), counted on
[Dec 28](#dec-28-daily-run-the-pi-stopped-again-and-the-home-network-moved-to-channel-6-two-more-sessions-of-the-control-build-counted);
the next 24 hours of session 6 were counted on
[Dec 29](#dec-29-daily-run-session-6-counted-on-the-weekly-audit-of-dec-27-applied-the-turns-of-the-signal-lie-at-clock-minutes-that-recur).
The counts of these rows are about the transfers that were captured and judged; what was not
judged is listed in the sections of each day.

Counts use bins with at least 100 mailbox reads in 300 s as a proxy for
association. The long test had zero counted errors. The differing Dec 4
read remains undecided. The windows differ in channel, duration and
state. Pooling them would give a misleading rate.

**State across all three stock windows.** 0x0900 was zero on Dec 17 at
09:29:54. All 23 dumps from Dec 17 12:27 through Dec 20 06:27 show
0x83040000 there. The other 137 archived dumps show zero. No capture
covers the transition. A stale read is one hypothesis (one change,
excluded from the counts). Comparing against the session's value misses
a persistent change. The two additional reads proposed from Dec 18 logs
are also hypotheses (review could not tell). Three reads were captured.

**Dec 19, one natural 0x0884 outage.** Zero frames arrived in the first
four seconds after the write and nine in 71 minutes. Restoring 0x000004D5
brought the link back in three seconds. Writing 0x83BF4400 again reproduced
the failure once with 0x0E08 at 0x00BF2800 and 0x0900 at 0x83040000.
See the Dec 19 section for the other values tested.

### Reproducing the recount

Run from the repo in Bash with the original private archives. The device
number and cutoff stamps are specific to these files. The error counts
come from the separate readback analysis documented below.

```bash
base=~/wedge-captures
count_reads() { python3 -I tools/assocsplit.py --device 1:013 "$@"; }
count_reads --stop-at 496081292 "$base"/20261218-0808-wedge/pi/usbmon-wifi.log.{8..1}.gz
count_reads --stop-at 2770883170 "$base"/20261219-1707-wedge/pi/usbmon-wifi.log{.8.gz,.7.gz,.6.gz,.5.gz,.4.gz,.3.gz,.2.gz,.1.gz,}
count_reads "$base"/20261220-0830-daily/pi/usbmon-wifi.log.{8..1}.gz
mapfile -t nights < "$base"/20261220-0830-daily/out/longlist.txt
count_reads "${nights[@]}"
count_reads "$base"/20261217-0830-daily/pi/var/log/usbmon-wifi.log.{8..1}.gz
grep -h '^0900:' "$base"/20261220-0830-daily/pi-controls/dump-* | cut -c1-17 | sort | uniq -c
b24="$base"/20261224-0830-daily/pi2
count_reads --device 1:004 "$b24"/usbmon-wifi.log.{11,10,9}.gz "$b24"/session2-log.8-part1.gz
count_reads --device 1:004 "$b24"/session3-log.8-part2.gz "$b24"/usbmon-wifi.log.{7..1}.gz "$b24"/usbmon-wifi.log
```

## Dec 23, daily run: the first three days of the control build, and 0x0900

The first device run since Dec 20. The control build was still in memory
(114 of 114 known symbols), with no reload and no register write since.
Since Dec 22 at 18:15 the AP is on channel 1 (a channel switch without a
disconnect). One review of the counts (review 1 of that run): they hold;
the hypothesis on 0x0900 below cannot tell.

- Watcher, Dec 20 09:00 to Dec 23 08:30 (1,688 lines): 0x0884, 0x0E08 and
  0x001D kept the session's values; only RCR changed (844 scans).
- health.log, Dec 20 08:40 to Dec 23 08:32 (8,625 samples): the beacon-loss
  counter is 0 in every sample; no tx failure. The journal of the three days
  holds no disconnect, no beacon loss and no state change.
- Beacon rate: no episode by rule L or A in era E8 (channel 11, 2.40 days,
  median 8.8) or E9 (channel 1, 0.60 days, median 9.4); eras are compared
  within a channel only. Three mild runs of 7.6-7.9 beacons/s in E8, each
  without a beacon loss.
- The captured night (Dec 22 22:00 to Dec 23 08:31): 0 wrong reads by the
  three rules of `tools/readbacks.py` (the RF 0x18 readback, the MAC
  registers as last written, 0x0820 other than 0x01000100) in 4,374
  config() calls; no read of 0x0884, 0x0E08, 0x0824, 0x0820, 0x0800 or
  0x0900 differed from the session's value (41,222; 41,223; 7,271; 7,267;
  3,346; 3,346 reads).

**0x0900 (REG_FPGA1_RF_MODE), observed.** It read 0 in the 24 dumps from
Dec 20 09:27 to Dec 23 06:27 and in 3,346 captured reads, all on the control
build. In the session of the unmodified build it read 0 up to the dump of
Dec 17 09:27 and 0x83040000 from that of 12:27. The driver rewrites the
register at every channel change: `rtl8xxxu_gen1_config_channel`
(rtl8xxxu_core.c:1230-1240 of the built source) reads 0x0800 and writes it
back with bit 0 cleared, reads 0x0900 and writes it back with bit 0 cleared,
then reads 0x0884 and writes it back with bit 10 set. The capture shows that
order (404 of 404 reads of 0x0900 on Dec 19, each followed by a write of the
value read). Hypothesis (review: cannot tell): the change of Dec 17, between
09:29:54 and 12:27, was one read of 0x0900 that returned the word last placed
in the driver's buffer, the 0x83040000 of the write to 0x0800 one transfer
earlier, which the driver then wrote back. The same capture would result if
the device or the bus had returned that word, and a write by the firmware is
not excluded. No archived capture holds the change. Zero changes in 11
captured hours cannot separate the two builds at one change in about 72
hours. Only a capture of a change decides it. Since Dec 23 09:08 the ring
keeps about 40 hours.

**Wrong reads of 0x0820, listed (not reviewed).** Of the 26 captured reads
of 0x0820 that did not return 0x01000100 (archives of Nov 29 to Dec 19),
nine returned the word of the write to 0x0824 one transfer earlier (Nov 29;
Nov 30 twice; Dec 1 twice; Dec 2 three times; Dec 19). In all nine the
driver's next write to 0x0840 carried bits 12-19 clear and the next readback
of 0x08B8 showed them clear; the readback before the wrong read showed 0x07
once and 0x00 eight times. The other seventeen returned an RF readback word
with the rest of their channel change missing from the capture (Dec 2 under
the scan load, on both builds; Dec 4 on the control build): the form
`tools/readbacks.py` sets aside, not counted.

## Dec 23, wedge run: an outage upstream, the watchdog's fallback, and a reboot of the Pi

The hourly check started this run at 17:08 for a wedge that was none. The
stick was not wedged: no register read differed from the session's value
and it went on sending and receiving. One review (review 1 of that run:
the facts hold as worded below; `~/wedge-captures/20261223-1708-wedge/`).

- **What happened (observed).** At 16:24:04 the Pi's Ethernet link to the
  router went down and one second later the stick lost its AP: an outage
  upstream from 16:24:04 to 16:34:03 (n=1), consistent with a router restart
  (inferred: the router answered DHCP again at 16:34:37 and AP-P answered
  the stick again at 16:34:52, then on channel 11). A channel change alone
  shows nothing: AP-P changed channel without a restart on Dec 18 and Dec 22.
  On the control build the stick associated with the repeater AP-R1 (key
  handshake completed 16:24:09) and with a third BSS of the SSID on channel 9
  (16:24:26), was thrown off by both within seconds, and no activation found
  the SSID again until 16:34.
- **The stick worked (observed).** In the four minutes after the loss it
  sent 206 probe requests and received 1,872 broadcast and 113 unicast
  transfers (85 of the unicast within 40 ms of one of its own probes).
- **The watchdog acted (observed; the unit `wifi-watchdog`).** Its log-only
  mode lasts only while eth0 has a carrier. It reloaded rtl8xxxu at 16:28:06
  and 16:29:21, and at its fifth failed check (16:30:37) it moved
  `/etc/modprobe.d/rtl8xxxu-edimax.conf` to `.disabled` and loaded the
  vendor driver rtl8192cu "for good", which it reloaded twice more.
  Inference (review: holds as an inference): these actions followed the
  outage, not a fault of the stick or of the control build. Its checks ran
  with eth0 down, the vendor driver found no AP either before 16:34, and
  the stick associated 49 s after eth0's link returned. Whether the control
  build would have reconnected by itself once AP-P was back was not tested:
  the watchdog had replaced it before then.
- **The session of the control build ended at 16:28:06** after 3 days
  7 h 48 min, by that reload. Its last day, 08:35 to 16:28 (eight files,
  472.0 min): 0 wrong reads by the three rules of `tools/readbacks.py` in
  3,616 config() calls; 0 in 2,596 four-byte reads of 0x0800 in associated
  bins; six registers at the session's value in 79,380 reads (0x0884
  31,010; 0x0E08 31,014; 0x0824 5,983; 0x0820 5,976; 0x0800 2,698; 0x0900
  2,699; about 28,300 of the first two are the register watcher's own). Era
  E9 (channel 1, 0.92 days, median 9.4): no episode by rule L or A. The
  journal from 08:38:29 to 16:24:04 has no wlan0 event. Of the session's
  79.8 h, 18.4 h were captured and counted; 1,232 transfers longer than 2 ms
  were not judged.
- **Why the check saw a wedge (observed).** With rtl8192cu the logger writes
  `beacon/s=-`: that driver reports no beacon counter to the station dump.
  The check counts a sample as bad whose rate is "-" or below 2, so at
  17:08:04 it found twenty bad samples. The beacons did arrive: 9.27 receive
  transfers of beacon length a second in the capture of that driver (9.44
  with the control build), and pings through wlan0 passed.
- **The Pi rebooted (observed); the cause cannot be told.** The old boot's
  journal ends at 16:42:16 with no shutdown lines. It lived on: health rows
  to 16:43:23, its capture to about 16:43:26. The kernel started at 16:43:46
  and journald logged the old journal "corrupted or uncleanly shut down".
  The records exclude the watchdog's own reboot (it needs ten failed checks;
  the count was cleared at 16:35:27) and an orderly reboot. They leave open a
  loss of power, a hang or kernel panic followed by the hardware watchdog
  (armed at 60 s), a reset by hand, and a hang in the vendor driver. It came
  9 min 14 s after the vendor driver was last loaded.
- **Restored 17:34:41 to 17:39:15 (observed).** The modprobe file moved
  back, the vendor stack removed, rtl8xxxu loaded: associated with AP-P at
  the first attempt (channel 11), 9.1 to 9.4 beacons/s from 17:35:55, the
  control build in memory (114 of 114 symbols), the three read-only monitor
  units recreated. A new session of the control build (era E10) runs from
  17:34:49 on channel 11. The register values right after the load are the
  driver's init-table values and were the same under the vendor driver: they
  are a record, not the proof of the build.

**What this changes.** Nothing for the hypothesis: no wrong read and no
wedge on the control build in 18.4 captured hours. For the method: an outage
of the router longer than about six minutes makes the watchdog replace the
control build by the vendor driver and end the session, and the next hourly
check reports a bad link because of the missing counter. A wedge run reads
first which driver is bound and what the journal says (STATE, "Next run").
The watchdog's rule is the user's; a change of it is proposed in STATE under
"Setup requests".

## Dec 24, daily run: the Pi stopped three times in the night; two sessions of the control build counted; monitors made persistent

The daily run of Dec 24 found the Pi up 9 h 36 min: it had started again at
22:55:26 on Dec 23, after three stops without a clean shutdown. One review
(review 1 of that run: the two counts hold; the cause of the stops and the
meaning of the SoC's power-management registers are "cannot tell"; statements
of the first draft that did not hold as worded are corrected below;
`~/wedge-captures/20261224-0830-daily/`).

- **What happened (observed).** The boot from Dec 23 16:43:46 logged nothing
  unusual in its last hour: the hourly check's two logins (21:07:55, 22:07:55),
  two group rekeys, the five-minute scans and the timer runs; no Ethernet link
  event, no sudo. Its last records: journal 22:45:09; register watcher 22:45:24
  (0x0884, 0x0E08 and 0x001D at the session's values, RCR back after the scan);
  MODE_AG logger 22:39:01 (0x0740B, connected); capture 22:45:41 to 22:45:42
  (18.2 s after the driver's last RCR write, which the watcher logged at
  22:45:24); logger 22:45:55 (9.3 beacons/s, -32 dBm, beacon loss 0; the next
  row was due at 22:46:25). No later record of that boot reached the SD card.
  (The review could not tell this bracket from a first listing whose origin was
  misdescribed; a second one on one clock gives the 18.2 s:
  `out/lastanchor-2.txt`, `out/fileparts-8.txt`.)
  Appended log data can stay in the page cache for about half a minute (an
  assumption, not measured on this Pi), so the boot wrote its last record
  between 22:45:56 and about 22:46:20; if it hung first, the reset came later.
- **Two short boots (observed).** By the journal's monotonic stamps their
  journals end at 74.7 s (514 lines) and 39.5 s (307 lines). In the boot that
  lived the driver is loaded at kernel time 76.3 s and the stick associates at
  102.2 s. The first short boot may have reached the driver load (up to about
  110 s by the same assumption); the second ended before it (at most about
  75 s). Neither left a line in the capture, which starts about 107 s into a
  boot.
- **The boot that lived (observed).** Kernel start 22:55:26 (`uptime -s`, read
  10 h later), association 22:57:08, clock synchronised at 22:57:55. The old
  boot's last record and this kernel start lie 9 min 31 s apart; by the bound
  above the stop lies 9 min 6 s to 9 min 30 s before it.
- **Unclean ends (observed).** journald logged "corrupted or uncleanly shut
  down" in the boot after the long boot's stop and in the boot after the second
  short boot (and on Dec 23 in the boot after the stop of 16:43); it logged
  none after the two clean reboots of this run (0 of 2). The first short boot's
  end left no such line. The review corrected three statements of the first
  draft: ext4's "orphan cleanup" appears after clean reboots as well and is no
  sign; the Model B Rev 2 has no voltage detector, so `get_throttled` and the
  absence of voltage messages say nothing; and a hardware watchdog resets
  within about 16 s if the kernel itself dies but 60 to 76 s after PID 1 stops
  petting, so the timing of the night cannot tell a watchdog reset from a
  power cycle.
- **No cause is known.** No kernel log of any boot holds a message of storage,
  USB or crash kind before a stop (pattern list: `scripts/pi-kerrors.sh`; the
  kernel log of the long boot reaches back to Dec 10). The watchdog script took
  no part (the gateway answered). The link and the registers were healthy to
  the last record: this was no wedge. Hypotheses, none tested: power (the
  review: a Model B Rev 2 is known for power-related resets), a kernel hang or
  panic, storage, a reset by hand.
- **The power-management registers (observed; meaning not established).** Read
  through `/dev/mem`, read-only, on Dec 24:

  | offset | boot after the night's last stop | after two clean reboots |
  |---|---|---|
  | 0x00 | 0x0000706d (08:51) | 0x0000706d (09:41) |
  | 0x10 | 0x0000706d (08:51, 09:08) | 0x0000706d (at boot, 09:13, at boot, 09:21, 09:41) |
  | 0x1C | 0x00000122 (08:51, 09:08) | 0x00000122 (same five readings) |
  | 0x20 | 0x00001000 (08:51) | 0x00000000 (09:41) |
  | 0x24 | 0x000ce9d3, 0x000e51a4 | 0x00091162, 0x000beddb, 0x0008a3ac, 0x000e7ba4, 0x0008e171 |

  The word at 0x24 changes with the watchdog's feed. Their names and bit
  meanings were not looked up (no source at hand): the review and the agent
  remember different offsets for the reset-status register (0x20 and 0x10), and
  the offsets 0x00 and 0x10 return the same word. Hypothesis (review: cannot
  tell): the word at 0x20 keeps a mark that a power-on reset sets and a
  commanded reboot does not. One reading on each side, at uptimes of 9.9 h and
  23 min. `wifi-rstslog` logs all five words at every boot from now on; a
  power-cycle by hand would give the reference.
- **The control build (observed; review: the counts hold).**
  - Session 2, Dec 23 17:34:49 to the stop, channel 11, four files (5 h 11 min;
    the first holds 20 minutes of the vendor driver and the load): 0 wrong
    reads by the three rules of `tools/readbacks.py` in 3,040 config() calls.
    The one flagged read is the first RF 0x18 readback after the load (0x07401
    against 0x0F401, BACKLOG 6), set aside. 0 differing reads of six registers
    after the load (52,213 reads of 4 bytes in all; six differing, all inside
    the init: staging values that the driver overwrote within 2.6 s). 1,622
    four-byte reads of 0x0800 in associated bins. The watcher's 123 lines with
    only RCR changing; three dumps with 0x0900 = 0; the beacon-loss counter 0
    in 622 rows; no episode by rule L or A in 620 healthy samples (median 9.1).
    Limits: 754 transfers longer than 2 ms not judged; the six-register and
    0x0800 totals include the vendor driver's reads before the load (it reads
    0x0800 in 4 bytes too; a file of it alone gives 66 such reads, none in
    associated bins); about 110,000 of the control reads are the watcher's own.
  - Session 3, Dec 23 22:57:08 to Dec 24 08:41, channel 11, nine files: 0 wrong
    reads in 3,038 config() calls; 3,048 four-byte reads of 0x0800 in associated
    bins; 24,601 reads of six registers, 0 differing (0x0900 = 0 in 3,075);
    1,166 healthy samples, no episode by rule L or A (median 9.0); the journal
    with no disconnect and no beacon loss. Limits: 78 transfers longer than 2 ms
    not judged; no register watcher and no dump ran in this session (transient
    units, removed by the stop). The two sessions are not comparable workloads.
- **What this changes.** Nothing for the hypothesis: no wrong read and no wedge
  on the control build in the 5.2 captured hours of session 2 and the 9.7 of
  session 3. For the method: the register watcher, the MODE_AG logger and the
  three-hourly dump are persistent units since Dec 24 09:07 (`tools/pi-units/`;
  verified by a clean reboot), because every stop of the Pi removed the
  transient ones, and `wifi-rstslog` records the power-management words at every
  boot. What would tell the causes of the stops apart (the review's list,
  BACKLOG 18): the words at boot after a power-cycle by hand and after a
  deliberate watchdog expiry, the supply voltage from outside, a serial console
  or pstore.

## Dec 25, daily run: the first 23 hours of session 4 counted; two beacon-rate episodes; a window of a weaker signal

The daily run of Dec 25 found the Pi up 23 h 13 min (one boot since Dec 24
09:19:00), the control build in memory and the link healthy. One review
(review 1 of that run: the count holds with corrections to its wording; a
statement about two beacon-rate episodes did not hold as worded and is
corrected below; `~/wedge-captures/20261225-0830-daily/`).

- **Session 4, Dec 24 09:20:49 to Dec 25 08:34:31, channel 11 (observed;
  review: the count holds).** Twenty capture files, 4,494 to 4,498 s each,
  no gap of 2 s or more inside a file; 2 to 7 s lie between two files and
  the parser lost 25 lines, so this is a count of the transfers that were
  captured. 0 wrong reads by the three rules of `tools/readbacks.py` in
  9,820 config() calls; 229,083 four-byte reads of six registers (0x0884,
  0x0E08, 0x0824, 0x0820, 0x0800, 0x0900), 0 not at the session's value;
  7,367 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in 7,368
  reads and in eight dumps; the register watcher's 550 lines with 0x0884 and
  0x0E08 at the session's values; the beacon-loss counter 0 in 2,787 rows;
  no disconnect in the journal of the boot. Limits: 3,696 transfers longer
  than 2 ms not judged; eight reads of another length of each of four
  registers not judged; two callbacks of 0x0820 reads lost; the journal holds
  no kernel line in the session.
- **Two episodes of a lower beacon rate, Dec 24 19:37 to 19:52 (observed;
  cause not known).** By rule A 19:37:35 to 19:43:35 (13 samples below
  7.5/s, lowest 6.2) and 19:45:35 to 19:52:05 (13, lowest 6.8); by rule L
  19:37:35 to 19:43:05 and 19:47:05 to 19:52:05. Beacon-loss counter 0, no
  reconnect, the logger's signal -32 to -36 dBm. No episode by either rule in
  the 7.4 days of eras E5 to E11. Both lie in a capture file. The completed
  receive transfers of the stick that carry one beacon each (441 or 442
  bytes: a 24-byte descriptor, 32 bytes of PHY status and a frame of 385 or
  386 bytes by the first descriptor's fields, rate 1 Mbit/s; the frame type
  and the sender are not visible in the text capture) fell from a mean of
  524 per minute (19:30 to 19:36) to 428 (19:37 to 19:51) and rose to 528
  (19:52 to 19:55), in step with the logger's rate. The other transfers fell
  too (about 934 to about 803 per minute; 9 of the 15 minutes have fewer
  transfers in all than any minute outside). So fewer frames of the network
  reached the host in those minutes, beacons among them; whether the access
  point sent its beacons cannot be seen here. A first draft said that the
  rest of the traffic went on unchanged and that the beacons fell by 17 to
  33 %; both were wrong (review).
- **A window of a weaker signal, Dec 24 23:29 to Dec 25 01:27 (observed;
  what it was is not known).** The logger's signal read -50 dBm (in six runs
  of rows, broken by five single rows at -25 and -29 dBm) from the row
  23:29:05 to the row 01:26:35, against -36 to -32 dBm before and after, at
  an unchanged beacon rate and without a disconnect. In the capture, byte 5
  of the beacons' PHY status (`cck_agc_rpt_ofdm_cfosho_a` of
  `struct rtl8723au_phy_stats`, rtl8xxxu.h:608; the struct the CCK signal is
  computed from by `cck_rssi()` at rtl8xxxu_core.c:5700, a function whose
  definition is not in the local source) switched from the 0x5x form to the
  0xcx form in the five seconds from 23:29:00 and back between 01:26:46 and
  01:26:47, every beacon on one form on each side. The review: the logger's
  signal and this byte are probably one measurement, so that they step
  together is expected and tells little. An earlier such window: Dec 23
  12:30 to 16:22 (464 rows at or below -46 dBm), before the router's outage
  of 16:24.
- **0x001D and byte 0x1E in that window (two unnamed bytes of REG_RSV_CTRL;
  observed).** The watcher saw 0x001D go from 0x31 to 0x21 at 01:26:50,
  three to four seconds after the signal's return, and stay there; it saw
  no change at the fall (23:29) and an excursion to 0x21 for exactly 50
  samples at 00:28:09 to 00:28:59, with the beacons' byte 5 unchanged. Byte
  0x1E read 0xCE in the dumps of Dec 24 09:27 to 21:27 and 0x3E from 00:27.
  Three transitions of one against the other do not go together (review:
  holds), so "0x001D follows the signal" is not supported; whether the
  change at 01:26:50 and the return step are connected cannot be told (n=1).
  A possible confounder of the excursion (review): it began 55 s after the
  register dump of 00:27; the other seven dumps of the session were followed
  by none. *(Dec 26: changes of the byte also came in hours without a dump,
  so the dump does not explain the changes of that day; whether it played a
  part in the excursion is not shown (n=1). See the next section.)*
- **The check of 06:08 (observed; cause not known).** The hourly check of
  Dec 25 logged "Pi unreachable over Ethernet" once: its SSH connection
  reached the Pi's sshd and was closed before authentication about 20 s
  later (the check's own label; an SSH failure, not an Ethernet one, by the
  review). The Pi's logger, register watcher, capture and minute timer ran
  without a gap through that minute, and the kernel log has no link event.
  Three such lines in 592 checks.
- **The power-management registers (not established).** No source on
  homesever or on the Pi names the registers of the SoC's power-management
  block (the kernel headers on the Pi have no `drivers/`; `bcm2835-pm.h`
  holds only a struct). The live device tree names the region ("pm",
  0x7e100000 on the bus, 0x114 bytes, compatible `brcm,bcm2835-pm` and
  `brcm,bcm2835-pm-wdog`; one reading). The words stay logged by offset. The
  word at 0x20 read 0x00000000 at 23 minutes and at 23.2 h of uptime after a
  clean reboot (four readings of one boot).
- **What this changes.** Nothing for the hypothesis: no wrong read and no
  wedge on the control build in the 23.2 captured hours of session 4. For
  the method: `scripts/signaldays.py` of the capture directory lists the
  logger's signal by day and its weak windows, and `scripts/byte29edge.py`
  shows the beacons' PHY status byte 5 per second.

## Dec 26, daily run: the rest of session 4 counted; the signal weak for most of two days; 0x001D changes at :27 to :29 of weak hours

The daily run of Dec 26 found the Pi up two days (one boot since Dec 24
09:19:00), the control build in memory and the link working. Two reviews
(`~/wedge-captures/20261226-0830-daily/`): the first corrected the wording of
the bullets below and the limits of the count; the second held the reading of
one differing read as an inference and wrote the sentence of the count.

- **Session 4, Dec 25 08:34:31 to Dec 26 08:35:34, channel 11 (observed; two
  reviews).** Twenty-one capture files, no gap of 2 s or more inside a file,
  2 to 5 s between files. `tools/readbacks.py` found 0 wrong reads by its
  three rules in 10,247 config() calls (0 elsewhere). The tool does not
  judge 4,024 transfers longer than 2 ms. Of 237,200 four-byte reads of six
  registers (0x0884, 0x0E08, 0x0824, 0x0820, 0x0800, 0x0900: the register
  watcher, the driver and the agent's dump tool together), those that
  completed within 2 ms returned the session's value, and so did 2,095 long
  reads; 8 reads have no completion line. For 0x0820 the reviewer's sentence:
  "Of 16,860 four-byte reads of 0x0820 (driver and the agent's dump tool
  together), none that completed within 2 ms differed from 01000100. One long
  read by the dump tool at 06:27:19 differed. From the tool's read order, its
  completion is inferred to belong to a later transfer across a gap of about
  158 ms in the capture (n=1). Not judged: 4,024 transfers longer than 2 ms,
  8 reads without a completion line, and any lines lost in uncounted holes."
  7,683 four-byte reads of 0x0800 in associated bins, 0 in mixed, 0 in
  unassociated; 0x0900 = 0 in all reads and eight dumps; the beacon-loss
  counter 0 in 2,881 samples; no disconnect in the journal (7,282 lines); no
  episode by rule L or rule A since Dec 24 19:52.
- **The received signal (observed; cause not known).** The logger's signal,
  one frame every 30 s: strong runs at -36 to -32 dBm, weak runs at -44 to
  -58 dBm. Weak from Dec 25 09:38 to 17:43; strong until Dec 26 01:36; weak
  from 01:37 to 05:36; strong for thirteen minutes; weak from 05:50 on (-48
  dBm at 09:35). The mean beacon rate was 8.7 to 9.2 per second in every run
  of thirteen rows or more, weak or strong, and the link never dropped. In
  the capture, byte 5 of the beacons' PHY status switched form at four of
  the edges (between 01:36:46 and 01:36:47; at about 05:36:47, 17:43:33 and
  05:49:39). Whether it is the access point's transmit power, the path or the
  stick's receiver is not known. Since Dec 26 09:34 a read-only logger on the
  Pi writes the signal of every BSS in NetworkManager's scan cache, one line
  per scan, as the comparison that was missing (`tools/pi-units/bsslog.py`).
- **0x001D (byte 1 of REG_RSV_CTRL; bit 4 has no name in the local sources;
  observed).** The register watcher logged 28 changes between 0x21 and 0x31
  in session 4, none before Dec 25 00:28:09; 18 of them between 27:51 and
  29:43 of their hour (a window drawn around the data after they were
  counted, not fixed in advance: the review of Dec 27 said so). Ten of the sixteen hours of weak signal (in three weak
  blocks) have a change there, none of the thirty-two hours of strong signal.
  Three changes lie within 10 s of a step of the signal; the other five edges
  in the captures have none within 60 s. The capture shows no write by the
  host that covers 0x001D (86,360 reads; 424 of them long), and the driver's
  source writes the byte only in `rtl8xxxu_reset_8051` (bit 0,
  rtl8xxxu_core.c:1925-1944). The value does not tell the signal's class
  (0x21 in 1,922 strong and 829 weak rows; 0x31 in 1,726 and 1,101). What
  changes the byte, and why in those minutes of weak hours, is not known.
- **An hourly receive burst (observed; source not known).** At least 1.5 to
  3.7 MB reached the stick within ten seconds at about 29 minutes past the
  hour in 22 of 23 hours, weak or strong. The host sent nothing during it and
  no socket of the Pi received any of it (a sampling of the Pi from 09:28 to
  09:30: wlan0 received 3.45 MB and sent 2.8 KB; no process started). That
  these are broadcasts of the local network and not a download of the Pi is
  an inference (n=1: one sampling of two minutes; the sender is inferred
  from the volume and from no socket of the Pi receiving it).
- **What this changes.** Nothing for the hypothesis: no read of the driver
  was counted wrong by the tool's rules in the 24 captured hours of session
  4 (not judged: the 4,024 transfers longer than 2 ms, 8 reads without a
  completion line, and lines lost in holes). For the method: a hole in
  the capture can pair a submit with a later completion, as with the read
  above; and the first look at a differing read should name who made it.

## Dec 27, daily run: session 4's last day counted; the weak signal is that of the CCK frames only; after a module reload the station read weak, one scan strong

The daily run of Dec 27 found the Pi up three days (one boot since Dec 24
09:19:00), the control build in memory and the link working. One review
(`~/wedge-captures/20261227-0830-daily/`): it held the counts, corrected two
wordings and refused to name a likely cause. The weekly audit of Dec 27 found
figures and wordings of this section that did not match the saved outputs;
they were corrected on Dec 29, and the reload was reviewed again with the
reading that had been left out (ERRATA 30 and 31).

- **Session 4, Dec 26 08:35:34 to Dec 27 08:33:49, channel 11 (observed; one
  review).** Twenty-one capture files, no gap of 2 s or more inside a file,
  about 3 s between files at the 20 rotations. `tools/readbacks.py` found 0
  wrong reads by its three rules in 10,349 config() calls (0 elsewhere); it set
  aside 9 RF readbacks with only the channel differing and 7 reads of 0x0824
  after a cut HSPI sequence. Not judged: 4,681 transfers by the day's
  `suspects.py`, of which 4,677 are longer than 2 ms (the count of
  `tools/readbacks.py`) and 4 are long reads of the six registers without a
  completion line (the difference of the two outputs: inferred). Of 237,022 four-byte reads of six
  registers (the register watcher, the driver and the agent's dump tool
  together), none differed from the session's value; 7 have no completion
  line; 32 reads of 8 bytes were the dumps. 7,684 four-byte reads of 0x0800 in
  associated bins, 0 in mixed, 0 in unassociated; 0x0900 = 0 in all reads and
  eight dumps; the beacon-loss counter 0 in 2,877 samples; no disconnect in
  6,732 journal lines; no episode by rule L or rule A since Dec 24 19:52.
  **The session ended at 08:56:49 on Dec 27 by the run's own reload, after
  71.6 hours, of which 71.2 hours were counted (to 08:33:49); session 5 runs
  from 08:56:53.**
- **The signal (observed).** The logger's signal, one frame every 30 s: weak
  from Dec 26 05:50 to 09:36:37; strong (−32 to −36 dBm) from 09:37:07 to
  11:53:07; weak from 11:54:37 to the end of the run. The weak runs lie at
  −44 to −58 dBm (most rows −48 or −50), with single rows at −24 to −28 dBm
  (11 in 24 hours) and one at 0. The mean beacon rate was 8.7 to 9.2 per
  second in every run of 13 rows or more, and the link never dropped.
- **The other BSSes of the scans (observed; one strong block of 27 scan lines
  against 244 weak ones; completed on Dec 29 after the weekly audit).**
  NetworkManager's strength in percent, mean of the strong lines against the
  weak ones, for the BSSes that only scans update and have at least eleven
  strong lines: BSS-1 (channel 11) 66.0 against 64.2; BSS-2 (channel 11)
  66.3 against 64.2; AP-R1 (channel 11) 55.8 against 55.8; BSS-4 (channel
  6) 71.8 against 70.8; BSS-3 (channel 9) 39.9 against 35.3. That is 0 to
  4.6 points. Left out of the earlier sentence: BSS-5, with only three strong
  lines, 35.0 against 41.9, 6.9 points lower in the weak lines (standard
  deviations 8.5 and 6.4). Two BSSes have weak lines only. The connected BSS,
  AP-P, read 86.4 against 72.2, a figure that mostly restates the station
  signal. BSS-1, BSS-2, BSS-3, AP-P and AP-R1 carry the home network (by the
  journals' authentication lines).
- **The capture by frame class (observed; two files of 75 minutes, each from
  another strong block, 2.5 hours, against three files of three weak blocks;
  the second pair not reviewed; figures corrected on Dec 29 after the weekly
  audit).** In the strong files the level reported for the CCK frames — the
  access point's beacons and the broadcast frames at 1 Mbit/s — was higher
  than in the weak files: the logger read −32 and −34 against −48 and −50
  dBm, 16 dB; PHY status byte 5 of the beacons had the forms 0x55 and 0x57
  against 0x65, 0xc7 or 0x67. For the frames that are not CCK the difference
  is smaller: the unicast frames (HT) had medians of −26 and −27 dBm in the
  strong files and of −25, −29 and −25 dBm in the weak ones, 4 dB from the
  lowest to the highest, inside a band of −30 to −24 dBm that may be a
  ceiling; the 6 Mbit/s broadcasts at −61 against −62 dBm. Who sends a frame
  is not in the text (it starts at byte 56): the senders are inferred from
  the frame type.
- **The dumps (observed; corrected on Dec 29 after the weekly audit).** Of
  1,024 words and 64 RF registers in the 24 three-hourly dumps of the session
  (11 strong, 13 weak), none is the same in every dump of a class and
  different between the classes: 0 words and 0 RF registers pass that test,
  the mailbox words included (`out/dumpdiff.txt`). Under a looser test, 16
  words vary inside each class and have no value seen in both classes. Four
  of them are the mailbox words 0x01D0 to 0x01DC: their first byte reads 0x2D
  to 0x36 in the weak dumps and 0x41 to 0x45 in the strong ones, so they
  separate the classes by range only. They hold the driver's last signal
  reading for the firmware (inferred), an effect of the signal. The other
  twelve words are listed in the same file; what they are was not looked up.
- **A module reload with USB reset while weak (observed; n=1; completed on
  Dec 29 after the weekly audit, which found a reading that had been left
  out).** At 08:56:48 to 08:56:53 on Dec 27, with the station signal at −48
  dBm before it, the driver was removed and loaded again; the stick
  associated at 08:56:59 and the station's signal read −48 dBm in 5 and −50 dBm
  in 3 of the eight rows of the four minutes after it (figure corrected on
  Dec 29: the review). Against "the weak state was
  still there after the reload": the one scan that NetworkManager made
  between the load and the association (`bss.log` at 08:56:57, scan age 2 s)
  listed the access point at 87 %, which is about −33 dBm on the scale that
  holds for the other scan lines: a strong reading, two seconds before the
  association. The line a minute later shows the same scan's cached values: 72
  % beside a station signal of −48 dBm for the access point, the other BSSes
  unchanged because no scan had refreshed them (review of Dec 29). The line
  at 87 % is of the kind called "not explained" in BACKLOG 19 (weak-period
  lines at 84 to 95 %). So one measurement after the reload read strong and
  the station's readings read weak: whether the reload changed anything
  cannot be told from one reload. Not a power cycle; no reload was made
  during a strong period.
- **0x001D and the hourly burst (observed).** 29 changes of 0x001D in the 24
  hours, nine at :28 to :29 of their hour and twenty at other minutes (the
  window :28 to :29 is the one drawn around the data of Dec 26 after
  counting); 1 of 285 scans followed by a change within 10 s; no host write
  covers the byte.
  A bin of ten seconds with 335 to 3,810 KB reached the stick between :28:18
  and :29:16 in 24 of 24 hours.
- **What this means.** The change seen is in the reported level of the CCK
  frames only. "What the access point sends for its CCK frames, or their path
  to the stick" and "the stick's CCK receive path for strong frames" fit the
  files equally well (review): a hypothesis, not a cause. Broadcast against
  unicast and CCK against OFDM are not separated. The other BSSes' scan
  values argue against a change of the stick's gain that lowered every
  received signal (one block). What would decide it: a second receiver next
  to the stick through a transition, a capture that holds the frame's
  address, a reload and a power cycle during a strong period, the router's
  logs for Dec 26 09:37 and 11:53.

## Dec 28, daily run: the Pi stopped again and the home network moved to channel 6; two more sessions of the control build counted

The daily run of Dec 28 found the Pi up 17 hours with a new kernel
start (Dec 27 15:33:20): it had stopped without a clean shutdown in the
afternoon of Dec 27, and from the next boot on the home network was on
channel 6. One review (`~/wedge-captures/20261228-0830-daily/`): it held
the stop and the main counts and corrected several figures and wordings
of the first draft.

- **The stop (observed).** The boot from Dec 24 09:19:00 logged nothing
  unusual in its last hour. Its last records: journal 15:30:06; the
  logger's row 15:30:38 (9.0 beacons/s, −32 dBm, beacon loss 0); the
  capture's last line 15:30:46. The kernel start of the next boot is
  15:33:20 (`uptime -s`), 2 min 34 s after the capture's last line.
  journald logged "corrupted or uncleanly shut down" in the new boot. No
  kernel line after the run's own reload of 08:56:59; the watchdog's
  last run ended normally at 15:30:06. The link and the registers were
  healthy to the last record: no wedge. This is the fifth stop of this
  kind (one on Dec 23, three in the night of Dec 23–24); the cause is
  not known.
- **The reset-status word (observed; meaning not established).** The
  word at offset 0x20 of the SoC's power-management block read 0x00001000
  at 60.67 s and at 61,087 s of the new boot, as in the boot after the
  last stop of Dec 23; it read 0x00000000 in the eight readings of the
  boot that ended (after two clean reboots): two boots after an unclean
  stop against one boot after clean reboots. No source at hand names the
  bits.
- **The channel (observed).** Four BSSes of the home network read
  channel 11 in every scan line of the old boot and channel 6 from the
  new boot (the connected one at its first scan, about 15:35:07), and
  the old boot received its beacons at 9.0/s to its last row. So the
  channel changed between 15:30:46 and 15:35:07. The stop and the change
  fall within four minutes of each other: a common cause (the power, or
  the user's hand) is a hypothesis; the router's own log would tell
  whether it restarted.
- **The control build, session 5 (Dec 27 08:56:53 to the stop, channel
  11; one review).** Seven capture files, no gap of 2 s or more inside a
  file. `tools/readbacks.py` found 0 wrong reads by its three rules in
  2,380 config() calls in the five files after the reload, and nothing
  else flagged in the file that holds the reload (with session 4's last
  eleven minutes and session 5's first 63 minutes) besides the first
  RF 0x18 readback after the load (0x07401 against 0x0F401, BACKLOG 6),
  set aside. Of 69,091 four-byte reads of six registers in the seven
  files, 11 returned another value: ten inside the reload and one read
  of 0x0E08 outside it (below); 3 have no completion line. 2,210
  four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads
  and three dumps; the beacon-loss counter 0 in 788 samples; no
  disconnect in 1,855 journal lines; no episode by rule L, one of two or
  three samples at 7.2 to 7.4/s by rule A (09:35 to 09:36; not checked
  against the scans). It does not judge 1,417 transfers longer than 2 ms
  or without a completion line.
- **One read of 0x0E08 flagged outside a reload (observed; what it is:
  review, cannot tell).** At about 13:57:10 on Dec 27 the callback line
  of a read of 0x0E08 inside a channel change shows the bytes of 0x086C
  (00 28 28 28), complete, with a flight of 731 µs; the lines of the
  nineteen transfers that follow it in the driver's order are missing
  from a hole of 12.6 ms. The register read its session's value in the
  watcher's sample of the next second and in every later read. Had the
  driver's code received the other word, its write would have put it
  into 0x0E08 for the rest of the session; it did not. So the driver
  most likely received the session's value and the capture line does not
  show what the driver received (n=1); how the bytes got there is not
  known. The tool sets the read aside by its rule. A control would log
  the value inside the driver's read function.
- **The control build, session 6 (from Dec 27 15:35:14, channel 6; one
  review).** Fifteen files, no gap of 2 s or more inside a file: 0 wrong
  reads by the three rules in 7,401 config() calls; 0 differing reads of
  six registers in 168,767; 5,583 four-byte reads of 0x0800 in associated
  bins; 0x0900 = 0 in all reads and five dumps; no disconnect in 4,393
  journal lines. It does not judge 2,959 transfers longer than 2 ms or
  without a completion line.
- **Channel 6's regime (observed).** The logger's beacon rate has an
  hourly median of 5.9 to 6.1 per second in every hour of session 6, in
  the hours that are almost all weak as in those that are mostly strong,
  and the beacon-loss counter rose by 52 in 17 hours. The earlier
  sessions on channel 6 read 6.1 to 6.5/s with the unmodified driver
  (Dec 1–2). Rule A (below 7.5/s) cannot be used on this channel; rule L
  shows no episode.
- **The signal on channel 6 (observed; one pair of files).** In a strong
  file (−36 and −40 dBm) the access point's beacons carried PHY status
  byte 5 in the 0x57 to 0x5d forms, in a weak file (−50 and −52 dBm) in
  the 0x65 to 0x69 forms; the unicast frames that are not CCK read −30
  to −26 dBm in both (medians −28 and −29 against −27). The BSSes that
  only scans update moved by 0 to 4.1 points between weak and strong
  lines. The same split as on channel 11 (Dec 27), here after a boot and
  on another channel; the two files differ in scan load too, and the
  6 Mbit/s broadcasts lie inside scan windows (no reference).
- **0x001D and the hourly burst (observed).** Session 5: eight changes
  of 0x001D, two of them at the reload. Session 6: 28 changes in 17
  hours, nine at :28 to :29; 2 of 207 scans followed by a change within
  10 s. A bin of ten seconds with at least 300 KB reached the stick
  between :28:18 and :30:02 in 7 of 7 hours of session 5 and 17 of 17
  hours of session 6, on channel 6 as on channel 11.
- **What this means.** Nothing for the hypothesis: no wrong read by the
  tool's rules and no wedge on the control build in the 6.8 captured
  hours that end session 5 and the 17.0 captured hours of session 6. For
  the method: a session on channel 6 is judged by rule L and recorded as
  its own era. The cause of the Pi's stops is as open as on Dec 24. What
  would decide it: the user's line about 15:30 on Dec 27 (a power-cycle
  by hand, a restart of the router, or neither) and the router's log.

## Dec 29, daily run: session 6 counted on; the weekly audit of Dec 27 applied; the turns of the signal lie at clock minutes that recur

The daily run of Dec 29 found the Pi up 41 hours (one boot since Dec 27 15:33:20),
the control build in memory and the link working on channel 6. **The weekly
audit of Dec 27 had not been applied by the run of Dec 28**; its ten points came
first (ERRATA 30 to 32): the scan labels, which are network identifiers, were
replaced by pseudonyms in every file of the repository, and the scan logger
writes salted labels since 09:11 (the salt stays on the Pi); the reload of Dec 27
with the reading that had been left out, the figures of the frame classes and of
the dumps, the text put to the user, the description of the register dump and two
inferences of Dec 26 were corrected. One review
(`~/wedge-captures/20261229-0830-daily/`): it held the counts and corrected
figures and readings, as the bullets say.

- **The control build, session 6 from Dec 28 08:34:19 to Dec 29 08:32:31,
  channel 6 (observed; review: holds, three figures corrected).** Twenty-one
  capture files, no gap of 2 s or more inside a file. `tools/readbacks.py` found
  0 wrong reads by its three rules in 10,006 config() calls (0 elsewhere); it set
  aside 11 RF readbacks with only the channel differing and 4 reads of 0x0824
  after a cut HSPI sequence. 7,396 four-byte reads of 0x0800 in associated bins;
  0x0900 = 0 in all reads and eight dumps; the beacon-loss counter rose from 52
  to 128 in 2,876 rows (76 beacon-loss events in the journal); no disconnect in
  6,554 journal lines; no episode by rule L (4,911 healthy samples). Not judged:
  4,364 transfers by the day's `suspects.py` (4,363 longer than 2 ms and 1
  without a completion line); 5 reads of the six registers have no completion
  line (`readsmany.py`); and lines lost in holes. The tool counts 87,817
  "overlapping control transfers", 86,940 of them in four files: not looked
  into.
- **One differing read of 0x0E08 (observed; what the driver received: review,
  cannot tell).** Of 234,985 four-byte reads of six registers one differed: at
  about 08:35:05 on Dec 28, in the first minutes of the previous run's fetch, the
  first read of a channel change (0x0E08, `REG_TX_AGC_A_CCK1_MCS32`,
  rtl8xxxu_regs.h:1138, which the driver reads and writes back:
  rtl8xxxu_core.c:1517-1520) showed 00000000 in a complete callback line after a
  flight of 2.6 ms. The lines of the transfers that follow it in the driver's
  order are missing from a hole of about 20 ms; among them is the submit of a
  4-byte write whose callback lies 2.6 ms after the read's: which register and
  value it had is not in the capture. The register read its session's value in
  the watcher's sample 53 ms later and in every read since. The same form as the
  read of Dec 27 13:57:10 (n=2). The agent's reading (the driver's code received
  the session's value) is an inference that needs the lost write to be the
  driver's; a control would log the value inside the driver's read function.
  The tool's rules do not cover 0x0E08: the six-register count shows it.
- **The register dump is not read-only (observed in the capture; review:
  holds).** The RF part of the three-hourly dump made 193 reads of 0x0824, 192
  each of 0x0820 and 0x08B8, and 577 writes of 0x0824
  (`REG_FPGA0_XA_HSSI_PARM2`, rtl8xxxu_regs.h:907), all within ten seconds, in
  each of the six dumps of Dec 27 to 29 that lie whole inside a capture file
  (`regdump.sh` runs `rfread.py --passes 3`), with no scan on in those seconds.
  0x0824 is a register the link depends on, so by the rules of CLAUDE.md the
  unit belongs to the `wedge-*` class, not to `wifi-*`, where its name has it
  since Dec 24. Its unit file said "(read-only)" until today. Declared in
  STATE; the user is asked to choose between dropping the RF part, renaming the
  unit, and accepting the exception.
- **The scans are not evenly spread (observed; cause not looked into).** By the
  register watcher's RCR lines, Dec 29 had 14, 23, 1, 1, 7, 16, 4, 5 and 5 scan
  starts in the hours from 00:00 to 09:00, and none between 08:34:47 and
  09:09:02, when the run asked NetworkManager for one scan (to build the table
  of the scan labels). The capture's config context moves with them: 3,992 to
  29,851 transactions of that context in a file of 75 minutes.
- **The signal on channel 6, a second pair of files (observed; review: the
  figures hold, the comparison is confounded).** In a strong file (Dec 28 10:00
  to 11:15) the access point's beacons carried PHY status byte 5 in the 0x57,
  0x59, 0x5c and 0x5d forms in 25,608 of 27,498; in a weak one (Dec 29 02:15 to
  03:30) in the 0xc3 to 0xc5 forms in 25,632 of 26,679. The unicast frames that
  are not CCK had medians of −29 and −28 dBm. The two files differ in more than
  the signal: time of day, scan windows (27 against 17) and frames at −70 dBm or
  below (12,825 against 372). The other BSSes of the scans, 57 weak against 79
  strong lines: BSS-1, BSS-2, AP-R1 and BSS-5 within 0.8 points; BSS-3 +6.9, a
  BSS on channel 9 whose value falls from about 44 in the morning to 17 to 30
  later, so its difference may be the time of day (the strong lines lie in the
  daytime); BSS-4 −2.7; the connected BSS +11.5, a cached value that follows the
  station signal (46 of the 57 weak lines within ±2 of dBm + 120). A third class
  of rows is large on channel 6: 129 of 265 scan lines lie at −44 to −38 dBm and
  are compared nowhere.
- **The turns of the signal lie at clock minutes that recur (observed; the
  minutes were noticed after the data were listed, so this is no test; review:
  the counts hold).** Blocks of at least ten minutes, Dec 24 09:21 to Dec 29
  08:32: 18 blocks, weak and strong alternating, 13 minutes to 25.6 hours long.
  Ten of the 17 turns were first seen in the twelve minutes :27 to :38 (four at
  :27:00 to :27:08, five at :37:00 to :37:08, one at :38:01), where chance would
  put 3.4. Seven of the eight turns from weak to strong lie there and one outside
  (Dec 25 17:43:36); three of the nine turns from strong to weak. The nightly
  turns recur across days and channels: weak from 01:44 (Dec 26), 01:27 (Dec 28)
  and 01:37 (Dec 29); strong again from 05:37 (Dec 26 and Dec 28); the strong
  block of Dec 25 began at 01:27:05. The stick's own scans show no association
  with the turns: 7 of the 17 turns lie within 120 s after a scan's end against
  26 of 79 control moments from the same blocks. That is no association shown,
  not an exclusion: the logger samples every 30 s, so a turn may have begun
  during or just after a scan up to 30 s earlier. The hourly receive burst comes
  one to two minutes after those minutes (:28:26 to :29:32, in 22 of 23 full
  hours), and 12 of the day's 30 changes of 0x001D lie at :27 to :29, 4 at :36 to
  :38: the changes lie inside the burst's minutes, so they are not an
  independent sign. Hypothesis only: something in or near the network acts
  hourly around :27 and :37; what acts is not known, and the capture holds 32
  bytes of a frame. *[Dec 30, ERRATA 33: these minutes describe Dec 24 to 30.
  Over the whole record 6 of the 23 turns to strong before Dec 24 lie there and
  8 of 12 from Dec 24; the count of the hours since then is 8 of 12. The burst's
  frames are addressed to the Pi and carry no valid IP packet (Dec 30 section).]*
- **The readings around the reload of Dec 27 (observed; review: see the Dec 27
  section, corrected).** In the eight rows of the four minutes after the reload
  the station's signal read −48 dBm five times and −50 three times. The scan
  between the load and the association listed the access point at 87 %; the
  line a minute later shows the same scan's cached values. On Dec 29 a scan
  asked for inside a weak block listed it at 80 %, and the next line, of the
  same scan, 70 % beside a station signal of −50 dBm. Whether a scan-time
  reading of the access point is higher than the station's reading inside weak
  blocks: cannot tell (the lines with a small scan age are too few; a control
  would record fresh scans in weak and in strong blocks).
- **The restart of the router (criterion corrected after the review; in
  WAITING.md).** The signal turns strong by itself almost only around :27 and
  :37 (seven of eight turns in 54 hours of weak signal), so a restart at any
  other minute is the test: between :40 and :15, in a weak block at least an
  hour old. Strong within ten minutes after each of three restarts in three
  weak blocks is something the signal did by itself outside those minutes once
  in 54 hours of weak signal (about 3 in 1,000 for one ten-minute window, from
  one turn: a small number). Weak until :20 after each of three drops "a
  restart clears it". The share of the weak time within ten minutes of a
  block's end (3.8 % on channel 11, four ended blocks; 5.9 % on channel 6,
  three) is given in `out/turnrate.txt` and is no null for a restart at a
  chosen minute. *[Dec 30: "almost only around :27 and :37" holds for Dec 24 to 30
  only (ERRATA 33). Outside those minutes the signal turned strong by itself
  four times in the 71.2 weak hours from Dec 24 to 30: about 9 in 1,000 for one
  ten-minute window. The time window for the restart stays, with that number;
  the text in WAITING.md was reworded.]*
- **What this means.** Nothing for the hypothesis: no wrong read by the tool's
  rules and no wedge on the control build in the 24.0 captured hours, and one
  differing capture value set aside after inspection (the second of its form).
  For the method: the text of a callback line in the text capture is not by
  itself what a read returned; and a daily run starts by reading the newest
  weekly audit.

## Dec 30, daily run: session 6 counted on; the turns of the signal over the whole record; the hourly burst in part decoded

The daily run of Dec 30 found the Pi up 2 days 17 hours (one boot since Dec 27 15:33:20),
the control build in memory and the link working on channel 6. No register write, no
reload, no reboot; two passive listeners on the Pi's own interface, for five and for
three minutes around the hourly receive burst (read-only). One review
(`~/wedge-captures/20261230-0830-daily/`).

- **The control build, session 6 from Dec 29 08:32:31 to Dec 30 08:32:27,
  channel 6 (observed; review: holds).** Nineteen capture files, no gap of 2 s or more
  inside a file. `tools/readbacks.py` found 0 wrong reads by its three rules in 4,885
  config() calls (0 elsewhere); it set aside 5 RF readbacks with only the channel
  differing and 2 reads of 0x0824 after a cut HSPI sequence. 3,579 four-byte reads of
  0x0800 in associated bins; 0x0900 = 0 in all reads and eight dumps; the beacon-loss
  counter rose from 128 to 185 in 2,879 rows (57 beacon-loss events in the journal); no
  disconnect in 6,900 journal lines (from 08:33:26); no episode by rule L (7,791 healthy
  samples). Of 204,314 four-byte reads of six registers none returned another value
  than the session's; 5 have no completion line; the eight-byte reads of the dumps that
  cover these registers (8 each on 0x0E08, 0x0820, 0x0800 and 0x0900) are counted apart
  by the tool. Not judged: 4,268 transfers by the day's `suspects.py` (4,267 longer than
  2 ms); lines lost in holes (20 callbacks, 28 submits counted by the tool). The tool
  counts 1,325 "overlapping control transfers", 764 of them outside config(): not looked
  into.
- **The signal in the same 24 hours (observed; review: the counts hold, "they are not
  evidence").** Weak to 09:40:01; strong 09:40:31 to 10:21:32; weak 10:22:02 to Dec 30
  01:27:32; strong 01:28:02 to 02:48:32; weak 02:49:02 to 03:10:32; strong 03:11:02 to
  04:32:02; weak 04:32:32 to 05:38:32; strong 05:39:02 to 08:14:03; weak from 08:14:33
  (this block runs to the end of the data). Four turns from weak to strong (09:40:31,
  01:28:02, 03:11:02, 05:39:02), one of them first seen at :27 to :38; three to weak
  (10:22:02, 02:49:02, 04:32:32), one there. The block of 05:39 to 08:14 is called strong
  by the rule of Dec 29: 11 of its 299 rows read −36 dBm or above and the rest −40, and
  the rows between the two classes keep the block.
- **The turns over the whole record (observed; review: the first statement did not hold
  as written).** The logger's rows of every capture directory were joined (Nov 12 21:03
  to Dec 30 08:32; 136,699 stamps, none with two different texts; three holes of more
  than two minutes; 132,269 rows with a signal above −70 dBm): 74 blocks and 72 turns by
  the rule of Dec 29, the first block and the reassociation after the router's outage of
  Dec 23 (16:34:53) left out. The first weak block of the record began Nov 25 23:57:04;
  the 13 days before it hold none. Turns from weak to strong: 35, of which 14 were first
  seen at :27 to :38 and 21 outside; turns to weak: 37, 10 there and 27 outside. Before
  Dec 24 09:20, 6 of the 23 turns to strong lie at :27 to :38 (26 %; chance puts 20 %
  there; one-sided tail 0.31); from Dec 24, 8 of 12 (tail 0.0006), with three of the
  four new ones outside. So the minutes :27 to :38 describe Dec 24 to 30, not the
  record. The periods differ in more than the date: the channel (11, 6, 1), the driver
  build and the levels (−32 and −34 dBm before Dec 1; −36 to −50 after Dec 23); from
  Dec 18 to 22 there is no weak row at all. Whether the two periods differ by more than
  chance cannot be tested on these data: the window came from the second of them.
- **A nightly hour (cannot tell).** 10 of the 72 turns lie between 01:14 and 01:54, on
  eight days (Dec 2, 14, 18, 25, 26, 28, 29 and 30), in both directions; the hours 00 to
  05 hold 25 of 72 (chance: 18). The hour was noticed after the data were listed: with
  that accounted for (one of 24 hours) the tail is 0.019, and two of the ten turns are
  the second of a pair 18 and 12 minutes long, bounded by blocks of 36 and 24 rows,
  close to the 20-row rule that merges short blocks.
- **The router's log against the turns (observed; review: holds with limits).** No turn
  lies within three minutes of a session slot of the two clients that the router's log
  shows every eight hours (2 of 73 turns inside a window of 180 s after a slot or 120 s
  before one, against 2.1 % of the logger's rows; the slots after Dec 11 are
  extrapolated 4 to 58 slots past the last anchor). Every event of that log (Nov 20 to
  Dec 11: logins 312, sign-offs 310, leases 365) within ten minutes of the 26 turns
  inside its span: 33 against 24.4 expected from the density of the log (logins 5,
  sign-offs 4). The events come in clusters (a login, a lease and a further entry in the
  same second), so that expectation overstates their independence; and the log ends on
  Dec 11: it says nothing about the pattern seen from Dec 24 on.
- **A rhythm the review found after the fact (not a result; a test is fixed
  beforehand).** Since Dec 24, 10 of the 25 turns lie 50 to 72 minutes after a session
  slot of the router's 8-hourly client B (0.40 of the turns; the band is 4.6 % of the
  8-hour cycle), 6 from weak to strong and 4 to weak: Dec 25 01:27, 09:37, 17:43; Dec 26
  01:44, 09:37; Dec 28 01:27, 17:38; Dec 29 01:37, 09:40; Dec 30 01:28. Before Dec 24, 3
  of 47. Client A's slots show nothing (4 of 47 and 2 of 25). The client's slots lie near
  :33, 08:33 and 16:33, so this band and the minutes :27 to :38 describe the same turns.
  Both windows were drawn after the data were listed; the review counted 9 of the 25 in a
  band of 51 to 71 minutes, and the band was widened by one minute on each side for the
  test, before any further turn. The test (BACKLOG 19 e), written down on Dec 30 before
  any further turn: from Dec 31 00:00 to Jan 7 00:00, at least 4 turns in the band, among
  at least 10 turns; chance gives 0.46 of 10.
- **The hourly receive burst (observed in the descriptors and at the Pi's own
  interface; what sends it: not known).** In the 37 bins of ten seconds with 300 KB or
  more (Dec 29 08:45 to Dec 30 08:32; at least one in each of the 23 full hours) the
  stick completed 28,114 unicast transfers without a PHY status and 2,317 with one (HT;
  median signal −27 or −28 dBm in every bin, −30 to −25), against 5,597 broadcast
  frames. The unicast transfers are 1,606 bytes (a packet of 1,550), QoS data with the
  descriptor's aggregation bit set. The logger's received-packet rate rose by the
  burst's frames (23.4, 35.0, 49.3 and 22.4 a second around the burst of 08:29), and the
  stick submitted 4 frames in the 15 s around it. The access point's address filter
  passes unicast frames for this station only: bit 0 of `REG_RCR`
  (`RCR_ACCEPT_AP`, rtl8xxxu_regs.h:749) is clear in all 388 reads of the watcher
  (0x700060CE and 0x7000600E), and the driver sets it only with `FIF_OTHER_BSS`
  (rtl8xxxu_core.c:6978-6981). So the frames are addressed to the Pi; the agent's
  reading of the morning (a transmission to another station) is withdrawn. In the live
  file the large transfers carry consecutive sequence numbers of the access point's
  space (868 distinct in the first bin, 867 to 1,253 in the second), traffic identifier
  0 and security 4 (`RX_DESC_ENC_AES`): ordinary encrypted QoS data frames. A passive
  listener on wlan0 (09:27:20 to 09:32:21) saw the burst of 09:29 as 1,505 frames of
  1,514 bytes, 2,225 KB in all, all of one form: ethertype IPv4 with source 0.0.0.0,
  destination 0.0.0.0 and protocol 0, which is no valid IP packet. The kernel's counter
  of IP header errors (86,330 at 09:37, in 66 hours) fits about 1,300 such frames an
  hour. Whether a device sends such content or the stick's receive path makes it: not
  known. The PHY status is absent on 92 % of the transfers; outside the bursts nearly
  every transfer carries one (the live file: 1,191 of its 1,205 transfers without a PHY
  status lie in its two burst bins). A second listener with header details ran from
  10:33:25 to 10:36:26 and missed the burst, which the logger places at about 10:29:45
  (56.6 received packets a second in the row of 10:30:03): it saw 41 frames in three
  minutes. What would decide the question: a second receiver, or the frames' first bytes
  on one.
- **[Corrected Dec 31, ERRATA 34: twice, not three times. The line of 10:46:09 was the
  sudo entry of this run's own search of the journal. "By its own decision" cannot be told
  from a request of the access point, which nothing here logs.]** The station left its
  access point twice on Dec 30, after requests of its supplicant (observed; cause not known;
  not reviewed). At 09:02:42 the supplicant started an
  authentication ("SME: Trying to authenticate"; the kernel: "disconnect from AP … for
  new auth to …") and was reassociated within a second (association identifier 25): the
  scan logger shows it on another BSS of the home network on channel 6 (70 %) with the
  station's signal at −58 dBm at 09:02:46. At 09:03:15 it asked again; the first
  authentication frame was not answered for two seconds, the second was: back on the
  access point at 09:03:17 (identifier 20). The logger's rows of 09:03:03 and 09:03:33
  have no association; the station's counters restarted (the dropped-packet counter from
  26,142 to 8); the beacon-loss counter ran on (188 to 191); 0x001D went from 0x21 to
  0x31 at 09:03:18, as at earlier reassociations. [Dec 31: the sentence about a third
  request at 10:46:09 is withdrawn (ERRATA 34).] The journal since Dec 18 holds no other
  line of this kind. Each of the first two came in the second a scan ended (the
  watcher's RCR lines: 09:02:36 to 09:02:42 and 09:03:04 to 09:03:15). No
  "CTRL-EVENT-DISCONNECTED" on Dec 30 up to 10:47. In the capture file that holds them
  (08:45 to 10:00) `tools/readbacks.py` found 0 wrong reads by its three rules in 711
  config() calls; 0x0884 and 0x0E08 kept their session's values in every watcher line
  from 09:00 to 09:05; the signal read −40 dBm before and after. The driver session went
  on (no reload, no reboot). Why the supplicant changed access points: not known.
  *[Dec 30: the first listener's "bcast" column prints the hardware type, not the packet
  type: it says nothing about broadcast.]*

- **What this means.** Nothing for the hypothesis: no wrong read by the tool's rules and
  no wedge on the control build in the 24.0 captured hours, nor in the file that holds
  the reassociations. For the method: a window drawn after the data were listed has to be
  tested on data that came later; a count over the whole record was one cheap way to
  find that the minutes :27 to :38 were not general.

## Dec 31, daily run: the Pi stopped a fifth time; session 6's last hours and session 7 counted; the hourly burst has not reached the Pi since the boot; a retraction

The daily run of Dec 31 found the Pi up 9 hours 21 minutes. It had stopped on Dec 30 at about
23:06 and started again at 23:10:30 (kernel start). The control build is in memory and the link
works on channel 6. No register write, no reload, no reboot, no scan asked for; one read-only
look at how the Pi's `smartlights` service talks to its controller. One review
(`~/wedge-captures/20261231-0830-daily/`).

- **The stop of the Pi (observed; cause not known; review: holds, one support corrected).**
  Without a clean shutdown, as the four before it: journald's line "corrupted or uncleanly shut
  down" in the boot after. The last journal line of the boot that ended is at 23:06:04 (the
  watchdog's unit state; a further start of that timer would have been logged within 60 to
  91 s); the last capture line at 23:05:45.7, a beacon completion; the last row of the logger
  at 23:05:34: 6.4 beacons/s at −48 dBm, the beacon-loss counter 231 in its last eight rows;
  the register watcher's last lines (23:04:16 and 23:04:21: it writes changes only) with
  0x0884 and 0x0E08 at the session's values, and no differing read of them in the capture to
  its last line. No kernel message: the kernel log since 08:20 ends at 09:03:17 and holds no
  change of the Ethernet link. The `wifi-watchdog` script took no part: its log holds nothing
  between 21:17:44 and the stop. The kernel started at 23:10:30, the capture at 23:12:22,
  "wlan0: associated" 106 s after the kernel start; the clock of the new boot ran 9 min 1 s
  behind until its time sync. The word at offset 0x20 of the power-management block read
  0x00001000 in this boot (at 60 s and at 9.4 h) and in the boot of Dec 27, both after an
  unclean stop; the boot of Dec 24, after two clean reboots, read 0 in eight readings (the
  reset log; the run of Dec 24 read 0x00001000 once after the last stop of Dec 23, outside the
  log). The name of that bit is not looked up in a source here. The hardware watchdog reports
  boot status 0 and the under-voltage flag of the boot is 0; whether the hardware watchdog
  reset the Pi cannot be told without its driver's source. The home network stayed on channel
  6 and the scan logger lists the same BSS as connected after the boot (one line on each side).
  The hourly check on homesever logged "Pi unreachable over Ethernet" at 23:07:11 and normal
  at 00:08. From the last capture line to the kernel start lie 4 min 45 s.
- **The control build, session 6 from Dec 30 08:32:27 to the stop, channel 6 (observed; review:
  holds by the tool's rules).** Ten capture files, no gap of 2 s or more inside a file.
  `tools/readbacks.py` found 0 wrong reads by its three rules in 6,591 config() calls (0
  elsewhere); it set aside 11 RF readbacks with only the channel differing and 2 reads of 0x0824
  after a cut HSPI sequence. 4,934 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in
  all reads and five dumps; the beacon-loss counter rose from 185 to 231 (46 beacon-loss events
  in the journal from 08:33:12); no disconnect of the supplicant or the kernel (the one line of
  the journal that matches the pattern is the sudo entry named below); no episode by rule L in
  the whole of era E14 (9,536 healthy samples, one low sample; rule A, the fixed line at
  7.5/s, is not usable on channel 6). Of 146,287 four-byte reads of six registers one returned
  another value than the session's and 4 have no completion line. The one is a read of 0x0E08
  (`REG_TX_AGC_A_CCK1_MCS32`, rtl8xxxu_regs.h:1138) at about 20:25:28, in flight 1.2 ms: its
  callback line shows the bytes of 0x086C (`REG_TX_AGC_B_CCK11_A_CCK2_11`,
  rtl8xxxu_regs.h:942), the register the driver reads next; one callback line was lost before
  it and the driver's following transfers are missing for 18.6 ms; the register read its
  session's value in every one of the 402 watcher lines of the window and in every other read.
  It is the third of this form (Dec 27 13:57:10, Dec 28 08:35:05: `stampctx-0e08.txt` of those
  days' directories); what the driver received: cannot tell. The tool sets the read aside; its
  summary lines are not consistent about it (under RF 0x18 as "unconfirmed", and as a
  differing read in config()). Not judged: 2,640 transfers by the day's `suspects.py` (4 long
  reads of the six registers without a completion line, 1,219 that returned the session's
  value); lines lost in holes (24 callbacks, 22 submits counted by the tool); 9,467
  "overlapping control transfers" (2,726 outside config()): not looked into. The session ended
  after 3 days 7 h 30 min (from the load of Dec 27 15:35 to the stop), without a wrong read by
  the tool's rules and without a wedge.
- **The control build, session 7 from the boot, channel 6 (observed; review: holds within its
  windows).** Eight capture files from 23:12:22 to 08:35:34, no gap of 2 s or more inside a
  file. 0 wrong reads by the three rules in 1,526 config() calls (1 RF readback with only the
  channel differing set aside); 1,134 four-byte reads of 0x0800 in associated bins; 0x0900 = 0
  in all reads and three dumps; of 77,957 four-byte reads of six registers none returned
  another value than the session's, 1 has no completion line; the beacon-loss counter 2 to 28
  (26 beacon-loss events in the journal from 23:23:38); no disconnect and no kernel line from
  23:23:38 to 08:35:15 (the first 13 minutes of the session, the boot and the association,
  are not in that count); no episode by rule L (E15: 1,123 healthy samples). Not judged: 1,707
  transfers by `suspects.py`; lines lost (3 callbacks, 9 submits); 347 "overlapping control
  transfers". The registers are the driver's init-table values; 0x001D is 0x31 in the three
  dumps; RF 0x18 = 0x07406.
- **The hourly receive burst has not reached the Pi since the boot (observed at the Pi; what
  sends it, and whether anything is still sent: not known; review: the absence holds).** On
  Dec 30 it came in 13 of the 14 hours from 09:00 to 23:00 (bins of 300 KB or more in ten
  seconds at 09:29:22, 10:29:28, 11:29:38, 12:28:54, 13:29:14, 14:29:16, 15:29:08, 16:28:58,
  17:29:14, 18:29:44, 19:29:06, 21:28:42 and 22:28:34); the hour of 20:29 had no bin of 40 KB or
  more near that minute. Since the boot there is none: no bin in the ten minutes of :29 from
  23:29 of Dec 30 to 08:29 of Dec 31. The kernel counts such frames as IP header errors when
  they reach it: that counter read 86,330 at 09:37 on Dec 30 (66 h after the kernel start of
  Dec 27) and 0 at about 08:56 on Dec 31 (106,034 IP packets received in 9 h 45 min). The last
  burst, in capture file 7: about 1,030 receive transfers of 1,606 bytes, about 1,460 KB, in
  two seconds (337 completions with 514 KB in 22:28:43 and 488 with 756 KB in 22:28:47) and
  the seconds between them. The stick sent nothing that asks for it: in the 30 s before it six
  frames of 102 to 172 bytes, the last one in 22:28:41 and none in 22:28:42; in the same 50
  seconds of Dec 31 it sent nine frames of 102 to 190 bytes and received at most 20 KB in a
  second (`txbins.py`). In the 24 hours counted on Dec 30 the burst came in 23 of 23 hours;
  in the three days before, in all but one hour each on Dec 26 and Dec 29 (BACKLOG 20).
  Limits: the background traffic is not the same before and after (at most 10 KB a second
  against 20 in the seconds compared), and the counter's reading carries the run's note of its
  time, not a log line. What ended it: not known (the boot of the Pi, the stop with whatever
  caused it, or a device of the network); whether something is still sent that no longer
  reaches the Pi cannot be told from the Pi. A listener with header details, the step planned
  for today, had nothing to listen for. The first `txbins.py` of the day counted the submits
  of the receive endpoint as received bytes and each sent frame twice; the review found the
  disagreement with `rxburst6.py` and the helper was corrected.
- **Changes of 0x001D at :27 to :29 without the burst (observed; one session; review: does not
  hold as first written).** In session 7 (23:23 to 08:36) the watcher logged 27 changes of
  0x001D: by minute of the hour :27 seven, :29 three and :28 one, so 11 at :27 to :29, where
  chance puts 1.4 of 27; a twelfth lies at :26. The first count said 11 for :26 to :29 and had
  added the :26 change after the data were listed: left out here. The sessions differ besides
  the burst: 38 scans in the window of session 7 against 183 in the longer window of session
  6, whose changes lay at :28 (6 of 25). The one statement the data allow: the changes do not
  need the burst's frames.
- **Failed pings of the watchdog on Dec 30 (observed; cause: the review cannot tell).** The
  `wifi-watchdog` script pings the gateway through wlan0 while eth0 has a carrier, and logs
  only then. Nine failed checks in four series on Dec 30: 13:31:17 (one), 18:14:57 and
  18:16:17, 18:40:17 to 18:44:07 (four), 21:15:07 and 21:16:17. The watchdog's lines of the
  journal since Dec 20 (55 lines): 13 failed checks on Dec 23 (eight in the router's outage of
  16:25 to 16:34 and five in two series, 20:02 to 20:05 and 20:48 to 20:50), one on Dec 24
  (20:25), the
  nine of Dec 30, none on the other days. At 21:15 to 21:17 on Dec 30 the stick was associated
  and the logger read 6.1 to 7.1 beacons/s at −40 dBm; the kernel logged no change of the
  Ethernet link from 08:20 to the stop. The stops of Dec 23 (16:43, 22:46) and of Dec 30 lie
  on two of the three days with failed checks, that of Dec 27 on a day without: one
  observation each, no test. Whether the router's own answering or the WiFi path failed:
  cannot tell from the Pi (the capture holds no byte of an echo reply).
- **The signal (observed; review: does not hold as first written; reworded).** Strong from
  Dec 30 13:37:03 to 21:41:04. The logger read weak from 21:41:34 of Dec 30 to the stop and
  again from the first rows of the new boot to the end of the record (08:35:09 of Dec 31): 653.6
  minutes by the stamps and 1,250 rows with a signal above −70 dBm, of about 1,307 (the stop
  and rows without a usable signal left out). The block lies on both sides of the reboot and
  is not ended. Ten turns of the whole record lie between 01:14 and 01:54 on eight days: to
  weak on Dec 26, 28 and 29, to strong on Dec 25 and 30. On Dec 31 no turn came at that hour
  or later: the test fixed on Dec 30 counts 0 turns and 0 in the band since Dec 31 00:00,
  nothing to read on its first day. Since Dec 24 the count is 10 of 29 turns in the band, the
  same ten as on Dec 30.
- **A retraction: twice, not three times (ERRATA 34; review: holds).** The Dec 30 section
  counted a third request of the supplicant at 10:46:09. That line is the sudo entry of the
  previous run's own search of the journal, whose command text contains the pattern "for
  new auth to"; the kernel log of that boot since 08:20 ends at 09:03:17 and holds two such
  requests (09:02:42, 09:03:15). The section is marked; STATE, BACKLOG and the journal of
  Dec 30 said "three times" as well. The remark that a heavy read of the journal coincided
  with a reassociation is void. Whether the access point asked the station to move (a
  transition request, which nothing here logs) or the supplicant decided alone: cannot tell.
- **What this means.** Nothing for the hypothesis: no wrong read by the tool's rules and no
  wedge on the control build in 23.9 captured hours in two sessions, and none in session 6 over
  its whole length. For the Pi: five stops without a clean shutdown in eight days, the cause of
  none known. For the burst: its end at the boot is one observation.

## Jan 1, daily run (19:31): session 7 counted on over 35 hours; the hourly receive burst is back; the changes of 0x001D come in weak hours with or without the burst; a correction

The daily run of Jan 1 began at 19:31, not at 08:30: homesever was off from the morning until
19:31 (its hourly checks end at 04:07 and its kernel started at 19:31:10), so the Pi was unwatched
for 15 hours. It had not stopped: up 1 day 20 h 21 min at 19:32, the kernel start of Dec 30
23:10:30. The control build is in memory and the link works on channel 6. No register write, no
reload, no reboot, no scan asked for; two passive listeners on the Pi's own interface, in memory
(six seconds, and seven and a half minutes), and one left there as a transient unit. One review
(`~/wedge-captures/20270101-1931-daily/`): the counts hold; four sentences of the first draft did
not hold as written and are replaced here (the capture and the frames' addresses, the baseline of
the distances, the listener's limits, and a row's range).

- **The control build, session 7 counted on from Dec 31 08:35:34 to Jan 1 19:34:24, channel 6
  (observed; review: holds by the tool's rules).** 29 capture files (the second part of the file
  that was the live copy of Dec 31, 27 rotated files and the live file), no gap of 2 s or more
  inside a file. 0 wrong reads by the three rules in 12,446 config() calls (0 elsewhere; the
  reviewer summed the per-file count lines to the same total); the tool set aside 4 RF readbacks
  with only the channel differing and 2 reads of 0x0824 after a cut HSPI sequence. 9,283
  four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and 12 dumps; of 330,496
  four-byte reads of six registers none returned another value than the session's and 1 has no
  completion line; the beacon-loss counter rose from 28 to 123 (95 beacon-loss events in the
  journal from Dec 31 08:36:09); no disconnect and no kernel line to Jan 1 19:34:08 (8,198 lines
  of the journal, no gap of 100 s or more); no episode by rule L (E15: 5,321 healthy samples;
  rule A is not usable on channel 6). Not judged: 6,015 transfers by `suspects.py` (6,014 longer
  than 2 ms by the tool's count; 3,231 long reads of the six registers returned the session's
  value); lines lost in holes (12 callbacks, 18 submits); 1,391 "overlapping control transfers"
  (948 outside config()): not looked into. With the 9.4 hours of Dec 31 the session has 13,972
  config() calls without a wrong read by the tool's rules.
- **The hourly receive burst is back, but not in every hour (observed at the Pi; what sends it:
  not known; review: the counts hold; the sentence about the frames' addresses is replaced).**
  No bin of 300 KB or more in ten seconds from Dec 31 08:35 to 13:27. The first at 13:28:36 of
  Dec 31 (2,331 KB in 1,618 transfers), then 14:28:42 and 14:28:52 (655 and 763 KB), 15:28:28
  (2,289 KB); none from 16:28 of Dec 31 to 04:28 of Jan 1 (13 hours); then in every hour from
  05:29:00 of Jan 1 to 19:29:18: 18 of the 31 hours from Dec 31 13:00 to Jan 1 19:00. Before
  that it was absent for 14 hours, Dec 30 23:29 to Dec 31 12:29 (found on Dec 31, in that day's
  directory), after 115 of the 117 hours of Dec 26 to 30 with a bin (the counts of those days,
  BACKLOG 20). The bins start between :28:16 and :29:18 of their hour. The kernel's counter of
  IP header errors read 0 at 09:29:48 of Dec 31 (112,979 IP packets received) and 24,967 at
  19:34:08 of Jan 1 (391,362 received). In the 24 bins the capture holds 25,324 completed receive
  transfers of one form, one packet each (pkt_cnt 1): packet length 1,550 bytes, unicast by the
  descriptor's bits, QoS data, traffic identifier 0, security 4, the aggregation bit set, HT
  (rxmcs 12 to 19 with rxht set, MCS 0 to 7 by `DESC_RATE_MCS0`, rtl8xxxu.h:447) in all but 25;
  1,907 carry the PHY-status bit and 23,417 do not, about one in thirteen with it, as on Dec 30.
  The last burst (19:29) came in five pulses of 277 to 495 frames a second, with seconds of 10
  to 27 frames between them, sequence numbers 1720 to 3631. Every frame has drvinfo_sz 4: 32
  bytes lie between the receive descriptor and the frame (`rtl8xxxu_parse_rxdesc16`,
  rtl8xxxu_core.c:6382-6410 of the local copy), and the capture's 32 payload bytes hold no more
  than the first eight of them, which are all zero in 22,775 of the 23,417 without the PHY-status
  bit. So the capture holds no byte of the frames' addresses. What it says of them: their
  descriptors say unicast (the mc and bc bits clear), and the bit the source calls `pam`, which
  no comment names and the driver never reads (rtl8xxxu.h:159), is 1 in all of them and in every
  other unicast transfer of these files (37,149 in all) and 0 in all 1,126,449 broadcast and
  multicast transfers: it tells unicast from broadcast and nothing more. The kernel's counter
  rose by 24,967, 357 fewer than these frames: frames for another station would not have raised
  it if mac80211 rejects them before the stack, so they probably were addressed to the Pi (the
  reviewer's inference; not tested here; the listener's lines carry `own_dst`).* *[Jan 2: shown
  for four bursts, 5,318 frames: `own_dst=yes`, `src_bss=yes`, 1,500 zero bytes after the header.
  The sentence "probably addressed to the Pi" can be read as "addressed to the Pi".]* No timer or cron
  job of the Pi runs hourly (`systemctl list-timers`, `/etc/cron.d`, `/etc/cron.hourly`, no user
  crontab). Limits: a bin's time is the start of its ten seconds; the kernel's counter was read
  at three times, and whether it counts one error per frame is not shown. *[Jan 2: shown: one
  for each frame in each of four bursts.]*
- **No burst at 20:29; a selective listener was left on the Pi (observed).** After fifteen hours
  with a burst in every hour none came at 20:29 of Jan 1: the capture holds no bin of 100 KB or
  more from 19:29:28 to 20:33:13 (the largest 90 KB), and at most 70 KB in a bin of ten seconds
  from 20:27:04 to 20:31:54; the kernel's counter of IP header errors read 24,967 at 19:34:08,
  at 20:23:55, at 20:31:25 and at 20:32:47; and a passive listener on the Pi's own interface
  from 20:23:55 to 20:31:25 (4,904 frames, 649 KB in all) saw no frame of the burst's form. The
  listener that was to show what the frames hold had nothing to listen for, as on Dec 30. So a
  selective listener was left on the Pi: the transient unit `wifi-burst-listen` (read-only: a
  packet socket and one log file, `/var/log/wifi-calmond/burst-listen.log`). Its first version
  ran from 20:37:49 to 20:55 without a burst (one heartbeat, the counter unchanged) and was
  stopped after the review, which found three faults in it: its log had no bound, its labels
  were unsalted hashes that brute force can turn back into addresses, and its `iw` calls could
  block the loop during a burst. The revised one (version 2) runs from 20:55:23 until about
  07:38 of Jan 2 (38,520 s; a limit of twelve hours in systemd): it writes at most 6,000 lines of
  large frames, salts its labels with a random salt kept only in memory, and reads the station's
  counters in a background thread. It keeps the ordinary frames of the last 90 s in memory and
  writes them, with the station's and the kernel's counters, whenever a frame of 1,400 bytes or
  more arrives, at whatever minute. While it runs, a dip of the beacon rate at a burst, or lost
  capture lines, may be its doing. The traffic of 20:29 holds multicast frames of 1,462 bytes
  with ethertype 0xfe68 (48 in seven and a half minutes): not looked into.
- **The changes of 0x001D: in weak hours with or without the burst, and near a burst when one
  comes (observed; the rules were written before the tables; review: (a) and (b) hold, (c) went
  beyond the data and is replaced by two controls).** 41 changes of 0x001D in the window (by
  minute of the hour: :28 nine, :27 five, :29 four, :26 three, the others spread over the hour;
  two carry a logged signal of −94 dBm, a value the logger writes between frames). Rule 1, per
  hour: a change lies "at :27 to :29" when the second of the hour is between 27:00 and 29:59; an
  hour has the burst when a bin of 300 KB or more starts in it; the class of an hour is weak
  when 80 % of its rows read −46 dBm or less, strong when 80 % read −36 dBm or more, else mixed.
  The 34 full hours of the window: 5 weak hours with the burst, 9 changes at :27 to :29 and 6
  elsewhere; 8 weak hours without, 8 changes at :27 to :29 (in six of the hours) and 7
  elsewhere; 7 mixed hours with, 1 and 7; 8 mixed hours without, none and 3; 6 strong hours (5
  with the burst, five of the six one stretch, Jan 1 06 to 10), no change at all. So the changes
  at :27 to :29 come in weak hours that have no burst, and in no strong hour; the two rates in
  weak hours are too few to tell apart. Rule 2, the distance to the start of the nearest burst
  bin: of the 41 changes 4 lie 0 to 10 s after one, 5 within −20 to +20 s (the windows of Dec
  30), 10 within −60 to +60 s. The ten changes at :27 to :29 in hours with the burst all lie
  50 s before to 29 s after the bin's start, five of them 0 to 18 s after it (that wider window
  was drawn after the data were listed); the eight in hours without one have no bin to lie near.
  The first draft set these counts against a baseline that lets a change fall at any second of
  the window (0.1, 0.3 and 0.9 changes); the review objected that the changes and the bursts
  both lie at :27 to :29, so that baseline proves little. Two controls, run after the review:
  (i) the burst bins moved by k whole hours, k = 1 to 23: changes within 0 to 10 s after a bin's
  start, 4 unmoved against 0 to 2 moved; within −20 to +20 s, 5 against 0 to 4; within −60 to
  +60 s, 10 against 0 to 8. The unmoved count is the largest of the 24 in each window.
  (ii) Only the ten changes at :27 to :29 in hours with a burst, with a baseline that lets them
  fall at any second of that band: within −20 to +20 s of the bin's start 5 against 2.3 expected;
  0 to 10 s after it, 4 against 0.6. So the changes do not need the burst's frames, and when a
  burst comes, changes lie near its start more than the shared minute alone gives: one window of
  35 hours, 41 changes, about one in 24 by the first control. That one hourly event lies behind
  both is a hypothesis. Fixed now for the next days: in hours with a burst, more than 2.3 of 10
  changes at :27 to :29 lie within −20 to +20 s of the start of the burst bin. The capture's
  clock against the watcher's own: 15 changes of 0x001D seen in both logs lie within a second
  (the watcher's time minus the capture's −0.77 to +0.02 s; `anchor001d.py`). 344 scans in the
  window, none followed by a change within 10 s of its end. What changes the byte: not known.
- **The signal, and the test fixed on Dec 30 (observed; review: holds).** Eight turns since
  Dec 31 00:00: to strong at 11:37:40 of Dec 31, to weak at 13:27:10, to strong at 17:43:40, to
  weak at 23:45:10; to strong at 05:53:11 of Jan 1, to weak at 11:53:11, to strong at 13:27:11,
  to weak at 17:55:11. Weak to about 19:27:41, then −40 dBm at 19:30 (after the fetch). Three of
  the eight turns lie at :27 to :38. The test of BACKLOG 19 e (band and criterion fixed on Dec
  30): on Dec 31, 4 turns, 1 in the band of 50 to 72 minutes after a slot of client B (the turn
  of 17:43:40, 64.97 minutes after one); on Jan 1 to 19:34, 4 turns, none in the band (that of
  17:55:11 lies 75.55 minutes after one). Since Dec 31 00:00: 8 turns, 1 in the band, against the
  prediction of at least 4 among at least 10 by Jan 7 00:00. Since Dec 24: 11 of 37 turns in the
  band after client B, 3 of 37 after client A (before Dec 24: 3 of 47 and 4 of 47). The slots are
  extrapolated 20 days from the last anchor of the router's log, Dec 11. One more pair of files
  on channel 6 (the fourth): in a strong file (Jan 1 07:15 to 08:30; the logger at −36) the
  access point's beacons carried PHY byte 5 in the 0x57, 0x59 and 0x5c forms in 25,268 of
  27,052, in a weak one (01:00 to 02:15; −50) in the 0x67, 0x65 and 0x69 forms in 25,555 of
  27,257; the unicast frames that are not CCK read medians of −28 and −27 dBm. Limits as before:
  the two files differ in time of day and in scan load. In the 12 dumps of the window (six weak,
  six strong) no word or RF register passes the strict test; 21 words vary inside each class
  with no value seen in both, the four mailbox words among them. The scan cache: 110 weak lines
  against 154 strong lines of the day; AP-R1, BSS-1 and BSS-2, the other BSSes of the home
  network on channel 6, read means within 1.7 points of each other in the two classes (67.2 to
  67.8 against 68.1 to 68.9), the connected BSS 69.9 against 83.6,
  which follows the driver's signal (within ±2 of dBm + 120 in 88 of 110 and 91 of 154 lines):
  no independent reading.
- **One failed check of the watchdog on Jan 1 (observed; cause: cannot tell from the Pi).** The
  `wifi-watchdog` logged "unreachable (1)" at 12:06:43 and "reachable again" at 12:08:10, with
  the Ethernet link up (log-only). The radio link was up: the logger's rows of 12:06:11 to
  12:08:11 read 5.7 to 6.3 beacons/s at −48 dBm, the beacon-loss counter 95 throughout, no
  failed transmit. The data path is not shown.
- **A correction (ERRATA 35).** The Dec 30 count quoted "4,885 config() calls (the carried
  total; the per-file lines sum to 4,471: the difference is calls that straddle a file's end)".
  The per-file lines of `tools/readbacks.py` are calls per hour in a file, a rate: their sum is
  no count. The carried totals stand. The journal of Dec 30 had answered the review of that day,
  which found the per-file counts to add up to 4,885, with "not right": the reviewer was right.
  Marked in STATE and BACKLOG.
- **What this means.** Nothing for the hypothesis: no wrong read by the tool's rules and no wedge
  on the control build in 35 captured hours of session 7. For the burst: it is not a fixed hourly
  event (two stretches of 13 and 14 hours without, and one hour without after fifteen with);
  its frames are unicast and probably addressed to the Pi (an inference), and what they hold is
  still open. *[Jan 2: shown by the listener: addressed to the Pi, identical, 1,500 zero bytes
  after the Ethernet header; see that day's section.]* For 0x001D: its changes at :27 to :29 come in weak hours without the burst, and
  lie near the start of a burst when one comes (the largest count of 24 under the hour-shift
  control, one window): that one hourly event lies behind both is a hypothesis, with a
  prediction fixed for the next days.
## Jan 2, daily run (16:09): session 7 counted on over 21 hours; the hourly receive burst seen by a listener on the Pi: identical frames addressed to the Pi, 1,500 zero bytes each, with the address of the access point as source; none at night

The daily run of Jan 2 began at 16:09: homesever was off again, from after its hourly check of
04:07:18 until 16:09:45 (its kernel start), so the Pi was unwatched for 12 hours. It had not
stopped: up 2 days 17 h at 16:10, the kernel start of Dec 30 23:10:30. The control build is in
memory and the link works on channel 6. No register write, no reload, no reboot, no scan asked
for. One change on the Pi: byte 0x001E joined the register watcher at 16:48:23 (read-only), after
the review. One review (`~/wedge-captures/20270102-1609-daily/`): the counts hold; two sentences
of the first draft did not hold and are replaced here (that the zeros were shown to be what the
access point sent; that the beacon-loss counter never moved at a burst), and the listener's
timing inside a burst is its own.

- **The control build, session 7 counted on from Jan 1 19:34:25 to Jan 2 16:17:22, channel 6
  (observed; review: the numbers hold).** 18 capture files (the second part of the file that was
  the live copy of Jan 1, 16 rotated files and the live file), no gap of 2 s or more inside a
  file. 0 wrong reads by the three rules in 11,048 config() calls (0 elsewhere). The tool set
  aside 2 differing reads of 0x0820 as unconfirmed: in one file, both inside a channel change,
  the capture line of each shows an RF readback word (00107406) and the rest of that channel
  change is missing from the capture; the read was in flight 412 and 422 µs, the length of two
  transfers, which fits a lost completion line paired with the reply to the next read (the
  review's reading; `stampctx-0820-*.txt`). The same two lines lost twice is a pattern, not
  chance: what the driver received in those two calls cannot be told. Also set aside: 14 RF
  readbacks with only the channel differing and 9 reads of 0x0824 after a cut HSPI sequence.
  7,967 four-byte reads of 0x0800 in associated bins; 0x0900 = 0 in all reads and seven dumps; of
  215,861 four-byte reads of six registers those two differed and 6 have no completion line; the
  beacon-loss counter rose from 123 to 180 (57 beacon-loss events in the journal); no disconnect
  and no kernel line in 5,959 journal lines, no gap of 100 s or more; no episode by rule L (E15:
  7,807 healthy samples; rule A is not usable on channel 6). Not judged: 4,333 transfers by
  `suspects.py` (longer than 2 ms); 69,949 "overlapping control transfers" (36,464 outside
  config()), 68,211 of them in two files after two lost callback lines each: while a submit has no
  callback line every later transfer counts as overlapping (`overlaps-4-10.txt`; found by the
  review); lines lost in holes (20 callbacks, 23 submits). With the earlier parts the session
  has 25,020 config() calls without a wrong read by the tool's rules in its 65 hours.
- **The hourly receive burst: when it came (observed at the Pi; review: holds for the times).**
  No bin of 300 KB or more in ten seconds from Jan 1 19:34:29 to Jan 2 04:15:19 (eight capture
  files), and the listener's heartbeats read the same kernel counter of IP header errors, 24,967,
  from 21:05:25 to 04:25:39. Then one burst in every hour from 04 to 15 of Jan 2: 12 bursts in 19
  bins, 1,502 to 3,547 KB in the capture's bins, the first bin of each starting between :28:20
  and :30:18. The kernel's counter read 43,329 at 16:23:00: 13,044 more than at the listener's
  end (07:37), over the eight bursts from 08:29 to 15:29, about 1,630 a burst. Since the boot of
  Dec 30 the burst came in the hours 13 to 15 of Dec 31, 05 to 19 of Jan 1 and 04 to 15 of Jan 2,
  and in none of the hours Dec 30 23 to Dec 31 12, Dec 31 16 to Jan 1 04 and Jan 1 20 to Jan 2 03.
  In the logger's rows around each of the twelve bursts the beacon rate reads 5.2 to 8.8 per
  second, and the one row that holds a burst reads 55 to 96 received packets a second against 18
  to 28 in the other rows. The beacon-loss counter reads the same in the rows after each burst as
  in the row before its first bin; one loss lies in the 30 s before the 06:28 burst began (150 to
  151 at 06:28:42, the burst from 06:28:52).
- **The hourly receive burst: what its frames are as the Pi's stack receives them (observed,
  n = 5,318 frames of four bursts; review: holds).** The listener left on Jan 1 (version 2) ran
  from 20:55:25 to 07:37:26 of Jan 2: 64 heartbeats, no packet dropped by its socket. It logged 13
  groups of frames of 1,400 bytes or more with ethertype IPv4: nine single frames (multicast
  discovery frames of one device, UDP port 5353, a valid IP header) and four bursts, 04:28:52
  (1,721 frames), 05:28:48 (1,082), 06:28:52 (1,477) and 07:30:23 (1,038). All 5,318 frames are
  byte for byte one frame (one salted hash in all four groups): 1,514 bytes as the Pi's stack
  sees it; the Ethernet destination is the Pi's own address on wlan0 and the Ethernet source is
  the address of the access point the Pi is associated with (the listener's own comparisons with
  the interface's address and the BSSID of the link); ethertype 0x0800; the last byte that is not
  zero is byte 12; the 1,500 bytes after the Ethernet header are all zero. The kernel counted
  each as an IP header error: its counter rose by exactly the number of frames of each burst
  (+1,721, +1,082, +1,477, +1,038), by 0 around each single frame, and by 5,318 over the run.
  Each burst came in three or four groups of frames with pauses of 0.4 to 1.7 s between them, in
  which the socket was empty; inside a group the listener's stamps (the smallest gap equals the
  median, 2 ms; spans of 6 to 10 s) show how fast it drained its socket on a Pi 1, not the timing
  on the air. The capture holds 17,587 completed receive transfers of 1,400 bytes or more,
  unicast, in the bins of the twelve bursts (16,292 without the PHY-status bit, 1,295 with):
  1,778 against the listener's 1,721 at 04:28 and 1,058 against 1,082 at 05:28, so the two
  records agree on the times and not one to one on the frames. In all 17,587 the descriptor's
  `crc32` and `icverr` bits are clear (`struct rtl8xxxu_rxdesc16`, rtl8xxxu.h:138-139), as in the
  438,979 beacons of the same files (`burstfc2.txt`, counted after the review).
- **What that shows, and what it does not.** Shown: the frames are addressed to the Pi (the
  inference of Jan 1 from the kernel's counter), they are identical, and they reach the stack as
  Ethernet frames whose payload is zero. Not shown: (i) whether the access point originates them
  or sends them for a device of the LAN under its own address: only "the Ethernet source equals
  the BSSID" holds (the review; the kernel's conversion of a data frame to Ethernet is not in the
  local sources). (ii) Whether the zeros are what the sender put into the frames or came out of
  the stick's decryption. The first draft took them for the sender's because the frames had
  passed the CCMP check; the review found that rtl8xxxu_core.c:6430-6432 sets
  `RX_FLAG_DECRYPTED` whenever `swdec` is clear and `security` is not none, without looking at
  `icverr`, so mac80211 never checked these frames, and the capture holds 32 bytes of a transfer.
  The count the review asked for says that the stick reports neither an FCS error nor an ICV
  error for them; whether its check covers these frames, and what was on the air: cannot tell. A
  sniffer on channel 6, or a capture that keeps the whole transfer, would decide it. (iii) Which
  function of the access point sends them, and why in some hours and not in others: not known.
  The hours with the burst since Dec 30 lie between 04 and 19 o'clock and those without between
  20 and 04 o'clock; time of day and the burst cannot be separated (the review).
- **The changes of 0x001D, byte 1 of `REG_RSV_CTRL` (0x001C; rtl8xxxu_regs.h:72; observed;
  review: the counts hold, the comparison does not).** 44 changes in the window, in pairs 2 to 5
  s apart (about 28 events). In the 12 full hours with the burst none lies at :27:00 to :29:59
  and 38 at other seconds (3.17 an hour); in the 8 full hours without: one at :27 to :29
  (00:29:56) and 4 at other seconds (0.50 an hour). No change lies within 60 s before or after
  the start of a burst bin (1.3 expected over the seconds of the window; p ≈ 0.27). Every hour of
  the window is of the class between the lines (−36 to −46 dBm). The rule fixed on Jan 1 for
  hours with a burst cannot be evaluated: there is no change at :27 to :29 in such an hour. As
  the hours with the burst are those of 04 to 15 o'clock and those without those of 20 to 03, the
  difference between the two counts (38 against 5) says nothing about the burst; it stands for a
  day with other hours. 298 scans in the window, 4 of them followed by a change within 10 s of
  their end. What changes the byte: not known.
- **Byte 0x001E, byte 2 of the same register (unnamed; observed).** The dumps of Jan 1 21:27
  and Jan 2 00:27 read CE, those of 03:27 and 06:27 read 3E, 09:27 CE, 12:27 and 15:27 3E: it
  changed three times in twelve hours with no write of the host (by the dumps' times only,
  three hours apart; n = 7 dumps). So the watcher reads it once a second from 16:48:26 of Jan 2,
  in one line with 0x001D: the times of both bytes are known to the second from there (the
  watcher's sample numbers start again at 1 at its restart).
- **The signal, and the test fixed on Dec 30 (observed; review: the counts hold; the turns of
  Jan 2 are not the phenomenon the test was fixed for).** The logger read −40 dBm in 1,413 of its
  1,955 rows of Jan 2 (to 16:17) and −44 in 231: a level between the strong (−32 to −36) and the
  weak (−48 to −50) forms of the days before, since 19:35:11 of Jan 1. No run of six rows or more
  at −46 dBm or less, and none of two or more at −29 or more. By the rule of the test (weak at or
  below −46, strong at or above −36, rows between keep the block) Jan 2 has eight turns to 16:17
  (01:13:11, 01:51:11, 02:42:12, 03:05:12, 11:55:12, 12:10:12, 14:36:42, 15:49:42). The four
  blocks that the rule classes as weak on Jan 2 (37.5, 22.5, 14.5 and 72.5 minutes) hold 298 rows,
  20 of them at or below −46 dBm (among them the values the logger writes between frames); the
  others read −40 and −44. The count of the test: Dec 31, 4 turns, 1 in the band of 50 to 72
  minutes after a slot of client B; Jan 1, 5 turns, 0; Jan 2 to 16:17, 8 turns, 0; since Dec 31
  00:00: 17 turns, 1 in the band, against the prediction of at least 4 among at least 10 by Jan 7
  00:00. Of the 17 turns, 9 end or begin blocks whose rows lie at a class line; 8 (those of
  Jan 2) delimit blocks of rows between the lines. No pair of files today: no weak block and no
  strong block. The scan cache (287 lines) was not compared: its two classes of the day are made
  by single rows.
- **The watchdog, the hourly check and SSH (observed).** The `wifi-watchdog` logged no line of
  its own from Jan 1 19:20 to the fetch. homesever's hourly check ran eight times from 21:07 of
  Jan 1 to 04:07 of Jan 2, each with link_bad=0; at 16:09:49 it logged "Pi unreachable over
  Ethernet (1)" while the Pi ran on, and two SSH calls of this run ended with "server not
  responding" (about 16:21, a minute after a fetch of 160 MB, and 16:46): the reason is not kept
  (the setup request of Dec 25).
- **What this means.** Nothing for the hypothesis: no wrong read by the tool's rules and no wedge
  on the control build in 65 hours of session 7 (two reads unconfirmed). For the burst: it is
  traffic to the Pi of one identical frame, about 1,000 to 1,700 an hour when it comes, which
  the Pi drops as malformed; it costs the link nothing visible (no beacon loss at a burst); its
  sender and its hours are open. For 0x001D: nothing new today; the rule fixed on Jan 1 waits
  for a day with the burst at other hours.

## Earlier reports

> **Dec 18 — a wedge on the first unmodified night of the A/B test,
> repaired without a reload (see the section "Dec 18"; one review).** With
> the unmodified module, 22 h 54 min after it was loaded and without any
> load, the driver's read of the RF readback register 0x08B8 returned
> 0x01BF4000 — the word of the events of Dec 1 and Dec 2 — inside a
> five-minute scan; it wrote 0xF4401 into `RF6052_REG_MODE_AG` and the AP
> dropped the stick about 26 s later. **Observed (n=3, one stick):** the
> same sequence of steps as on Dec 1 and Dec 2. The captured ten hours hold
> one wrong RF read and 3,043 four-byte requests for 0x0800 through onset.
> One write of the register brought the link
> back in 3 s. Evidence in
> `~/wedge-captures/20261218-0808-wedge/`.
>
> **Dec 16 — the long test of the control build (see the section
> "Dec 16: the long test of the control build").** In 13 days 15 hours in
> one driver session the build with the register buffer aligned
> away from the mutex gave no counted wrong read in 55,458 config() groups (ten
> captured hours of each of thirteen nights), no wedge and no reload.
> The archives of the unmodified driver hold ten wrong reads without a
> load, seven of them in 13,649 reads of 0x0800 in files that lie wholly
> inside an association (one per 1,950): about 21 expected in 41,496 reads
> across all lengths (Dec 23 correction, ERRATA 24). The old reads cluster and partly come
> from windows kept because a wedge followed, and the wedge rate of the
> unmodified driver without a load is not known, so the controlled
> comparison of Dec 2 remains the decisive one. Three reviews; several
> figures were corrected in their course. Counting the older archives
> found three wrong reads the list of seventeen did not hold; that the
> Nov 25 wedge began with one of them is a hypothesis (review: cannot
> tell). In the last night of the test the router probably restarted
> (*inferred*, n=1). The AP switched to channel 1 and the stick
> reconnected by itself. The AP returned to channel 11 on Dec 18. Evidence in
> `~/wedge-captures/20261216-0830-daily/`.
>
> **Dec 5-6 — dips of the beacon rate without a wedge (see the section
> "Dec 5-6: dips of the beacon rate").** Four since Dec 4, two to eleven
> minutes each, 4.0 to 8.3 beacons/s against 9.0: no disconnect, no
> reload, no wrong read. The third lies in a USB capture. **Observed
> (n=1 dip, one review):** the AP's beacon was delivered in 47.4 % of
> the beacon intervals against 91 % before and after; the AP's broadcast
> frames, sent 3.5 ms after each beacon, arrived as outside and never
> started before 3.54 ms after the beacon's boundary, also when the
> beacon was missing. **Inferred:** the AP transmitted its beacons and
> the stick did not receive them; the loss lies in the stick's reception
> of the beacon's own airtime or in what is on the air then. **Not
> known:** the cause; the router's event log (read Dec 6) cannot decide
> it, it records no beacon events. Evidence in
> `~/wedge-captures/20261206-0908-inbox/` and `20261206-1232-inbox/`.
>
> **Dec 2, daily run — the wrong word is the host's buffer, and that
> buffer shares a cache line with the driver's register mutex (see the
> section "Dec 2, daily run").** Seventeen wrong register reads by the
> driver are known, Nov 6 to Dec 2. Each word is what the driver's one
> register buffer held before the read: the payload of the last
> transfer, or — when a 1-byte mailbox read came just before — that byte
> with the two checksum bytes of that packet. Under a scan every 5 s the
> unmodified driver gave 8 wrong reads and 2 wedges in 91 min 14 s of scan windows,
> each wedge repaired with one register write (RF 0x18, n=2 with Dec 1;
> 0x0824, n=1); a build with the buffer aligned away from the mutex gave
> none in 225 load-minutes (the first 180 reviewed), with threads
> queuing on the mutex as often as on the unmodified one. The Nov 10 and
> Nov 25 wedges hold 0x0824
> values of the two wrong-word forms. **Hypothesis, strongly supported
> (third review), not the cause:** a write into the shared line during
> the DMA read makes the driver read the old content; that the writing
> thread is one queuing on the mutex is inferred. Not resolved: when a
> queuing thread does harm; one wedge was traced. The control build was
> loaded on Dec 2 at 17:14. Three reviews;
> evidence in `~/wedge-captures/20261202-0830-daily/`.
>
> **Dec 1, daily run — the wedge's trigger is one of several wrong
> register reads by the driver (see the section "Dec 1, daily run").** Six
> such reads are known from the captures, Nov 6 to Dec 1, five of them in
> one driver session. Four happened while the link was working and it went
> on working; the fifth, on Dec 1, put 0xF400B into
> `RF6052_REG_MODE_AG` and started the wedge; the sixth fell at the start
> of the Nov 6 outage. In each, something had delayed the driver's
> sequence just before (four times a mailbox read made by the
> rate-adaptation work item in another thread), and each fell while a
> scan was on channel 11 or 12 (review 3). *[Dec 2: the channel grouping
> does not hold, ERRATA #18.]* Repeating the bus pattern
> from user space 54,000 times gave no wrong read. The mechanism is not
> known: the stick answering with stale data, or the host returning the
> driver's buffer content from before the read; the controls that would
> decide are named in the section. *[Dec 2: the second, by hypothesis;
> Dec 2 section.]* A wrong read of Nov 29 21:15, harmless
> that time, is why bits 12–14 of the register read 0 afterwards. Three
> reviews; evidence in `~/wedge-captures/20261201-0830-daily/`.
>
> **Dec 1, 2026 — a recovery without reload, and a lead (see the Dec 1
> section).** The wedge of that night began when, during a background
> scan, the driver's read of the RF register `RF6052_REG_MODE_AG` (RF
> 0x18) returned a wrong value and the driver's read-modify-write wrote
> it back: bits 14, 16 and 17 set (0xF44xx) instead of 0x004xx. Writing
> the register back with bits 12–19 cleared restored the link within
> seconds, with no driver reload. On the healthy stick, three values
> with bits 14, 16 and 17 set made every transmission go unanswered, and
> clearing them restored the link each time (n=3, one stick, one
> evening). **Hypothesis:** those bits stop the AP from receiving the
> stick. **Not known:** what produces the wrong readback, why the bits
> matter, and the Nov 10 and Nov 25 wedges, whose values there were
> clean. *[Dec 2: hypotheses for the readback and for those two wedges
> (Dec 2 section); the same repair worked again on Dec 2 16:51 (n=2).]*
> Two independent reviews; evidence in
> `~/wedge-captures/20261201-0107-wedge/`.
>
> **Status (2026-11-29): root cause OPEN.** Three live wedges were
> interrogated (Nov 10, 25, 28): 8051 alive, H2C answering, TX not
> paused, MAC init registers intact; driver reload revives the stick.
> In two of them reception worked except that no authentication was
> ever answered. New on Nov 29, from the USB capture: while wedged the
> stick receives no unicast frame at all (n=1 wedge captured), and
> right after a reload unicast frames follow every answered probe
> request. *Why* is not known; see "Nov 29: the USB captures and the
> journals".
>
> **Nov 30, observations (see the Nov 30 section):** a planned
> disconnect and reconnect, 13 h 44 min after the driver was loaded,
> was answered at once (n=1) — long uptime plus a local disconnect does
> not reproduce the failure. 0x001D, the last register candidate, reads
> the "wedged" value on the healthy stick too. Two registers that the
> driver writes only when it is loaded (0x0884, 0x0E08) read other
> values in every wedged dump — and, on Nov 25, for four hours before
> the wedge while the link still worked. Today's healthy session still
> reads the driver's values at 19 h. What changes them, and whether
> they come with the fault, before it, or independently of it, is not
> known; a read-only watcher on the Pi now records every change.
> *[Dec 1: 0x0884 = 0x00000400 is the driver's own write after a read
> that returned zero, seen 20 min before the onset with the link
> working; 0x0E08 did not change in the Dec 1 wedge. Dec 1 section.]*
> *[Dec 2: both registers are the driver's own writes after lost reads
> (ERRATA #20); the Nov 25 values before the wedge are of that kind.]*
>
> **A root cause published here on Nov 10 ("calibration register
> wipe") was wrong and is retracted.** The registers it was built on
> (0x0DA2–0x0DA9, 0x0F80+) are saturating PHY error counters, not
> calibration storage. **Do not use `0x0DA2:8` all-0xFF as a wedge
> signature and do not reload on it** — it only means the stick has
> been up for about an hour. The retracted text is kept, clearly
> marked, in the [appendix](#appendix-retracted-material-nov-1012);
> see also [ERRATA](ERRATA.md) #11.

On the RTL8188CUS studied here, the adapter sometimes stopped passing
traffic. Early recoveries used a driver reload. From Dec 1 onward we
also recovered specific outages by restoring one register. This log
preserves the evidence available at each stage. See the [Dec 23 recount](#dec-23-recount)
for corrected totals and the remaining uncertainties. Firmware details are in
[firmware.md](firmware.md).

## What the retraction changes

The Nov 10 "root cause" rested on a byte-diff between a wedged
register dump and a healthy one. The cluster that stood out
(0x0DA2–0x0DA9, 0x0F80–0x0F98, 0x0FA2–0x0FA5, 0x0FB8–0x0FBB) is not
state the chip stores; it is state the PHY *counts*:

- 0xDA0/0xDA4/0xDA8 are `ROFDM_PHYCOUNTER1/2/3` in the kernel's
  rtlwifi `reg.h` — 16-bit OFDM error counters (parity, rate-illegal,
  CRC8, MCS failures). 0xF80+ is the PHY status/report block.
- On a healthy associated link they climb at roughly 13–20 counts/s
  and stick at 0xFFFF when full: 65536 ÷ ~13/s ≈ 85 minutes. rtl8xxxu
  never resets them on this chip.
- The wedged dump read all-0xFF because that stick had been up for
  four days; the healthy dump was minutes old. The diff found uptime.
- The two *healthy* dumps taken one minute apart already differ at
  exactly these addresses, the later one higher. The falsifying
  control was in hand and not looked at.
- "Neither firmware nor driver writes these registers" was true and
  irrelevant: the PHY hardware writes them.

Consequences for everything derived from the "signature":

| retracted claim | what actually happened |
|-----------------|------------------------|
| power domain loses state, registers float to 0xFF | counters saturated |
| "maiden catch" Nov 10 18:02, CAM burst at T−34 s | 0x0DA6 and 0x0DA8 filled up 11 minutes apart; the CAM write was unrelated driver activity |
| "progressive cross-domain wipe" | two counters with different rates |
| "recurring-wipe mode", ~85 min period, started after the provocation | the watchdog reloading a **healthy** link each time the counters filled: 31 times between Nov 10 16:39 and Nov 12 08:51 (journal count), beginning one hour after the check was deployed — *before* the provocation, not after it |
| provocation experiment "clean negative" | measured nothing; no conclusion about CAM churn either way |
| "signature marks the end stage, not the onset" | the signature tracks uptime, not RX health |
| "recovery always works, n≈30" | ~30 reloads of a working stick; says nothing about wedge recovery |
| "wait 2 min after reload, calibration repopulates" | counters restart from zero |

What is *not* affected: the firmware reference, the Nov 6 event
analysis, the forced-roam series, and the live fingerprint table
below — those were read from registers whose meaning is established.

## Test setup

- **The stick**: Edimax-class RTL8188CUS USB adapter (MAC
  80:1f:02:00:00:99 — pseudonymized, device-specific part withheld),
  driven by rtl8xxxu with firmware
  `rtl8192cufw_TMSC.bin` 88.2 — the exact image this repo documents.
- **The capture Pi**: a Raspberry Pi 1 Model B serving as the field
  box. In the original setup it ran the stick as its only network link, a watchdog service
  (gateway ping every ~90 s; 3 consecutive failures → driver reload,
  10 → reboot), and a usbmon capture service writing all USB traffic
  to `/var/log/usbmon-wifi.log` (rotated; ~15 min granularity after
  the rotation fix, roughly 2 h of history). By Dec 20 the Pi also had
  Ethernet access and the capture ring covered about ten hours.
- **Radio environment**: one primary AP (an ISP router,
  the gateway, with the Pi 10 cm beside it) and two same-SSID mesh
  repeaters. BSSIDs used below are pseudonyms; the real values are
  deliberately not published:
  - **AP-P** `AA:00:00:00:00:01` — primary AP / gateway
  - **AP-R1** `AA:00:00:00:00:02` — repeater 1 (auth-flaky in every
    observed event; one 13-minute backhaul outage)
  - **AP-R2** `AA:00:00:00:00:03` — repeater 2
  - **BSS-1** to **BSS-5** — other BSSes of the scan log (from Dec 26 on),
    numbered in order of first appearance there. BSS-1 and BSS-2 carry the
    home network and read alike in every scan line; BSS-3 carries it too
    and was on another channel (9 on Dec 26–27); BSS-4 and BSS-5 belong to
    other networks. The scan log names a BSS by a label derived from its
    address; which label is which pseudonym is kept with the captures
    under `~/wedge-captures/`, not here.
- **Capture decoding**: usbmon control transfers use bmRequestType
  0x40/0xC0, bRequest 0x05, wValue = MAC register address. The full
  driver↔firmware conversation is therefore readable with the register
  map in firmware.md.

## Event classification

Three events were captured/logged in the rtl8xxxu era. Verdicts after
analysis:

| event | story (router log + kernel log + capture) | verdict |
|-------|-------------------------------------------|---------|
| Nov 4 21:06 | no radio event; coincides with the manual rtl8xxxu switch-over on the Pi | manual driver work; "Disabling MAC timed out" is likely routine unload noise |
| Nov 5 07:06–07:10 | stick left AP-P (no logged AP-side trigger), re-associated **to AP-P itself** 07:09:33 with a fresh DHCP lease; gateway pings failed ~45 s later | **unresolved** — either a stick-side data-path failure or an unlogged AP blip |
| Nov 6 01:09–01:26 | AP-P's beacons verifiably stopped (capture: the 158-byte beacon stream ends at 01:09:27.7, six seconds before the beacon-loss roam); stick roamed to AP-R1; 13 min of working link; AP-R1's backhaul then died; watchdog reload | environment-side: AP blip + repeater backhaul outage |

Forced-roam experiments (router power-cycles) on Nov 6: one single
cycle and a five-restart stress series (four soft restarts + one power
cycle, last two back-to-back). All cycles recovered to AP-P within
~70 s; the watchdog never fired a reload; the H2C mailbox stayed
responsive throughout (247 reads, zero stuck) [confirmed from
captures]. The healthy roam uses the identical H2C burst to the Nov 6
event (JOINBSSRPT 0/1 + RA_MASK|EXT ×2) — **the BSS-transition burst
is benign by itself**.

## Discriminator (how future events are judged)

A firmware-side wedge requires all of:

1. Link dead with **no AP-side explanation** in the logs (check all
   three BSSIDs; the repeaters regularly impersonate wedges).
2. H2C cycle continuing in the capture (0x01CC reads returning 0x00
   while the link is dead).
3. Ideally the 0x01C4/0x01C5 readout: 0x60F2 = stuck in dispatch,
   0x4B87 = stuck in timer-int handler, 0x50C6/0x50C7 = main loop
   alive, 0x60F3 = interrupts completing.

Special rule: **stick associated to AP-P + gateway unreachable =
stick-side until proven otherwise** (no repeater in the path).

## Emulator evidence

`tools/sim8051.py` replays captured H2C sequences against the image
with stubbed ROM calls and W1C register semantics. Results:

- The full H2C model (staging, dispatch, handlers, ack discipline)
  validates dynamically: basic and EXT staging, unknown-id ack, the
  ignored cmd 7, ack-bit placement [confirmed].
- With seeded association flags and a timer-event storm through the
  timer-int vector, the firmware enters **TXPAUSE = 0xFF and cannot
  leave it**: the recovery H2C set (JOINBSSRPT, RA_MASK, the cmd-59
  mode kick) skips its drain/unpause sequence because the mode nibble
  is unchanged. Mailbox fully responsive throughout — the field
  signature of a TX-side wedge [lab-reproduced].
- The firmware reference later identified the matching real-code
  mechanism: the unpause from TX states 4/5 is power-vetoed by the
  SPS0 settle poll (firmware.md, "State engines"). Zero field
  confirmation so far; no captured event matches it.

## The Nov 7-10 event: first live-wedged specimen (root cause open)

> *[Dec 2: the dump of this wedge holds 0x0824 = 0x80000400, one of the
> two forms a lost read produces (built from that session's 0x0884
> value). Hypothesis, not tried that day: the same fault as the wedge of
> Dec 2 11:31, which one write of 0x0824 = 0x80390004 repaired (n=1).
> "Dec 2, daily run" section; ERRATA #22.]*

Timeline (router log + kernel + NetworkManager + watchdog, all
cross-checked): associated since Nov 6 16:00; kernel and NM silent for
2.5 days; watchdog pings to the gateway succeeded throughout while
external hosts could not reach the Pi (broadcast RX dead, unicast RX/TX
to the gateway alive — "zombie association"); spontaneous recovery via
beacon-loss roam at Nov 9 17:33; brief data-path blips every 2-3 h
after; at Nov 10 06:53 the radio died for good (auth attempts to all
APs unanswered, supplicant blacklisted, endless scanning, zero
associations). An Ethernet cable to the Pi (its Pi-1 RJ45) restored a
control path while leaving the stick wedged — enabling the first
**live register interrogation of a field wedge**, via tools/regread.py
(updated for the Linux 6.18 usbfs struct change: the ctrltransfer
struct gained a trailing data pointer; request number and calling
convention now computed per-arch).

Live wedge fingerprint (Nov 10, ~13:45):

| register | value | meaning |
|----------|-------|---------|
| 0x01C4/5 | 0x50C6/0x50C7, toggling | **8051 main loop alive** (heartbeat) |
| 0x01CC | 0x00 | H2C mailbox clear, idle |
| 0x0130-3 (FWIMR) | 33 00 07 00 | init values, never changed |
| 0x0134-7 (FWISR) | 08 01 00 02 | pending bits only on disabled sources — no stuck dispatch |
| 0x0522 TXPAUSE | 0x00 | **TX not paused** — the emulator's TXPAUSE-stuck mechanism ruled out |
| 0x06A0/2/4 RXFLTMAP | FFFF/0000/FFFF | management+data filters **open** |
| 0x0608 RCR | 700060CE | plausible init value |
| 0x0284 RXPKT_NUM | ~0 | no RX backlog |
| 0x0136 FWISR2 | 0x00 | **no beacon-DMA interrupts** — 3 APs beaconing, MAC accepts nothing |

Verdict so far: **every firmware-side suspect is eliminated** — the
8051 brain is healthy, TX unpaused, filters open, USB control alive —
while the **receive path is dead between PHY and MAC** (zero BSS
visible in scans, no beacon processing, yet bulk-in traffic flows with
unusable frames). The follow-up register diff led to the retracted "calibration wipe"
conclusion (appendix); the cause of the dead receive path is open.
Reading the zombie phase as the same failure progressing (broadcast
RX first, then unicast, then all RX) is a hypothesis, not a finding.

## The Nov 25 event: second live-wedged specimen (root cause open)

> *[Dec 2: the three dumps of this wedge hold 0x0824 = 0x80BF4000, the
> form a lost read produces from a 1-byte mailbox read (its byte, the
> USB checksum bytes `40 bf`, the old byte 3). Hypothesis, not tried
> that day: the same fault as the wedge of Dec 2 11:31, which one write
> of 0x0824 = 0x80390004 repaired (n=1). The changed 0x0884 and 0x0E08
> of the four hours before the wedge are the driver's own writes after
> lost reads, with the link working. "Dec 2, daily run" section;
> ERRATA #20 and #22.]*

Observations from one event (n=1); nothing here is a cause.

- **Onset:** at 20:47 AP-P deauthenticated the stick (reason 4,
  inactivity). For the next 3.5 h all 865 authentication attempts, to
  all three APs, went unanswered. No automatic reload ran (watchdog
  log-only), so the stick was interrogated still wedged; a manual
  driver reload at 00:20 recovered it on the first authentication.
- **Before the onset:** the median beacon rate fell from 8.7/s
  (16:00–19:00) to 7.4/s (19:00) and 6.8/s (20:00). Whether this is a
  precursor is untested. [2026-11-29: tested against the other seven known
  onsets — not a precursor, see the Nov 29 section.]
- **Before the onset, in the saved capture** [added 2026-11-30]: from
  about 16:48 until 20:47:47 the driver read 0x00000400 at 0x0884 and
  0x0180280B at 0x0E08 — the values of the wedged dumps below — at
  every write, while the stick was associated and lightly loaded. See
  the Nov 30 section.
- **8051 side, as on Nov 10:** heartbeat toggling, mailbox idle, TX not
  paused, RX filters open.
- **Unlike Nov 10, receive worked:** scans listed 8 BSSs with plausible
  signal levels (AP-P −40 dBm, neighbouring networks −57…−88 dBm),
  last seen 7–14 s earlier, and bulk-in traffic kept arriving.
- **Transmit, host side, looked normal:** every bulk-out transfer to
  the stick completed, and the management-frame TX descriptors were
  byte-identical to the healthy period. Data-frame counters stayed
  frozen.
- **Hypothesis:** frames are accepted by the chip but do not reach the
  air, or reach it undecodable. Settling this needs an independent
  sniffer on the channel during an event.
- **Register comparison** (wedged: 3 dumps Nov 25 + 1 dump Nov 10;
  healthy: 3 dumps 2 min after the reload, the two Nov 10 dumps, and on
  Nov 26 — about 1 h after the reload — 3 dumps associated plus 3
  dumps disconnected while scanning). Live counters, the saturating PHY
  counters, values the driver itself writes per state (0x0824, 0x0884,
  0x08B8, 0x0E08–0x0E0B: the same writes appear in usbmon during the
  healthy scanning control) and command remnants (0x0088) are excluded.
  - Six candidates from the first pass dropped to **two**. 0x0403,
    0x040B, 0x013C and 0x0126 show the "wedged" values (FF, FF, E0,
    07) on the healthy stick one hour after the reload, associated and
    scanning alike. They change with uptime; the first healthy dumps
    were taken too soon after the reload to be a control.
  - Still different in every wedged dump and no healthy one: 0x06B8
    (unnamed; 03 vs 00) and 0x001D (byte 1 of REG_RSV_CTRL, bit 4
    unnamed; 21 vs 31). n=2 events, meaning unknown. Neither was
    checked for drift over hours on a healthy stick. [2026-11-30: both
    parts of this did not hold. 0x001D later read 21 on the healthy
    stick too, so it is not a marker; and 0x0884 and 0x0E08 were
    wrongly excluded above, because the driver only mirrors them there.
    See the Nov 30 section and ERRATA #12.]
- **RF registers** (path A, 0x00–0x3F, `tools/rfread.py`, which
  repeats the driver's own 3-wire read sequence; 3 passes each). Wedged
  (Nov 25, channel 11) vs healthy associated (Nov 26, channel 11): all
  equal except RF 0x00 (moves between passes) and RF 0x07
  (RF6052_REG_GAIN_TX in rtl8xxxu_regs.h; wedged 4A400, healthy
  4C000). RF 0x07 is not in the driver's radio init table and also
  differs in the healthy scanning control (2A800, taken on channel 1),
  so it varies with state on its own. One wedged reading; not a
  candidate until it is seen again in a wedge and its healthy range is
  known. [2026-11-29: it was seen in the second wedge and then, at
  21:17 that day, on the healthy stick — dropped, see the Nov 28
  section.]

Evidence (local, not in the repo): `~/wedge-captures/20261125-2047-wedge/` and `~/wedge-captures/20261126-controls/`
with a SUMMARY.md.

## The Nov 28 event: third live-wedged specimen (root cause open)

> *[Dec 2: RF 0x18 = 0xF4401 in this wedge is the first kind of the
> "Dec 2, daily run" section: a lost read of 0x08B8, by its value; the
> same value as the wedge of Dec 2 16:25, which one write of RF 0x18
> repaired. It was recovered by a reload then.]*

Observations (n=1 event unless stated); nothing here is a cause. An
independent reviewer checked the RF items against the raw files; its
verdicts are given in brackets.

- **Onset 00:51** (passive logger only: the authentication-retry spam
  rotated the whole journal, and usbmon keeps only hours, so the onset
  journal and USB capture are lost). At 00:50:36 the stick was on AP-P
  at 8.0 beacons/s (normal ~9); at 00:51:06 the logger showed a
  station entry for one of the repeaters at −62 dBm; from 00:51:36 on
  it was never associated again. [Corrected 2026-11-29: `assoc=` in the
  health log only means that a station entry exists, i.e. that an
  attempt is in progress; it does not show an association with the
  repeater.] Unlike Nov 25, there was no inactivity deauthentication
  to see (no journal).
- **Interrogated after ~62 h, still wedged** (Nov 29 15:02): same
  fingerprint as Nov 25 — 8051 heartbeat alive, mailbox idle, TX not
  paused, RX filters open; receive works (scan lists AP-P at −32 dBm
  and neighbours); every authentication goes unanswered; netdev
  counters frozen.
- **Registers:** 0x06B8 reads 00 here, so it no longer separates
  wedged from healthy. 0x001D (byte 1 of REG_RSV_CTRL, bit 4
  unnamed) reads 21 in all three wedges (Nov 10, 25, 28) and 31 in
  every healthy dump. No healthy dump exists at long uptime or after a
  long disconnect, which is the confound that removed 0x0403/0x040B.
  [2026-11-30: the healthy dumps of that day, 13.6 and 17.6 h after
  the driver load, read 31 and 21; the healthy stick reads 21 too. Not
  specific to the wedge; see the Nov 30 section.]
- **RF (path A) — candidates dropped 2026-11-29.** [Original wording:
  RF 0x07 (RF6052_REG_GAIN_TX) reads 4A400 in both RF-read wedges,
  and 4C000 / 2A800 in the two healthy reads; RF 0x0A/0x0B on the
  wedged stick matched the healthy channel-11 values; "TX-side RF
  state frozen in the wedge" was called a hypothesis at most.] The
  healthy controls of Nov 29 ended this: the same healthy stick,
  associated and with no reload or disconnect, read (0x07, 0x0A, 0x0B)
  = (2AC00, 1AD81, 54E67) at 15:28, (2A800, 1AD91, 54E67) at 18:17 and
  **(4A400, 1ADB1, 54667) at 21:17** — at 21:17 exactly the wedged
  triple. RF 0x0A and RF 0x0B are `RF6052_REG_TXBIAS_G` and
  `RF6052_REG_TXPA_AG` (rtl8xxxu_regs.h); all three change on a
  healthy stick within hours, so their values do not separate wedged
  from healthy (n=3 healthy reads, n=2 control reads; independent
  review: "holds as an observation, not a general rule"). Why they move
  is unknown; the driver writes none of them at runtime. RF 0x18
  (`RF6052_REG_MODE_AG`): the F4401 of the Nov 28 wedge is simply the
  driver's own value for channel 1 (written through 0x0840,
  `REG_FPGA0_XA_LSSI_PARM`, with the RF address in bits 20–27), and
  bits 12–14 of that register changed between healthy reads too
  (0740B at 15:28 and 18:17, 0040B at 21:17).

- **Router log** (main router only; it logs successful logins and
  sign-offs, not failed attempts): the router logged the stick as
  signed off at 00:51:00, between the logger's last healthy sample
  (00:50:36) and its sample on the repeater (00:51:06); no further
  successful login until the reload. On Nov 25 its sign-off time
  (20:47:47) matches the stick's inactivity deauthentication. No other
  router event near either onset stands out.
- **Staged recovery (Nov 29, 15:20):** `ip link set wlan0 down/up`
  (in rtl8xxxu: stop/start = TX pause, RX filter, RF disable/enable,
  USB URBs; no firmware download, no calibration) did **not**
  recover it within 3 min. 0x001D changed 21 → 41 on down and stayed
  41. A driver reload at 15:24 recovered it within 16 s, and 0x001D
  read 31 afterwards. n=1: the fault survives an RF disable/enable and
  a URB reset; what the reload adds (firmware download, MAC/BB/RF
  init tables, calibration) is not separated.

Evidence (local): `~/wedge-captures/20261128-0051-wedge/` with a
SUMMARY.md.

## Nov 29: the USB captures and the journals (observations)

Everything here is an observation with its n. An independent reviewer
rebuilt each statement from the raw files (three reviews of 2026-11-29)
and corrected the first wording of several; the corrections are worked
in. No cause is claimed.

**While wedged, the stick receives no unicast frame.** The usbmon
capture keeps the first 32 bytes of every USB transfer: for a received
frame that is the whole RX descriptor (`struct rtl8xxxu_rxdesc16` in
`rtl8xxxu.h`) and none of the 802.11 header. Its `bc` and `mc` bits
(bits 31 and 30 of the second dword) still sort every frame. In the
capture of 2026-11-29 14:00–15:00 (wedged since Nov 28 00:51) the stick
sent 2,382 probe requests and received 30,643 frames, all broadcast or
multicast, **0 unicast**. In the next file, from 15:00:29 until the
reload that began at 15:24:27 (including the `ip link` down/up of
15:20): 954 probe requests, 11,627 frames received, again 0 unicast.
Right after the reload, in the same unassociated scanning state,
unicast frames followed the probe requests on channels 1, 2, 3 and 11
(5–23 ms later; the replies on 2 and 3 carry the sequence numbers of
the channel-1 APs), and the authentication exchange went through:
TX 128 bytes, RX 128 unicast, TX 64, RX 64, then association. n=1 wedge
captured, n=1 reload. Four later files while associated (background
scans every 5 min) show 181–234 probe requests and 65–83 unicast frames
within 40 ms of a probe each; that is a different state, not a control.
The capture cannot tell two explanations apart: the stick's frames
never reach the air or are undecodable, or the unicast answers are
dropped inside the stick. That no access point answered while
neighbouring APs answered at once after the reload argues against the
APs blocking this station.

**Every beacon-loss disconnect in the logs ended in unanswered
authentication until a reload.** In the journals of 2026-11-12 to
11-26, six disconnects were preceded by a `CTRL-EVENT-BEACON-LOSS`
three seconds earlier (all `CTRL-EVENT-DISCONNECTED reason=4
locally_generated=1`, 118–815 min after the previous driver reload).
In five of them 8–12 `send auth` attempts followed and none was
answered before the watchdog reloaded the driver 176–209 s after the
disconnect; after the reload authentication succeeded without a
retransmission in each (in the other 197 reloads of these journals the
first frame was not answered either: a retransmission was logged and
the answer came 2–5 s after the first `send auth`; see the Nov 30
section). The sixth was reloaded in the same second. None of the 404 other episodes
had a beacon loss in the two minutes before it. None of the six could
show recovery without a reload, because the watchdog of that era always
reloaded; in the log-only era the two onsets (Nov 25, Nov 28) did not
recover in 3.5 h and 62 h. Not tested: whether a deliberate disconnect
on a long-loaded driver ends the same way.

**Nov 25, when traffic stopped.** The watchdog's gateway pings through
wlan0 ran every 60–90 s. No run failed between 18:00:03 (first line of
that day's journal copy) and 20:46:26. The run that started at 20:47:45
failed, the AP's deauthentication arrived at 20:47:47, and the first
unanswered authentication was sent in the same second. Whether the
pings were already lost before the deauthentication cannot be decided at
this resolution. The reduced beacon rate of the hours before (next
paragraph) did not stop the stick's own traffic.

**Beacon rate before onsets is not a precursor.** Passive logger, one
sample per 30 s, 2026-11-12 to 11-29: in 249 hours that were entirely
associated to AP-P the hourly median beacon rate was 7.4–9.2/s (1st to
99th percentile 8.6–9.2). Before the Nov 25 20:47 onset it was 7.4/s in
the hour before, with a low tenth percentile already two hours earlier;
before the other seven known onsets (the six beacon-loss disconnects
and Nov 28) it was 8.8–9.1/s. Brief dips occur at other times without
any onset. Whether the Nov 25 dip was the AP or the stick cannot be
told without a second receiver.

**Hypotheses (untested):** the wedge is a state that appears between
the last good traffic and the first authentication attempt after a
disconnect: either the stick's transmissions are then no longer
answered, or unicast answers no longer reach the host. It may depend on
the time since the driver was loaded (the six episodes above are
118 min or more after a reload; reconnection at once was only seen
right after one). Wrong if deliberate disconnect/reconnect cycles
succeed after hours of uptime, or if unicast frames arrive on a wedged
stick once the MAC's own-address filter is bypassed (`RCR_ACCEPT_AP`,
bit 0 of `REG_RCR`, rtl8xxxu_regs.h). [2026-11-30: the first "wrong
if" was tested once — a deliberate disconnect of 68 min and a
reconnect 13 h 44 min after the driver load were answered at once; a
local disconnect is still not a beacon loss or an AP deauth. See the
Nov 30 section.]

Tool notes from this evening, so they are not rediscovered:

- usbmon text stamps wrap every 4096 s. Unwrapping them as 32-bit
  microseconds invents a gap of 199 s per file and stretches every span
  by 3.3 min; the captures themselves are continuous.
- `tools/scanstats.py` and `usbstats.py` count frames by class,
  `tools/episodes.py` lists disconnect episodes, `tools/healthstats.py`
  the beacon statistics. `tools/regwrite.py` is the register write path
  (refuses the eFuse/EEPROM registers in code and logs every write; so
  far never used on hardware).
- The AP advertises PSK and SAE (RSN element of its probe response);
  the exchange sizes after the reload (128, 128, 64, 64 bytes) are
  those of SAE commit and confirm frames, inferred from lengths only.

Evidence (local): `~/wedge-captures/20261129-agent-run/` (scan
statistics, reload transition, episode table, beacon statistics, the
three reviews) and `~/wedge-captures/20261129-controls/` (the healthy
RF reads with their review).

## Nov 30: the reconnect control, 0x001D, and registers 0x0884 and 0x0E08

Observations with their n. An independent reviewer checked them
against the raw files (review of 2026-11-30 09:55, saved with the
evidence; its corrections are worked in). No cause is claimed.

*[Dec 1: the question of this section about 0x0884 and 0x0E08 is
answered in the Dec 1 section and ERRATA #14 — 0x0884 = 0x00000400 is
the driver's own write after a read that returned zero, 0x0E08 did not
change in the Dec 1 wedge. Passages below that call them candidates
are kept as the record of Nov 30.]*

**A planned reconnect 13 h 44 min after the driver load was answered at
once (n=1).** The `disc` control disconnected wlan0 with `nmcli` at
04:00:07 and reconnected it at 05:08:58. The kernel log shows the driver
loaded on 2026-11-29 at 15:24:33 and nothing driver-related in between.
At 05:08:59 authentication was answered without a retransmission being
logged (the kernel notes the first `send auth` twice because two
requests were issued), the association response (status 0) arrived and
the key handshake completed, all within that second; the watchdog's
ping through wlan0, which had failed 51
times during the disconnect, succeeded again at 05:09:46. So a
deliberate disconnect and reconnect on a driver loaded 13 h 44 min
earlier did not reproduce the failure. It was a local disconnect, not a
beacon loss or a deauth from the AP, and it is one cycle.

**In the healthy scanning state the answers arrive (n=1 control).** The
control kept the stick unassociated, one scan every 4 s. Its three
15-minute capture files (04:15–05:00) each hold 2,920–2,931 probe
requests sent and 2,112–2,220 unicast frames received, 2,089–2,162 of
them within 40 ms after a probe request; on channel 11, 437–438 unicast
frames within 40 ms after 225–226 probe requests. The wedged capture of
Nov 29 14:00–15:00 holds 2,382 probe requests and no unicast frame. In
the file that holds the reconnect, the exchange is the same as after
the Nov 29 reload: TX 128 bytes, RX 128 18 ms later, TX 64, RX 64 4 ms
later, then the association request (TX 164) and its response (RX 208
after 13 ms, RX 155 after 18 ms).

**0x001D also reads 0x21 on the healthy stick (observed).** The control
read 0x31 at 00:17, 03:17 and in its eight reads from 05:00:12 to
05:07:54 (unassociated), and 0x21 at 06:17:11, eight minutes after the
reconnect, the stick associated. A full dump at 09:01:31, a twelve-second
test run of the register watcher (three lines, 09:14:47 to 09:14:57)
and three direct reads at 09:15:31 also gave 0x21, between logger
samples of 9.3 and 9.1 beacons/s. So 0x21 has been read in every wedged
dump and on the healthy stick: it is not specific to the wedge. It
changed between 05:07:54 and 06:17:11, across the disconnect and
reconnect — 31 while associated before them, 21 while associated
after. What it reflects is not known (bit 4 has no name in either
driver header), and it has not been read after a fresh driver load and
a second reconnect; the watcher now records it. The playbook's step
that writes 0x31 to a wedged stick is withdrawn (bit 0 of the register
is the 8051 reset).

**Two registers read the driver's init values in every healthy dump and
other values in every wedged dump (observation; n=3 events).** Redone
over all full dumps with `tools/regcmp.py`: 7 wedged (Nov 10 ×1, Nov 25
×3, Nov 28 ×3) and 13 healthy (Nov 10 ×2, Nov 26 ×9, Nov 30 ×2; between
2 min and 17.6 h after a driver load, associated and scanning — none as
old as any of the wedged dumps). "Healthy" here means: taken from a
session without a recorded fault. The wedged values are also read
hours before a wedge; see below.

- 0x0884 (`REG_FPGA0_ANALOG2`, rtl8xxxu_regs.h;
  `RFPGA0_ANALOGPARAMETER2` in rtlwifi's reg.h): low byte D5 in all 13
  healthy dumps, 00 in all 7 wedged ones.
- 0x0E08 (`REG_TX_AGC_A_CCK1_MCS32`): byte 0 reads 2A in every healthy
  dump, 0B in Nov 25 and Nov 28, 09 in Nov 10; byte 2 (0x0E0A) reads 90
  against 80 and byte 3 (0x0E0B) 03 against 01 — these two have no
  names in either driver. Byte 1 is written by the driver for the
  channel and reads 28 in both groups.
- A third register separates the groups with two values each: 0x0484
  (`REG_INIDATA_RATE_SEL`), 10 or 12 in the wedged dumps, 13 or 53 in
  the healthy ones. For this chip the driver only sends the rate mask
  to the firmware; the firmware's rate adaptation programs this
  register (firmware.md). Whether the difference is state or status was
  not examined.
- 0x04E8 (no name) reads 00 or 01 in all healthy dumps and seven
  different values (32 to 88) in the seven wedged ones: it moves, so it
  is a counter or a status, not a fixed state.
- Nothing else separates the groups. The other 18 bytes on which no
  value is shared each take several values within one group; eight
  belong to the TSF timers (`REG_TSFTR`, `REG_TSFTR1`) and two to the
  RX error report (`REG_RXERR_RPT`, 0x0664).

The first two registers were left out on Nov 26 as "values the driver
itself writes per state". That was wrong. The driver writes both once,
in its PHY init table when it is loaded (`{0x884, 0x000004d5}`,
`{0xe08, 0x03902a2a}`, rtl8xxxu_core.c). Afterwards it only reads them,
changes one field and writes the word back: bit 10 of 0x0884 at each
channel configuration and bits 15–8 of 0x0E08 for the channel's power.
The capture shows that on the wire (`tools/cwtally.py`): while wedged
on Nov 29, all 6,886 writes to 0x0884 carried 0x00000400 and all 6,883
writes to 0x0E08 carried 0x0180280B; in the healthy captures of Nov
29–30 every write carried 0x000004D5 and 0x0390282A. In the file that
spans the Nov 29 reload the values switch between the last channel
write before the reload and the first one after the driver's init table
(about 1,300 control writes in ten seconds).

So in the wedge these registers no longer *read* what the driver wrote,
and an interface down/up does not change that (the Nov 29 `ip link`
attempt left the stick wedged). Two things are not known. First,
whether they hold other values or read back wrongly: every observation
goes through the same register read path, the driver's and that of
`tools/regread.py`, so a changed register and a faulty read cannot be
told apart. Second, what changes them, and when. It is not the driver.
The firmware does write baseband registers at run time: between 0x7C50
and 0x7D95 it passes the addresses 0x0878 (`REG_FPGA0_XA_RF_PARM`),
0x0C04 (`REG_OFDM0_TRX_PATH_ENABLE`), 0x0800 (`REG_FPGA0_RF_MODE`) and
0x0E70 (`REG_RX_WAIT_CCA`) — TX/RX path registers of the same two
blocks — to its ROM routines. But no such pair encodes 0x0884 or
0x0E08–0x0E0C, and the image holds no literal address for them; an
address computed or taken from a table, the unreadable boot ROM and the
hardware are not excluded. Whether they matter for the failure is not
known.

**The other values are not only read in wedges (three sessions).**

- *Nov 25, before the onset (n=1).* The six capture files saved at
  00:01 on Nov 26 are one continuous capture of 26,206 s (each file is
  the next rotation and starts 2.5–7.4 s after the previous one ends).
  The AP's deauthentication frame is in the third file at +3758.7 s —
  the last unicast frame before the wedge — which places the start of
  the capture at about 16:45. From the first write to these registers
  (about 16:48) until the onset at 20:47:47 — 3 h 59 min — the driver's
  read-backs
  showed 0x00000400 and 0x0180280B at all 1,376 writes to 0x0884 and
  all 1,377 to 0x0E08, while the stick was associated and lightly
  loaded: probe requests only in the five-minute background scans,
  141–185 unicast frames received per 15 min in the two older files and
  102–134 per 10 min in the third up to the onset. The watchdog's pings
  succeeded from 18:00:03 (the start of that evening's journal) to
  20:46:26. The session was at most 14.2 h old then: the journal shows
  a reload with the firmware loaded at 02:38:25 and ends at 03:01, so
  a later one is not excluded.
- *Nov 10, about 00:09 (n=1).* In a capture with data flowing — 1,846–1,863
  unicast frames received and about 900 frames handed to the stick in
  each of the six 30-s bins before the scan — the only writes to these
  registers (+205 to +210 s) carried 0x00000400 and 0x01802809, the
  Nov 10 value of byte 0. That session had had the Nov 7–9 zombie phase
  and data-path blips since the roam of Nov 9 17:33; six and a half
  hours later (06:53) the stick wedged for good. Its load time (Nov 6
  01:26 by the timeline above, about 95 h earlier) has no surviving
  log.
- *Nov 6, a recovery that worked (n=1).* In the capture of the Nov 6
  01:09 event — AP-P's beacons stopped, the stick roamed to AP-R1 and
  had a working link for 13 minutes — 0x0E08 read 0xB0BF2800 from the
  first write of the file on, with data flowing (about 730 unicast
  frames per 10 s), so for at least ten minutes before the beacons
  stopped. 0x0884 read 0x000004D5 up to the channel write at +669.8 s
  from the file's first stick event and 0x00BF4400 from the next one
  (+669.9 s), in the middle of one of the periodic background scans
  (eleven probe requests and channel writes in those ten seconds); the
  traffic collapsed in the following ten seconds (22 unicast frames)
  and the stick began scanning for another AP.

In every dump and capture from a session without a recorded fault —
all younger than 18.9 h; the oldest is the dump of Nov 30 10:20, taken
after a 68-minute disconnect and reconnect — both registers read the
driver's values, and so did the healthy captures of Nov 6 15:08 and
15:40–16:09 and Nov 10 17:50–18:02. A value other than the driver's
does not by itself stop traffic.

So the other values do not only occur in wedges. Observed (n=1): on
Nov 25 the driver's read-backs showed them for 3 h 59 min with a
working link before the wedge, in a session at most 14.2 h old. Today's
healthy session reads the driver's values at 18.9 h, so a fixed age of
the session does not explain them (n=2 sessions). Whether they precede
the fault as an early stage of it, react to something else, or are
unrelated to it is not known: in the two sessions with a reading before
the wedge, a wedge followed 4 h and 6.7 h later, and no session is
known in which they appeared and the stick then ran on without one.

**The host cannot see an unanswered frame on this chip.**
`rtl8xxxu_tx_complete` reports every completed transfer as acknowledged
(it sets `IEEE80211_TX_STAT_ACK` whenever the URB status is 0,
rtl8xxxu_core.c), and the 8192cu has no TX report. "Transmit, host
side, looked normal" therefore only means that the stick accepted the
frames.

**After most reloads the first authentication frame is not answered
either.** Of the 206 driver reloads with a firmware-load line in the
archived journals (2026-11-12 21:00 to 2026-11-25 03:00), all ended
with `authenticated` 4–24 s after the firmware load (median 8 s). In
9 reloads no retransmission was logged: `authenticated` followed the
`send auth (try 1/3)` lines within a second; the six reloads that
ended the beacon-loss episodes are among them. In the other 197 the
kernel logged `send auth (try 2/3)` 2–3 s after the first line, so the
first frame had not been answered, and `authenticated` followed 2–5 s
after the first line, after that retransmission and usually a new
request as well (for example Nov 14 10:08:53–55). The kernel logs two
`send auth (try 1/3)` lines whenever wpa_supplicant sends two requests,
as on Nov 29 15:24:36 and Nov 30 05:08:59, so which frame was answered
cannot be seen. An unanswered first frame is thus not unique to the
wedge; a link on which nothing is ever answered is.

**No spontaneous ping failure since the watchdog stopped reloading
(about 20 h so far).** In the journals of the reload era (2026-11-12
21:00 to 2026-11-25 02:39) the watchdog failed 1,246 times in 662
episodes of a median 2 runs, 284 of them starting between :00 and :09
past the hour and 258 between :30 and :39; whether that rhythm is the
Pi's own (a periodic job) or the router's was not checked. In the two
short episodes of Nov 12 that were read line by line (22:01, 22:31) no
disconnect or other line from the supplicant, the kernel or
NetworkManager appears, and one other line in all: a completed group
rekey at 22:00:43, 31 s before the first failed run. With the watchdog
log-only there was no failed run from 18:00:03 on Nov 25 to the onset
at 20:47:49 (2 h 47 min), none from the reload of Nov 29 15:24 to the
planned disconnect at 04:00:07 on Nov 30 (12 h 35 min; 51 failed runs
followed during the disconnect) and none from 05:09:46 on Nov 30 to
10:14. Why the reload era had these failures and the settled link has
none is open.

**Monitoring added.** `wifi-regwatch` (a transient unit on the Pi,
`tools/regwatch.py`, read-only) samples 0x0884, 0x0E08, 0x001D, 0x06B8,
TXPAUSE and RCR once a second and logs every change to
`/var/log/wifi-calmond/markers.log`, so that the next natural onset
shows whether and when these registers move relative to the link event.
In its first hour and forty minutes (09:16–10:56, 19.5 h after the
load) only RCR moved, at each 5-minute background scan. A second
transient timer, `wifi-regdump`, takes a full snapshot every 3 h from
12:27 on, so that a healthy dump of the same session exists from shortly
before any onset.

Tool notes:

- `tools/scanstats.py` and the tools built on it now find the stick by
  its protocol (vendor request 0x05 on the control endpoint) instead
  of USB address 013, so captures from before Nov 29 (address 004) can
  be read; the numbers for the Nov 29–30 captures are unchanged.
- `tools/regcmp.py` (dump comparison), `tools/cwtally.py` (what the
  driver wrote to a register, with its data), `tools/markertimeline.py`
  (runs of echoed values over time), `tools/exchange.py` (the unicast
  exchange around a time), `tools/watchdogstats.py` (ping-failure
  episodes), `tools/regwatch.py` (the watcher; 6 offline tests).

Evidence (local): `~/wedge-captures/20261130-agent-run/` with a
README.txt that lists every file and command.

## Dec 1: a wrong RF readback, written back by the driver — and a recovery without reload

Observed unless marked as hypothesis. Evidence and both reviews:
`~/wedge-captures/20261201-0107-wedge/` (README.txt is the index, with
the clock rule for the captures). Driver rtl8xxxu, loaded 2026-11-29
15:24:33; it was **not** reloaded during or after this event.

### Timeline

| time | what | source |
|------|------|--------|
| 21:30–00:00 | healthy. The driver reads and writes `RF6052_REG_MODE_AG` (RF 0x18) at every channel change by read-modify-write (`rtl8xxxu_gen1_config_channel`, rtl8xxxu_core.c:1303–1327), so each write carries the register's other bits: 1,620 writes, all with bits 12–19 = 0x00 except one at about 23:12 with bits 10–19 clear. *[Dec 1, daily run: that write came from a wrong read of 0x0820 (0x80390004 instead of 0x01000100), after which the driver read 0x08A0 and wrote what it found there; the time is 23:12 by the file's rotation time, not 23:10:45. ERRATA #16.]* | two capture files |
| 23:53:21 | during a background scan the driver's read of baseband register 0x0884 (`REG_FPGA0_ANALOG2`) returned 0x00000000; the driver wrote back 0x00000400 (read, OR bit 10, write: rtl8xxxu_core.c:1237–1239). 4,457 reads before it gave 0x000004D5 | capture; watcher log line 348 |
| 23:53 → 00:13:36 | link working: a ping request handed to the stick at 00:13:36.200 was answered within 1 ms; per-minute exchange counts steady | capture |
| 00:13:42.095 | during the five-minute scan the driver's read of the HSPI readback register 0x08B8 (last step of its read of RF 0x18) returned 0x01BF4000, where earlier readbacks have the form 0x001xxxxx with the RF value in bits 0–19. The driver wrote RF 0x18 = 0xF400B, 4 ms later 0xF440B, and its writes carried bits 16–19 = 0xF and bit 14 = 1 until 02:03 | capture, raw stamps 286401189, 286405375, 286408647 |
| 00:13:58.45–.46 | seven unicast frames of 42 bytes received within 6 ms (possibly retransmissions of one frame; the capture holds no frame content); the kernel logs a deauthentication, reason 4, at 00:13:58 | capture; journal |
| 00:13:58.46 → 02:03:26.9 | no unicast frame received; broadcast and multicast reception continued; every authentication request unanswered | three capture files |
| 00:27, 01:16 | snapshots of the wedged stick: 0x0884 = 0x00000400, 0x0840 (last LSSI word) = 0x018F4401, RF 0x18 = 0xF440B | dumps |
| 02:01:21 | 0x0884 ← 0x000004D5: nine authentication rounds until 02:03:15 unanswered | journal |
| 02:03:23.28 | RF 0x18 ← 0x00401 (bits 12–19 cleared) | write log |
| 02:03:26.9, 02:03:27 | probe responses received (the first unicast frames for 1 h 49 min); authenticated and associated | capture; journal |

### Experiments on the healthy stick (pings through wlan0 every 2 s)

| time | RF 0x18 written | pings | the AP | after clearing bits 12–19 |
|------|-----------------|-------|--------|---------------------------|
| 02:09:48 | 0xF440B | 11 of 11 fail | deauthenticates, reason 4, after 20 s; four authentication rounds unanswered | four more fail, then 52 of 52 answered (authenticated 02:10:42) |
| 02:16:03, 30 s | 0xC040B (bits 18–19 only) | 16 of 16 answered | — | — |
| 02:18:59, 30 s | 0x3440B (bits 14, 16, 17) | 8 of 8 fail | nothing in 30 s | first ping answered |
| 02:47:48, with 0x0884 = 0x00000400 | 0xF440B; same value written again at 02:48:19 (sham) | 13 of 13 fail | deauthenticates, reason 4, after 49 s | write 130 ms after the deauthentication, authentication request 142 ms after the write, authenticated within a millisecond; 59 of 59 answered in 120 s |

0x0884 = 0x00000400 alone: four of four pings answered in 6 s (02:47:42).

### What holds (both reviews)

- In the Dec 1 wedge, bits 14, 16 and 17 of `RF6052_REG_MODE_AG` were
  set, the result of a wrong readback in the driver's read-modify-write.
- Values with bits 14, 16 and 17 set made every transmission of the
  healthy stick go unanswered within seconds (three tests of 30–49 s);
  bits 18–19 alone did not (one test).
- Clearing bits 12–19 restored the link without a reload: once on the
  naturally wedged stick (after 0x0884 had been restored without effect)
  and in every provoked test — n=3 on one stick in one evening. A write
  that changed nothing did not.
- The driver writes these bits itself only at load (`{0x18, 0x0000f401}`,
  rtl8xxxu_8192c.c:157; after the reload of Nov 29 the first channel
  change 1.1 s later already wrote 0x01807401) and in LC calibration
  (bit 15, rtl8xxxu_core.c:3537–3539). `rtl8xxxu_track_cfo` and
  `fops->set_crystal_cap` do not run for this chip.
- The Nov 28 wedge carried the same value: 945 driver writes 0x018F4401
  in the capture of Nov 29, register 0x0840 = 0x018F4401 in its dump,
  RF 0x18 = 0xF4401 in its RF read. The Nov 10 and Nov 25 wedges did not
  (0x01800401 and 0x01807401; Nov 25 RF 0x18 = 0x0740B). **This does
  not cover at least two of the four wedges.**

### Hypothesis, and what is not shown

- *Hypothesis:* bits 14, 16 and 17 of this register stop the AP from
  receiving the stick's frames. The capture cannot tell whether answers
  were sent and not received; with the receive filter opened to all
  unicast, no OFDM frame of another station was received, so a frequency
  offset could not be measured. The kernel sources name only the channel
  and bandwidth bits of this register for this chip.
- What produces a wrong readback is unknown. *[Retracted in its numbers,
  ERRATA #16: "in all three wrong reads … the H2C code ran inside the same
  channel-switch sequence, in about 5 % of switches (75 of 1,560)". The
  recount of the daily run: of 16,388 mailbox reads in that night, 24 were
  adjacent to a channel change; the night holds four wrong reads, each with
  a mailbox read adjacent. Dec 1, daily run section.]* Not known either is
  why bits 12–14 of the register read 7 after the reloads of Nov 26 and
  Nov 29; *[Dec 1, daily run: that they read 0 from Nov 29 21:17 on was a
  wrong read of 0x0820 at 21:15:48 that made the driver clear them (n=1).]*
- Not tested: bits 16 and 17 singly, or bit 14 with one of them; whether
  a provoked state persists (held 30–49 s; the natural one lasted
  1 h 49 min); other sticks and other uptimes.

### What this changes for 0x0884 and 0x0E08 (Nov 30 section)

- 0x0884 = 0x00000400 is the driver's own write after a read that
  returned zero (observed once, 20 min 37 s before the onset, the link
  working throughout). It is not a marker of the fault.
- 0x0E08 read the driver's value (0x0390282A) throughout the Dec 1
  wedge, so its changed bytes of Nov 10, 25 and 28 are not needed for a
  wedge.

## Dec 1, daily run: the driver reads registers wrong

Observed unless marked as hypothesis. Three independent reviews
(`out/review-1.md` to `review-3.md` in the capture directory). Evidence:
`~/wedge-captures/20261201-0830-daily/` (README.txt is the index; the raw
lines around each event are in `out/six-events-raw.txt`). No register was
written in that run; the driver is still the one loaded 2026-11-29 15:24:33.

*[Dec 2: of what is open below, the "Dec 2, daily run" section that
follows gives the host's buffer content as a strongly supported
hypothesis; the channel grouping does not hold (ERRATA #18); the
`40 bf` bytes are the USB checksum of the mailbox packet (ERRATA #21);
0x0884 and 0x0E08 change because the driver writes them back after a
lost read (ERRATA #20).]*

### Six wrong reads by the driver

The driver's read of a baseband register came back with other data than the
register held, inside `rtl8xxxu_config()` (a channel change of a scan), and
the driver acted on the wrong data. One occurrence each; the register's
names are those of `rtl8xxxu_regs.h`. Events 2–6 lie in one driver session
(the one loaded 2026-11-29 15:24:33), event 1 in another. In 2, 3, 4 and
6 the link was working before the read and went on working (for 3 and 4
the health log shows 8.6–9.6 beacons/s in every sample from 23:00 on
Nov 30 to 00:12:28, and 0.0 at 00:15:28). 5 is the moment the wedge began.
1 fell 0.35–0.37 s after the AP's data and beacon frames had stopped —
the start of the Nov 6 outage (timeline: environment-side) — in the
return from the dwell on channel 11 of a scheduled scan. That stop is not
a precursor: the same stream stops in every dwell of that scan; what
differs afterwards is only that it never came back (review 3; n=1).

| # | when | read | returned | the register held | the driver's H2C mailbox code (a 1-byte read of `REG_HMTFR`, from a work item in another thread) |
|---|------|------|----------|-------------------|------------------|
| 1 | Nov 6 | 0x0884 | 0x00BF4000 | 0x000004D5 | its read ended 90 µs before the wrong read |
| 2 | Nov 29 21:15 | 0x0820 | 0x80390004 | 0x01000100 | its next read came 4.20 ms after the wrong read completed |
| 3 | Nov 30 23:12 | 0x0820 | 0x80390004 | 0x01000100 | 140 µs before (it returned 0x04) |
| 4 | Nov 30 23:53 | 0x0884 | 0x00000000 | 0x000004D5 | 342 µs before |
| 5 | Dec 1 00:13:42 | 0x08B8 | 0x01BF4000 | 0x0010040B | 88 µs before: the start of the wedge |
| 6 | Dec 1 08:35 | 0x0820 | 0x80390004 | 0x01000100 | its next read came 428 µs after the wrong read completed |

What the driver did with them: a wrong 0x0820 without the PI bit made it
read 0x08A0 (`REG_FPGA0_XA_LSSI_READBACK`) instead of 0x08B8 and write RF
0x18 with bits 10–19 clear; about 4 ms later it set the bandwidth bit
again. Event 5 put 0xF400B into RF 0x18 (Dec 1 section). Event 1 made
0x0884 = 0x00BF4400.

- Event 2 is why RF 0x18 read 0x0740B at 18:17 and 0x0040B at 21:17 on
  Nov 29 (observed, n=1): a wrong read that happened to be harmless cleared
  bits 12–14, without a reload. *[Dec 16: that the read caused it is
  inferred (ERRATA #23): the capture of the read shows the driver
  reading 0x08A0 and writing RF 0x18 with bits 12–19 clear right after
  it, and the three-hourly readbacks go from 0740B to 0040B between
  18:17 and 21:17. Dec 16 section; review 3.]*
- A seventh case (Dec 1 07:13: in the channel change that sets channel 1
  at the start of a scan, the readback of RF 0x18 appeared to show
  channel 1 before the driver wrote it) is **not counted**. Review 3:
  cannot tell. The capture lines of that change are incomplete — one
  write to 0x0840 instead of two, the second read-modify-write missing —
  and lost lines produce exactly this picture.

### What holds (reviews 1–3)

- The six are not capture artefacts: in each the driver's next step shows
  it got the value usbmon logged.
- In all six something delayed the driver's sequence right before the
  wrong read. In 1, 3, 4, 5 the mailbox read of the rate-adaptation work
  item (`rtl8xxxu_gen1_h2c_cmd`, rtl8xxxu_core.c:952–999) came between the
  driver's transfers; in 6 the driver paused 3.49 ms between the last
  0x0824 write and the 0x0820 read (about 0.25 ms normally); in 2 that gap
  was 379 µs.
- Where in a scan they fell (review 3). A scan makes, for each of the 13
  channels, a change to the channel and, 84–115 ms later, the change back
  to the home channel; once per scan the channel is the home channel
  itself. One change is one `rtl8xxxu_config()` call, with two writes to
  0x0840 (two read-modify-writes of RF 0x18). In five files with the
  link working (1,888 changes) the home channel's own pass is 140 changes
  (7.4 %). Events 2 and 3 fell in the return of that pass, 4 and 5 in its
  dwell, 1 in the return from the dwell on channel 11 (the home channel
  was 6 then), 6 in the return from the dwell on channel 12: all six
  while the scan was on channel 11 or 12.
- One night (Nov 30 21:30 – Dec 1 08:48, ten files): 16,388 mailbox
  reads; 24 lay within 2 ms after a transfer of a channel change (21
  inside the call, 3 at its end). Three of the 21 inside were followed by
  a wrong read (3, 4, 5). The night's other 11,217 channel changes contain
  one (6, with the mailbox read after it). n = 3; the capture loses lines,
  which could hide mailbox reads and wrong reads alike.
- The wrong values, as a description: in 2, 3 and 6 the data of the
  preceding write to 0x0824, which is also what 0x0824 held; in 4 zero, as
  the transfers before it; in 1 and 5 the byte the mailbox read returned
  (0x00), then 0x40, 0xBF, then one older byte.
- Repetition from user space of the bus pattern (`tools/readprobe.c`): a
  1-byte read of `REG_HMTFR`, a pause, a 4-byte read of 0x0884, 0x0820 or
  0x0824, submitted queued behind the first, right after its completion, or
  150–500 µs after its submission; with a 1-byte read of 0x0522 or nothing
  as the control. 54 variants, 54,000 pairs, 0 wrong; in the capture 6,815
  of 7,786 visible pairs lie in the driver's range (the second read
  submitted under 400 µs after the first one's completion). So the
  requests, their order and their gaps on the bus are not enough to
  produce a wrong read. Not tested by it: how the kernel driver handles
  its buffer (usbfs uses its own kernel buffer; no second thread takes the
  driver's mutex) and anything that only happens during a channel change.

### Hypotheses, and what would decide (not shown)

- *(a) The stick answered with stale data of its register bus* — for
  instance its firmware using the baseband bus at the same moment. The
  slow transfers before 2 and 6 would be a busy
  register interface.
- *(b) The host returned the content of the driver's register buffer from
  before the read.* rtl8xxxu keeps one 4-byte union for all register
  transfers, `priv->usb_buf` behind `usb_buf_mutex` (rtl8xxxu.h:1889–1894),
  and `rtl8xxxu_read32` returns the buffer without looking at what the
  transfer returned (rtl8xxxu_core.c:669–674). In the kernel's build for
  this Pi the two lie 12 bytes apart (offsets 436 and 424), in one 32-byte
  cache line if the structure starts on a line; the host (BCM2835) has no
  coherent DMA. This fits 2, 3, 4 and 6, and only bytes 0 and 3 of 1 and
  5.
- The bytes 0x40 0xBF of 1 and 5 have no source in either. That the stick
  returned the whole word at 0x01CC is contradicted by the dumps (a 4-byte
  read of 0x01CC gives 0x00000000).
- usbmon cannot tell (a) from (b): it reads the same buffer through the CPU
  that the driver does.
- Deciding controls: for (b), a driver build whose register transfers use
  a separate, cache-line-aligned buffer, logging the transfer length and
  when the channel-change thread is delayed or the mutex is contended,
  run for at least as many channel changes as produced the six events
  (six in about 16 h of captured time with the link working — roughly
  9 h in the ten files of Nov 30 21:30 – Dec 1 08:48, 7 h on Nov 29
  after the reload, under 1 h on Nov 6 — four of them in one night); or
  the same stick on a host with coherent DMA. For (a), the
  user-space probe timed to the driver's channel changes — which may
  provoke a wrong read in the driver, so only in a run that can repair a
  wedge.

*[Dec 2: the control of (b) was run (section "Dec 2, daily run"): the
build with the buffer aligned away from the mutex read wrong 0 times in
38,508 config() groups under a scan load, against 8 in 21,380 on the
unmodified driver, with threads queuing on the mutex as often. The
offsets 424 and 436 above are those of another kernel header (running
module: 404 and 392; ERRATA #19); the bytes `40 bf` have a source, the
USB checksum of the mailbox packet (ERRATA #21). (a) is not excluded
for single events.]*

### Exposure: mailbox reads inside channel changes, by the channel the scan was on (not reviewed)

*[Dec 2: the grouping does not hold — ERRATA #18; what follows is kept
as the record of that day.]*

I first took "four of the seven reads in the home channel's pass" for a
finding (about 0.09 % under an even spread). Review 3 rejected that
test: the mailbox code runs every 2.07 s, about five scan slots, so its
checks sit on every fifth slot, and the test ignored which changes had a
check at all. The control the reviewer named was then run
(`scripts/changetypes.py`, `out/changetypes*.txt` in the capture
directory). Mailbox reads inside a `rtl8xxxu_config()` call, by the
channel the scan was on at that moment, and the wrong reads after them:

| channel the scan was on | 1 | 4 | 5 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|
| mailbox reads inside a change (six files of Nov 29 – Dec 1; none in the other slots) | 2 | 1 | 2 | 3 | 5 | 2 | 3 |
| followed by a wrong read | 0 | 0 | 0 | 0 | 4 (events 2–5) | 1 (event 6) | 0 |
| Nov 6, home channel 6 (one file; 3 more in slots 7 and 8, 0 wrong) | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| followed by a wrong read | 0 | 0 | 0 | 0 | 1 (event 1) | 0 | 0 |

*Hypothesis (unreviewed; n = 5; the groups were chosen after the events
were seen; three of the events lie within one hour):* a wrong read needs
the mailbox read inside the call *and* the scan being on channel 11 or
12. Wrong if wrong reads keep appearing in the other slots as the table
grows, or if slots 11 and 12 with a mailbox read inside stay clean.
Next: the same table over every healthy capture, then a review.

### Capture artefacts that look like wrong reads

- usbmon drops events (its counter: 1,342,600 of 369,766,948 since Nov 13,
  about 0.36 %). When the callback line of a read and the lines after it
  are lost, the read appears to take 5–20 ms and to return another
  register's value (three cases: Nov 29 15:10 and 15:22, Dec 1 01:09).
  `tools/readbacks.py` does not judge transfers longer than 2 ms.
- When the write lines of one dwell are lost, the next readback of RF 0x18
  shows that dwell's channel: so in two of three such events in the healthy
  morning of Dec 1 (the third is the seventh case, which cannot be told
  from lost lines either). The 34 of the wedged
  hours were not checked one by one.

## Dec 2, daily run: the register buffer and its mutex share a cache line

Observed unless marked *inferred* or *hypothesis*. Evidence:
`~/wedge-captures/20261202-0830-daily/` (README.txt is the index). Three
independent reviews are kept there (`out/review-1.md`, `out/review-2.md`,
`out/review-3.md`). **Verdict of the third review (18:37): what follows
is a strongly supported hypothesis, not the cause.** Supported: the
driver's register buffer shares a cache line with its mutex, and a
write into that line during a DMA read can make the driver read the
buffer's old content. Inferred: that the writing thread is one queuing
itself on the mutex. Open at 18:37: one differing read (0x0800,
16:04), and the queuing not traced under the control build. Both were
settled after the review, unreviewed: the 0x0800 read is a capture
artefact, and under the control build threads queue as often and no
read goes wrong (below). Seen with a trace once: the wedge of 16:25.

Driver rtl8xxxu as loaded 2026-11-29 15:24:33 until 2026-12-02
11:49:01; then a build with one change (below) from 11:49:01, the
unmodified module again from 15:46:23, and the control build again from
17:14:40 until the Dec 17 stock session.

### Seventeen wrong reads, their order and their word

*[Dec 16: three more were found in the archives of Nov 25 and Nov 30 by
counting every archived capture with the tool (Dec 16 section); the list
below is that of Dec 2.]*
`tools/readbacks.py` counts a differing read of the driver inside a
channel change only when the driver's next step shows that it used the
value: the write to the same register carries it, or the driver takes
the other readback path after a wrong 0x0820. When usbmon loses a
callback line, the submit is paired with a later callback of the same
URB address and the read seems to return a later transfer's data; such
reads are printed as notes. The per-event table is made by
`tools/events.py` (`out/events-all.txt`, `out/events-phaseA2.txt`).

| # | when | read | returned | order with the rate-adaptation work item's mailbox code | the word is |
|---|------|------|----------|----------------------|-------------|
| 1 | Nov 6 | 0x0884 | 0x00BF4000 | bracketed: mailbox read 90 µs before, its write 420 µs after | (b) |
| 2 | Nov 29 21:15 | 0x0820 | 0x80390004 | mailbox read 4.2 ms after | (a) the write to 0x0824 |
| 3 | Nov 30 23:12 | 0x0820 | 0x80390004 | bracketed: 140 µs before, write 4.0 ms after | (a) |
| 4 | Nov 30 23:53 | 0x0884 | 0x00000000 | bracketed: 342 µs before, write 419 µs after | (a) the write to 0x0900 |
| 5 | Dec 1 00:13:42 | 0x08B8 | 0x01BF4000 | bracketed: 88 µs before, write 90 µs after | (b) |
| 6 | Dec 1 08:35 | 0x0820 | 0x80390004 | followed: mailbox read 428 µs after | (a) |
| 7 | Dec 1 19:41 | 0x0884 | 0x00000000 | followed: 407 µs after | (a) |
| 8 | Dec 2 01:26 | 0x0820 | 0x80390004 | followed: 667 µs after | (a) |
| 9 | Dec 2 11:15 | 0x0820 | 0x80BF4000 | bracketed: 103 µs before, write 397 µs after | (b) |
| 10 | Dec 2 11:20 | 0x0E08 | 0x01800406 | followed: 807 µs after | (a) the previous channel change's last write to 0x0840 |
| 11 | Dec 2 11:28 | 0x0820 | 0x80390004 | followed: 435 µs after | (a) |
| 12 | Dec 2 11:29 | 0x0E08 | 0x01800407 | followed: 903 µs after | (a) |
| 13 | Dec 2 11:31 | 0x0824 | 0x000004D5 | bracketed: 423 µs before, write 95 µs after | (a) the write to 0x0884 |
| 14 | Dec 2 16:03 | 0x0E08 | 0x01807406 | followed: mailbox read 714 µs after | (a) the write to 0x0840 |
| 15 | Dec 2 16:15 | 0x086C | 0x28BF4000 | bracketed: 144 µs before, write 1251 µs after | (b) |
| 16 | Dec 2 16:25 | 0x08B8 | 0x01BF4000 | mailbox read 100 µs before; the line of the write is lost | (b) |
| 17 | Dec 2 17:05 | 0x086C | 0x28BF4000 | mailbox read 1526 µs before, write 1746 µs after | (b) |

The mailbox code is the work item's H2C command
(`rtl8xxxu_gen1_h2c_cmd`, rtl8xxxu_core.c:952-999): a 1-byte read of
`REG_HMTFR` (0x01CC) and then a write to a HMBOX register, each under
the register mutex. *Bracketed*: the mailbox read completed within 1 ms
before the wrong read was submitted and the mailbox write came after
it. *Followed*: the next mailbox read was submitted within 1 ms after
the wrong read.

The wrong word is what the driver's register buffer held before the
read: *(a)* the payload of the driver's last 4-byte transfer, or *(b),
when a 1-byte mailbox read came directly before:* that byte, the two
bytes of the USB CRC16 of that packet (low byte first) and byte 3 of
(a). CRC-16/USB of the single data byte 0x00 is 0xBF40, on the wire
`40 bf`: the bytes that "had no source in either hypothesis" on Dec 1.
That they are in memory means the DMA of a 1-byte packet writes three
bytes (inferred): the data byte and the CRC field that follows it in
the packet. Over the 17 events: bracketed 7, followed 7, alone 3
(event 2 at 4.2 ms, event 17 bracketed at a 2 ms limit, event 16 with
the write's line lost); the word equals (a) 11 times, (b) 6 times,
neither 0.

Order over every capture with the link working on the unmodified
driver, events 1-13 (`tools/contend.py`, `out/contend.txt`; 24 files,
Nov 29 to Dec 2, the scan-load hours included, the wedged hour
excluded): 411,221 register reads inside channel changes; 12 of the 13
events are in them.

| limit for the mailbox read | class | reads | wrong reads |
|---|---|---|---|
| 1 ms before / 1 ms after | bracketed | 136 | 5 |
| | followed | 206 | 6 |
| | both | 1 | 0 |
| | neither | 410,880 | 1 (event 2, 4.2 ms) |
| 1 ms before / 5 ms after | bracketed | 136 | 5 |
| | followed | 861 | 7 |
| | neither | 410,225 | 0 |

If wrong reads fell independently of that order, the chance that all 12
fell among the 996 reads of that order (5 ms limit) is (996/411221)^12 =
4e-32; the second review's estimate for the test as it was really done
(the classes were chosen after events 1-8 were known) is about 4e-5.
Events 9-13 were found after the classes were defined: 5 of 5 fell in
them; of events 14-17, 15 is bracketed, 14 followed, 17 bracketed only
at 2 ms, 16 half documented. The classes count reads that stand in that
order, not threads that waited; which waits matter is the subject of
the next two sections.

*Not a wrong read:* at 16:04:41 (unmodified module) and 18:59:02
(control build) a read of 0x0800 (`REG_FPGA0_RF_MODE`) seemed to return
another register's value after a flight of 1.2-1.7 ms (0x000004D5, then
0x80390004). It is the capture: usbmon lost the callback line of the
first read of a channel change and the next callback it recorded, that
of the read of 0x0884 four transfers later, was paired with that submit
(`out/timeline-0800-1604.txt`, raw stamps 384809296-384820172; on the
control build 2659970605-2659977034). `tools/readbacks.py` applies its
rule outside config() as well since the evening (49 tests); both are
notes now. The second review had also remarked that the mailboxes' 0x04
and 0x05 in events 3 and 8 are ordinary busy values; only the 0xD5 of
event 13 shows a lost mailbox read there. Two more EVENT lines of the
hour on the unmodified module are consequences, not new reads: the
readback after the corrupted write, and one whose expectation the tool
had lost.

### Where the word comes from (read from the running system)

1. **The driver keeps one buffer for all register transfers and returns
   it without looking at the transfer's result.** `priv->usb_buf` behind
   `priv->usb_buf_mutex` (rtl8xxxu.h:1883-1888 of the kernel.org v6.18.50
   file), passed straight to `usb_control_msg`; `rtl8xxxu_read32` returns
   the buffer whatever the transfer returned (rtl8xxxu_core.c). In the
   loaded module (`out/kfun/rtl8xxxu-running-module-accessors.txt`) all
   six accessors take the mutex at priv+392 and use the buffer at
   priv+404; that code was read as it ran, through the page tables, with
   the unmodified module at 15:46:41 and with the control build at
   15:44:07 and 17:15:48 (`out/restore-stock-and-livecode.txt`,
   `out/livecode-patched.txt`, `out/livecode-patched-1715.txt`).
2. **The buffer and the mutex share a 32-byte cache line.** The kernel is
   built for one processor without mutex debugging, so `struct mutex` is
   12 bytes (`driver-build/kernel-headers/mutex_types.h`,
   `spinlock_types_up.h`; `ARM_L1_CACHE_SHIFT=5`): the owner at +392, the
   wait list at +396..+403, the buffer at +404..+407: one line,
   +384..+415. The live address of the mutex in the session of the
   afternoon ends, like offset 392, on 8 modulo 32 (review 3).
   mac80211 puts the private structure at wiphy + 5504 and the wiphy at
   +544 of one kmalloc-8192 block (`out/kfun/priv-allocation-evidence.txt`).
3. **The kernel's cache routine for DMA cleans before it invalidates.**
   `v6_dma_inv_range` of the running kernel (`out/kfun/c0027804-...asm`),
   for a start that is not on a line boundary, cleans that line, and for
   an end that is not, cleans and invalidates it. For a 1-byte or 4-byte
   buffer inside one line the routine is: write the line back if it is
   dirty, then invalidate it. It runs when a DMA read is mapped and again
   when it is unmapped.
4. **The USB host controller moves data by DMA, into the URB's own
   buffer.** In 5 s: 0 calls of the slave-mode write routine against 161
   URBs enqueued (`out/hcdprof.txt`); 122 URBs mapped for DMA and 122
   unmapped by usbcore, 122 enqueued by dwc_otg, 169 cache syncs for the
   device and 169 for the CPU (`out/hcdprof2.txt`). The controller code
   hands the URB's buffer pointer through to the channel and writes it
   into the DMA address register (`out/kfun/c07e7ec4-...`,
   `c07e7968-...`, `c07d0998-...`).
5. **A thread that takes, waits for or gives back the mutex writes into
   that line.** The fast paths write `owner`; a waiting thread is queued
   by `__mutex_add_waiter`, which writes the wait list at lock+4 and lock+8
   and, for the first waiter, the flag in `owner`
   (`out/kfun/c008f4d8-...asm`, `c0aadd70-...asm`, `c0aae72c-...asm`,
   `c0aacd5c-...asm`).
6. **Where usbmon's lines fall.** In `usb_hcd_submit_urb` of the running
   kernel usbmon's hook runs first (through `mon_ops`, at c07b8134), then
   a `cond_resched`, a `kmalloc`, and only then
   `usb_hcd_map_urb_for_dma` (c07b8334). At giveback the unmap comes
   first, then usbmon's copy of the buffer, then the driver's completion
   (`out/kfun/c07b80b4-usb_hcd_submit_urb.asm`,
   `c07b6bd0-__usb_hcd_giveback_urb.asm`). So a submit line is older
   than the mapping, and the data on a callback line is what the buffer
   held after the unmapping.
7. *Hypothesis (inferred from 1-6, tested below):* the scan thread holds
   the mutex during each register transfer of a channel change. While a
   register **read** of it is in flight another thread wants the mutex,
   touches the line, and the line in the cache holds the buffer's old
   content when it is written back at the unmapping, over the register's
   answer. A register **write** cannot be lost this way: its data is
   cleaned to memory when it is mapped.

### The control experiment: unmodified, changed, unmodified again

To raise the number of channel changes, NetworkManager was asked for a
scan every 5 s (transient units `wedge-scanload*`): about 14,000
channel changes per hour against 300-740 naturally. The control build
is the kernel.org v6.18.50 rtl8xxxu with one change in rtl8xxxu.h:
`} usb_buf ____cacheline_aligned;`, which moves the buffer to +416, a
different line from the mutex. The following union can still share the
buffer’s line (the members after it move by 12 bytes and the structure grows
from 1660 to 1696 bytes, so the change is not single-variable; the
second review noted it). That the running code is the one file or the
other was read from the running system (item 1).

| phase | module | driver loaded | scan load | channel changes (readbacks.py / by reads of 0x0800) | wrong reads counted | wedge |
|---|---|---|---|---|---|---|
| A | unmodified | Nov 29 15:24 | 11:04:57-11:35:54 | 8,273 / 4,528 | 5 (events 9-13) | 11:31:40 (0x0824) |
| B | control build | 11:49:01 | 11:50:02-14:50:05 | 38,508 / 36,119 | 0 | none |
| A2 | unmodified | 15:46:23 | 15:48:25-16:48:42 | 13,107 / 9,008 | 3 (events 14-16) | 16:25:20 (RF 0x18) |

The two counters differ (usbmon loses lines, unevenly between files:
the first file of phase A lost many), so each column is compared with
itself. `out/callcounts.txt` has the second counter and its command;
the first is the "config() calls" line of `out/readbacks-phase*.txt` and
`out/readbacks-phaseA2-loadhour.txt`. Phase B's one EVENT is the first
readback after the reload; 13 differing reads are unconfirmed notes,
each with the rest of its channel change missing from the capture.
Event 17 fell at 17:05, in a 5-minute load of the unmodified module
after its hour.

Pooled, the two loads of the unmodified module hold 8 wrong reads and 2
wedges across 91 min 14 s of scan windows (Dec 23 correction, ERRATA 29).
The first control window had zero counted wrong reads in 180 min 3 s. At the pooled rate 14.4 (21.4 by the second counter)
wrong reads were expected in the control build's load: Poisson, chance
of 0 = 5.6e-7 (5e-10). The driver session was 68 h old at the first
wrong read of phase A and 17 min old at that of phase A2: the age of the
session does not separate the outcomes, the module file does. Limits
(review 3): phase B ran at another time of day, and the count assumes
independent wrong reads.

**The same waiter trace under the control build** (18:46-19:31, 45 min
of load; 13,980 channel changes in 17:15-19:33, 0 wrong reads;
`out/waitevents-B2.txt`, `out/mailboxcheck-B2.txt`, done after the
third review): the register mutex has the same address as in the
afternoon. Of 134,082 register reads, 11 had a thread queued on it
during the flight (at +106 to +245 µs of flights of 190-370 µs): 0
wrong. Of 1,293 mailbox reads, 35 had a thread queued during the
flight: all returned 0x00. On the unmodified module the same kinds of
wait stood in 3 wrong of 14 and 7 of 25. So threads queue on the mutex
as often with the control build, and nothing is lost there. The control
build has 0 wrong reads in 225 load-minutes in all: 45,125 channel
changes by the second counter (9,006 of them in this second load).

### Threads that waited (the step the second review asked for)

A kprobe on the kernel's `__mutex_add_waiter` recorded every thread
that queued itself on a mutex, with the address of the mutex and the
name of the thread (`tools/waitertrace.sh`; kprobes on the rtl8xxxu
module itself arm but never fire on this kernel). It ran from 15:47:44,
on the unmodified module, with tracing off 15:52:19-15:54:06 by a
mistake of the run; the buffer was copied away at 16:32:37
(`phaseA2/waitertrace/pre-functrace-163237.txt`, 488 events).

- **Which mutex is the register mutex** (observed): in a buffer that
  also held the function tracer's entry events for 25 rtl8xxxu
  functions, a worker that had just entered `rtl8xxxu_read8` from
  `rtl8xxxu_gen1_h2c_cmd` (the mailbox read) queued itself on one
  address 11 µs later, and a worker that had entered `rtl8xxxu_read32`
  queued itself on the same address 9 µs later; in a second window all
  6 events on that address come from `rtl8xxxu_read8` or `write32`
  (`out/funcevents-165847.txt`, `out/funcevents-171037.txt`). The
  channel changes run on unbound workers (`kworker/u4:*`), the mailbox
  code on per-CPU ones (`kworker/0:*`).
- **Register reads of the scan thread, 15:47:44-16:32:37**
  (`tools/waitevents.py`, `out/waitevents-A2.txt`):

| 112,863 reads | wrong | correct |
|---|---|---|
| a thread queued on the register mutex between the submit and the callback line: 14 | 3 (events 14, 15, 16) | 11 |
| no thread did: 112,849 | 0 (one is the readback after the corrupted write) | 112,848 |

- **The wedge read itself** (`tools/timeline.py`,
  `out/timeline-wedge08b8.txt`, 16:25:20): mailbox read of the watchdog
  submitted 295 µs and completed 100 µs before the read's submit; the
  scan worker queued itself on the mutex 351 µs before the submit and
  got it; it submitted the read of 0x08B8; 98 µs into the 208-µs flight
  the watchdog worker queued itself on the mutex (it wanted it for the
  mailbox write); the read came back with the buffer's content from the
  mailbox read; 77 µs later the driver wrote RF 0x18 = 0xF4001.
- **The mirror image, the watchdog's mailbox reads**
  (`tools/mailboxcheck.py`, `out/mailboxcheck-A2.txt`): of 1,048, the
  25 with a scan worker queued during the flight returned the first
  byte of the previous payload 7 times (0x2A once, which the register
  cannot hold, 0x04 three times, 0x06, 0x09, 0x0B); the 1,023 without
  returned it twice (0x2A and 0x04, with a scan worker queuing 8 and
  15 µs *after* the callback line) and 0x00 1,021 times.

  What this shows and what it does not (review 3): the counts are an
  observed association, 3 of 14 against 0 of 112,849 and 7 of 25
  against 2 of 1,023. *When* a waiter does harm is not resolved. The
  trace's clock was measured against the capture's clock to ±17 µs at
  four points (16:18:25 to 17:11:02) and drifts 33 ppm; before 16:18:25
  it is extrapolated, and two of the three wrong reads and 22 of the 25
  mailbox reads lie there. Inside the measured part an independent
  check (`tools/alignscan2.py`) puts the best shift at +40 to +220 µs,
  not at 0. The waiter times after the submit line: wrong +93, +98, +268
  µs; correct +4 to +18 µs and +141 to +365 µs; on the mailbox reads it
  is the other way round (stale at +102 to +209 µs, correct at +7 to +95
  µs). There is no measurement of when the DMA data reaches memory, and
  the probe marks the queuing, not the first touch of the line. The
  idea that a waiter is harmless before the mapping's invalidation or
  after the data has arrived is a hypothesis that the data neither
  support nor contradict (review 3: cannot tell).

### Two kinds of wedge, and the repairs

A lost read is written back by the driver. Two registers it reads
back matter; a third is harmless:

- **`RF6052_REG_MODE_AG` (RF 0x18):** a lost read of its readback
  register 0x08B8 returns word form (b), and the driver writes bits 14
  and 16-19 into the RF register: events 5 (Dec 1) and 16 (Dec 2; the
  register then read 0xF4401 after the second read-modify-write), and,
  by its value, the Nov 28 wedge (0xF4401). Transmissions
  stop being answered; writing bits 12-19 back to zero restores the
  link: Dec 1 02:03 (n=1 then) and Dec 2 16:51:36 (0xF4401 → 0x00401;
  authenticated one second later, after 29 activation attempts of
  16:26-16:48 with every authentication unanswered while the scans
  still listed the AP). n=2, one stick. From 16:25:21 on every RF
  write of the driver carried the wrong bits (the read-modify-write
  keeps them), so a reload or the write was needed.
- **`REG_FPGA0_XA_HSSI_PARM2` (0x0824)**: the parameter register of
  the serial interface to the RF, which every RF register write and
  read goes through. A lost read of 0x0824 gives word form (a) (event
  13: the payload of the 0x0884 write before it) or (b) (Nov 25), and
  the driver writes the register from it. Observed on Dec 2 (n=1): at
  11:31:40 the driver wrote 0x0824 = 0x800004D5 (healthy: 0x80390004).
  11 s later the first beacon loss, 14 s later the supplicant dropped
  the AP, tried the mesh repeater and the AP (nine authentication
  attempts, none answered), and from then on the stick found no
  network: a reconnect attempt at 11:37 ended with "network could not be
  found" after 25 s of scanning, with RF 0x18 clean (0x00401). After
  `0x0824 = 0x80390004` was written with the logged tool at 11:39:17,
  authentication was answered on the first attempt at 11:39:20; pings
  and smartlights were fine at 11:39:35
  (`out/exp-reconnect-1.txt`, `out/repair-0824.txt`,
  `out/wedge0824-archive/`).
- **Harmless by themselves:** 0x0884 = 0x00000400 and 0x0E08 =
  0x018028xx, read in every wedged dump since Nov 10, are the driver's
  own writes after lost reads (events 1, 4, 7 for 0x0884; events 10,
  12, 14 for 0x0E08; a further change of 0x0E08 that the watcher logged
  on Dec 1 17:13:46 is not in a capture). Event 14 changed 0x0E08 from
  the value written at initialisation (0x0390282A) to 0x01802806 and
  the link went on. *[Dec 19: this holds for the values named. A wrong
  word with its upper bytes in 0x0884 (0x83BF4400) did end the link, as
  a natural wedge and provoked on the healthy stick: `REG_FPGA0_ANALOG2`
  is a third register of the kind above. Dec 19 section.]*

The dumps of the two earlier wedges with clean RF 0x18 hold 0x0824
values of exactly the two wrong-word forms:

| wedge | 0x0824 | form | RF 0x18 |
|---|---|---|---|
| Nov 10 | 0x80000400 | (a): the 0x0884 payload of that session (its 0x0884 read 0x00000400) | 0x00401 |
| Nov 25 (three dumps) | 0x80BF4000 | (b): mailbox byte 0x00, CRC bytes 40 BF, old byte 0x80 | 0x0740B and neighbours |
| Nov 28 | 0x80390004 (healthy) | - | 0xF4401 |

*Hypothesis (the repair of this kind was tried once, on Dec 2; not
tried on Nov 10 or Nov 25):* those two wedges were the same fault, and
the same write would have repaired them. What the corrupted bits do to
the serial interface is not known.

### What no longer holds

**"All six fell while the scan was on channel 11 or 12"** (Dec 1
section) does not hold: events 7 and 8 fell in slot 4 (the return from
channel 4, home channel 11) and slot 5 (the dwell on channel 5, home
channel 6). Over 14 files the mailbox reads inside channel changes
spread over all slots (`out/exposure.txt`). The mailbox code's period is
2.080 s against scan slots of 423 ms, so where it lands drifts through
the scan; three of Dec 1's events lie within one hour. ERRATA #18.

### What is not shown, and what the reviews want next

- That the stick never answers a register read wrongly (a receiver on
  the USB wire would be needed); other sticks and hosts; what the bits
  of RF 0x18 and of 0x0824 do; whether Nov 10 and Nov 25 would have
  been repaired by the write.
- The wedge of 11:31 (0x0824) was not traced; only the one of 16:25 was.
- The control build changes the cache line, not the queuing: that the
  queuing thread is what writes into the line is inferred from the
  code and the association, not seen (the probe marks the queuing, not
  the first touch of the line).
- Asked for by review 3, in its order: the waiter trace under the
  control build with the same load (done after the review, above); one
  channel-change counter for all phases (done: `out/callcounts.txt`);
  to cause the fault on purpose, with a thread that touches that cache
  line during transfers, and a timestamp from the host controller's
  interrupt to bound when the DMA data arrives (open: BACKLOG item 2);
  a separate look at the 0x0800 read (done: a capture artefact).
- Since the AP's channel switch of Dec 1 19:50:52 (11 to 6) the stick
  received about 6.4 beacons/s instead of 9.1 and the supplicant logged
  16 beacon-loss events up to 07:49; the watchdog's pings did not fail.
  Restoring 0x0884 changed nothing (15 min, n=1). Since the reload of
  17:14 the logger counts 6 to 8.6 beacons/s. Which side is responsible
  is not known; there is no second receiver on channel 6.

## Dec 16: the long test of the control build

Observed unless marked *inferred* or *hypothesis*. Evidence:
`~/wedge-captures/20261216-0830-daily/` (README.txt is the index; three
reviews are kept there as `review-1.md` to `review-3.md`, and the drafts
they judged). One stick, one host.

**The session.** The control build was loaded Dec 2 17:14:40 and ran to
Dec 16 08:36 (13 days 15 h 21 min) without a reload, a USB reset or a
reboot. The only register writes in the period were 15 to the type
selector of a statistics register (0x0664) on Dec 6.

**Wrong reads.** `tools/readbacks.py` over the captured ten hours of each
of thirteen nights (Dec 3 to Dec 16: 130 h of 327; the stick associated
throughout): 55,458 config() groups, 0 counted wrong reads. Under the
scan load of Dec 2: 0 in 52,488. One differing read of Dec 4 (0x0820) is
undecided: the rest of its channel change is missing from the capture.

The unmodified driver: every archived capture from Nov 10 to Dec 2 was
counted with the same tool on Dec 16 (61,047 channel changes without the
agent's load, 21,380 with it; `out/readbacks-stock-*.txt`,
`out/configcount-stock.txt` there):

| | exposure (units below) | wrong reads |
|---|---|---|
| no load, files that lie wholly inside an association | 13,649 | 7 |
| no load, files only partly associated | — | 3 |
| the scan load of Dec 2, associated | 21,380 | 8 (2 wedges) |
| not associated (mostly while wedged: reconnect scans) | about 40,000 | 0 |

- **Dec 23 correction (ERRATA 24).** The first row counts reads of 0x0800
  of all lengths. The 21,380 under load counts config() groups. Comparing
  7 in 13,649 with the control's 41,496 all-length reads in associated
  bins gives about 21 expected. The subset of files kept independently
  of a wedge (3 in 7,857) gives about 16. These replace 28 and 21.
- Limits (the reviews): the old reads cluster (three within 70 min on
  Dec 1); "associated" was decided by the presence of the mailbox reads,
  which is the traffic the mechanism needs, so the empty unassociated pool
  adds little; Poisson chances are not to be read literally.
- Three EVENT lines set aside by hand are the first readbacks of RF 0x18
  after the reloads of Nov 10 and Nov 29 (known: BACKLOG item 6 of the
  agent).

**What the full-time monitors cover in the hours without a capture.**
0x0884 and 0x0E08 in 1,177,809 samples of the watcher, bits 12–19 of RF
0x18 in 1,850 lines of its logger, 0x0824 in 109 three-hourly dumps: all
unchanged. That covers wrong reads of 0x0884, 0x0E08 and of the readback
register 0x08B8 (8 of the 17 known: the driver writes back what it read)
and 0x0824 at the dumps; *probably* (*inferred*, n=1) those of 0x0820 (6
more): after the wrong read of Nov 29 the driver wrote RF 0x18 with bits
12–19 clear, and the three-hourly readbacks went from 0740B to 0040B.
Not covered: reads of 0x086C (2, seen under the load only).

**Wedges.** None in 13.6 days; the only disconnect came 13.4 days after
the load (below). The unmodified driver wedged without a load on Nov 10,
Nov 25, Nov 28 and Dec 1 and twice in 91 min 14 s of scan windows on Dec 2. Its rate
without a load is uncertain (review: cannot tell; the first weeks had
automatic reloads).

**Session age.** The unmodified driver's first wrong reads were seen at
session ages of 17 min and 68 h; the control build's session is 327 h old
with none (4.8 times).

**Three wrong reads the list of seventeen did not hold** (found by
counting the older archives):

- **Nov 25, 20:47:19** (file .3 of that night's capture: 19:45:05 to
  21:15:03 by the journal): in a channel change of a scan a read of
  `REG_FPGA0_XA_HSSI_PARM2` (0x0824) returned 0x00BF4000 (word form (b),
  164 µs after the mailbox read had ended); the driver wrote 0x0824 =
  0x80BF4000 1.3 ms later, the value of the three wedged dumps of that
  night. The stick went on receiving the AP's beacons and broadcast
  frames; the journal: deauthenticated by the AP (reason 4, inactivity)
  at 20:47:47; 865 authentication attempts unanswered to the manual reload
  at 00:20:38. In the same session 0x0884 and 0x0E08 had read the wedged
  values since about 16:48 and the beacon rate had fallen at 18:46–18:51.
  *Hypothesis (review: cannot tell): this wedge began with the read; a
  station dropped for inactivity 28 s after it also fits transmissions
  that had failed before it.*
- **Nov 30, 03:01:26 and 03:52:20**: reads of
  `REG_FPGA0_XA_HSSI_PARM1` (0x0820) returned 0x80390004 (word form (a))
  after a pause of 3.4–3.6 ms after the write to 0x0824 (0.25 ms usual);
  the driver read `REG_FPGA0_XA_LSSI_READBACK` (0x08A0) instead of 0x08B8
  and wrote 0x0840 = 0180000B. The link went on (after the second for
  about eight minutes, until a planned disconnect).

**The event of Dec 16, 03:45:34–03:46:46.** The Ethernet link to the
router dropped four times (kernel log). In the capture the AP's data
frames end with 03:45:31 and its beacons (385 bytes, −40 dBm) with
03:45:36; the stick submitted probe requests and received unicast
management frames during the gap; the AP's beacons are back from 03:46:38
and the stick authenticated with it on channel 1 at 03:46:40 (before:
channel 11 since Dec 3), activated at 03:46:46, without a reload or a
write. The registers after it as before; RF 0x18 = 0x07401. *Inferred
(n=1): the router restarted; a partial restart is not excluded, and why
is not known.* Not a wedge. Since then the beacon rate is 9.6/s (median
of 573 samples in 4.8 h) against 8.9/s on channel 11: channel, restart
and time of day are confounded.

**Dips of the beacon rate on channel 11** (rules fixed on Dec 6): with
the control build 12.31 days (Dec 3 20:23 to Dec 16 03:45), 9 episodes by
rule L and 11 by rule A; with the unmodified driver (Nov 27 to Dec 1)
3.07 days, none by either rule, where 2.2 were expected at the control
build's rate (chance of none about 0.11): not a difference. The nine by
rule L: Dec 4 17:23 (1.5 min), 17:31 (4 min), 21:24 (8 min, four beacon
losses), 23:19 (0.5 min); Dec 5 09:56 (4 min), 23:57 (11 min, three
beacon losses); Dec 6 23:00–23:06 (two episodes, three beacon losses);
Dec 15 05:29 (2.5 min, one beacon loss). The dip of Dec 15 in the capture
(n=1): the AP's beacon delivered in 69 % and 82 % of the intervals
against 90 % before, nothing else in the beacon's slot; the weak PHY
status of the third dip's delivered beacons (42) has no counterpart (1).
The single low samples lie on a regular grid in both eras (gaps of 56.0,
86.5 and 142.5 min): probably the logger or a periodic job measuring
itself (reviews 1 and 3); to check before anything is said about the
link.
*[Dec 17, checked, one review; `~/wedge-captures/20261217-0830-daily/`
(`scanwindows-E4.txt`, `scanbeat-E4.txt`, `lowtriples-E4.txt`,
`review-1.md`).]***The single low samples are tied to the five-minute
scans** (observed; era E4: 35,444 windows of the logger, 3,977 of them
holding a scan by the register watcher's RCR lines): 361 of the 3,977 scan
windows lie below 8.0/s (9.1 %) against 198 of the 31,467 others (0.6 %).
Of the 387 single low samples (neither neighbour low) 334 hold a scan,
213 of them with the scan starting 25–27 s into the window; 53 hold none.
They cluster where the scan starts 25–27 s into the logger's 30-s window
(216 of the 361), that is where the logger reads the station's beacon
counter while the scan is still running; in the 53 of them whose
neighbouring windows hold no scan, the next window counts 296.6 beacons
against 266.9 before and 224.0 in the low one: most of the missing beacons
come back ("counted late", not lost). The gaps of 56.0, 86.5 and 142.5 min
are 11, 17 and 28 scan periods (mean 305.3 s), the multiples that bring the
scan start back to within about a second of the same place in the window.
On average a window that holds a whole scan counts about 13 beacons less
than its scan-free neighbours, in three eras (two drivers, two channels);
on channel 1 (9.6/s) that reads 9.2 and no sample lies below 8.0. The nine
dips' onsets hold no scan in eight cases (n=9), so the dips are not this.
In one night's capture (n=2 scans, not reviewed) the AP's beacons were on
the USB wire during the scan at the usual 8–10 a second, while the counter
read 24 and 42 beacons under the wire in the scan's window and 13 and 42
over it in the next. *Hypothesis (review: cannot tell):* frames received
during a scan are counted only after it, and whether any beacon is lost at
all. *Not shown:* what the 53 single low samples without a scan are; a
beacon count by a second receiver.

**What the reviews changed** (kept with the evidence): a first baseline
from four capture sets (7 in 21,181; chance of 0 about 1e-8) was unfair,
as sets kept because a wedge followed; "14 of 17 kinds covered by the
monitors" was first marked wrong and then found probable; the wedge rate
of the unmodified driver is "cannot tell"; "the router restarted" and
the Nov 25 wedge's beginning with the read are an inference and a
hypothesis; several figures were corrected (a file, a sum, two time
spans).

**Not shown:** the last step of the mechanism (agent's BACKLOG item 2);
other sticks and hosts; why the beacon rate differs between channels and
eras; what changes 0x001D and 0x1E (0x1E: 0x3E to 0xCE between the dumps
of Dec 16 03:27 and 06:27; 0x001D: 0x21 for 28 s while the stick was with
a repeater during the event).

**Next controls** (the reviews'): the unmodified module again on alternate
nights in today's state against the control build, with the expected
counts and a stop rule written down first; the logger's timing against
the Pi's periodic jobs; the router's event log for Dec 16.

## Dec 18: a wedge on the first unmodified night of the A/B test, repaired without reload

Observed unless marked. Evidence: `~/wedge-captures/20261218-0808-wedge/`
(README.txt is the index; `review-1.md` the review of that day). Driver: the
unmodified module, loaded Dec 17 08:40:17 for the A/B nights
([BACKLOG](https://github.com/FlorianTyroller/rtl8192cu-fw/blob/e6a48fb01206d4306aaa9cebb04bc49ebf54ce62/agent/BACKLOG.md) item 14); channel 1; **not reloaded during or
after this event**.

**The day and night before (22 h 54 min).** No disconnect, no beacon loss
(the logger's beacon-loss counter 0 in 2,748 samples), no reload. 0x0884 =
0x000004D5 and 0x0E08 = 0x0390282A in every line of the register watcher
except the line of the USB reset; RF 0x18 = 0x07401 in every line of its
logger (128). Beacon rate as on the control build on channel 1: median 9.6
by day and by night, no episode by the fixed rules; three single samples
below 8.0/s, each in a window that holds one of the five-minute scans (the
logger's count, Dec 16 section). Nothing in the logs points ahead to the
wedge.

**Wrong reads in the captured ten hours (Dec 17 22:00 to Dec 18 08:00;
eight files).** One wrong read through the outage onset, with 3,043
four-byte reads of 0x0800. Dumps show 0x0900 at 0x83040000. The
[Dec 23 recount](#dec-23-recount) excludes three eight-byte reads.

**The chain, as the capture shows it** (`tools/readbacks.py`, file .1 of
Dec 18, event at 2962.089464 s):

| time | what |
|---|---|
| about 07:34:28 | a five-minute scan begins (the watcher's first line with RCR 7000600E); its dwells: channel N for about 90 ms, then channel 1 for about 240 ms |
| 07:34:31.6 to 32.05 (*inferred from two logs, ±30 ms*) | in the return from channel 10 (the tenth dwell) the driver's read of 0x08B8 returns **0x01BF4000** where 0x0010740A is expected: form (b) of the Dec 2 table, the word of events 5 and 16. The mailbox code's read of 0x01CC ended 113 µs before it; its write of 0x01D4 came about 0.6 ms after it: bracketed |
| +0.274 ms, +7.9 ms | the driver writes RF 0x18 = 0xF4001, then 0xF4401 (`rtl8xxxu_gen1_config_channel`, rtl8xxxu_core.c:1303-1327): bits 14 and 16-19 set instead of 12-14 |
| 07:34:57 | the kernel: deauthenticated from the AP, reason 4 (inactivity), about 26 s after the wrong write |
| 07:34:58 to 08:35:41 | 813 authentication attempts (the AP, a repeater, a third BSSID of the SSID): none answered, in 271 rounds; the scans list the AP. On the USB wire frames keep going to the stick and it keeps receiving (20-60 frames/s at first) *[Dec 19: the figure is wrong, ERRATA 25; for the stick alone 17-25 frames a second in the 40 s after the wrong read, then 2-20 a second in bursts while it scanned]* |
| 08:09-08:12 | the wedged stick: 0x0824 = 0x80390004, 0x0884, 0x0E08, 0x086C, 0x0838 as before the wedge; the firmware's heartbeat 0x50C6/0x50C7; RF 0x18 = 0xF4407 at 08:09:21 (a scan slot), 0xF4401 in the first pass of the interrogation; probe requests sent, broadcast received, no unicast |
| 08:35:44 | RF 0x18 written 0x07401 (`tools/rfwrite.py`: two reads 0xF7401 before, two 0x07401 after) |
| 08:35:47 | the next authentication is answered; associated and connected in the same second |

**A slip in the interrogation.** The template's step `rfread.py --passes 3`
(the whole RF range) ran while the driver was scanning. The tool's 0x0824
sequences interleaved with the driver's reads; from 08:10:47 the driver read
the readback of other RF registers and wrote 0xFFC01, 0xFF701 and 0xF7401
into MODE_AG (visible in the capture; the value had been 0xF4 for 35
minutes). The repair therefore found 0xF7401, not 0xF4401. The template's
header says so now; a guard in the tool is open (BACKLOG item 1).

**What this adds.**

- A third wedge made by the word 0x01BF4000 in a read of 0x08B8, with the
  same sequence of steps in the capture as the events of Dec 1 00:13:42 and
  Dec 2 16:25: the read, the write 0xF400x, the write 0xF440x, the AP's
  deauthentication 16, 40 and 26 s later, the link back after one write of
  the register (n=3, one stick; a matching sequence of steps, not more). The
  Nov 28 wedge carried the same value without a capture of the read (Dec 1
  section).
- The first of them without the agent's load, with the onset in a kept
  capture and the registers read before the repair.
- The repair of this kind by one register write, third time (Dec 1: 0x00401,
  link back in 4 s; Dec 2: 0x00401, 1 s; Dec 18: 0x07401, 3 s). 0x07401 was
  the register's value of the whole session before the wedge; the first two
  wrote bits 12-19 cleared. As both values work, nothing follows about which
  bits matter.
- The wedge rate of the unmodified driver without a load, in today's state:
  one wedge in 0.95 days (n=1). The control build: 0 in 14.6 days (Dec 2
  17:14 to Dec 17 08:40).
- While the stick was wedged and not associated: in 6.1 min (08:27:29 to
  08:33:36) the kprobe on `__mutex_add_waiter` recorded 55 events, none on
  the driver's register mutex (0xc2e61928, identified in the same driver
  session at 09:17-09:22, after the repair: four events there in 5.5 min
  with the stick associated); 4,676 register reads of the driver were traced,
  0 wrong. The mailbox code did not run (2 mailbox transactions in 12.9 min
  against 1,731 checks an hour while associated). *This is consistent with
  the order of the Dec 2 table and says nothing about the write into the
  cache line, which stays inferred.*

**Not shown.** Why the read returned the buffer's old content (hypothesis of
the Dec 2 section; this read was not traced); whether the stick's frames
after the wrong write reached the air (BACKLOG items 7 and 13); why the AP
drops the stick seconds later (its inactivity timeout is not known).

**For the A/B test.** The first unmodified window gave 1 wrong read and 1
wedge in 22.9 hours. The stop rule of item 14 is not reached; the plan goes
on (control build with the daily run of Dec 18, unmodified again Dec 19-20).
*[Dec 19: the daily run of Dec 18 did not take place, so the unmodified
module ran on in the same driver session and wedged again at 16:03 (next
section); the schedule is in `agent/STATE.md`.]*

## Dec 19: a wedge by a wrong write into 0x0884, repaired, and provoked on the healthy stick

Observed unless marked. Evidence: `~/wedge-captures/20261219-1707-wedge/`
(README.txt is the index; `review-1.md` and `review-2.md` the reviews of that
day). Driver: the unmodified module, the session loaded Dec 17 08:40:17 for
the A/B nights (the wedge of Dec 18 was in the same session, repaired by a
register write); **not reloaded during or after this event**. The daily runs
of Dec 18 and Dec 19 did not take place, so the unmodified module ran on.

**The 31 h 28 min before (Dec 18 08:35:47 to Dec 19 16:03:50).** No
disconnect, no beacon loss (the logger's counter 0 in 3,776 samples), no
reload. The AP moved to channel 11 at Dec 18 22:50:36 by a channel switch
announcement. Beacon rate as with the control build on channel 11: median
8.9, no episode by the fixed rules, 18 single samples below 8.0/s, 17 of them
in windows that hold a scan (Dec 16 section). Two further wrong reads on Dec 18 are hypotheses from logs
(review inconclusive). At 11:18:39 `REG_TX_AGC_A_CCK1_MCS32` (0x0E08, rtl8xxxu_regs.h:1138)
took a value of the form the driver writes from a wrong read of word form
(b) (0x0390282A → 0x00BF2800; the link worked with it for 28 h 45 min), and
at 11:28:51 bits 12–19 of RF 0x18 went from 0x07 to 0x00 with the bandwidth
bit clear for one write (the trace of a wrong read of 0x0820; a wrong read of
the readback 0x08B8 would look the same).

**Wrong reads in the captured 11.2 hours (Dec 19 06:00 to 17:13; nine
files).** Through the fault, 3,186 four-byte reads of 0x0800. Dumps
show 0x0900 at 0x83040000. There were **2 wrong reads**, one harmless (0x0820 at about 15:28: the readback taken
from 0x08A0, the bandwidth bit set again 3 ms after that write) and the
wedge's own.

**The chain, as the capture shows it** (`tools/readbacks.py`, the live
capture of 16:00):

| time | what |
|---|---|
| about 16:03:53.1 | a five-minute scan begins (the driver's write of RCR 7000600E) |
| 16:03:53.9 to 54.9 (*inferred from two brackets of the register watcher*) | in the sixth channel change of the scan, the one to channel 3, the driver's read of **0x0884** (`REG_FPGA0_ANALOG2`, rtl8xxxu_regs.h:975) returns **0x83BF4000** where 0x000004D5 is expected: word form (b) of the Dec 2 table (the mailbox byte, its two checksum bytes, the old byte 3). The mailbox code's read of 0x01CC ended 109 µs before; its write of 0x01D8 came 572 µs after: bracketed |
| +0.28 ms | the driver writes 0x0884 = **0x83BF4400** (read, OR bit 10, write: rtl8xxxu_core.c:1237–1239) and the same word at every channel change after it |
| from that second | frames from the stick on USB fell sharply, with 56 in the two seconds before the write, 0 in the four seconds after, 2 in the next 40 s (before: 11–35 a second) |
| 16:04:00, 16:04:03 | beacon loss; the supplicant disconnects (reason 4, locally generated) |
| 16:04:03 to 17:17:38 | 48 authentication attempts to three BSSIDs and 9 activations of NetworkManager, none answered; in 71 min the stick sent 982 probe requests and delivered 9 frames |
| 17:15–17:17 | the wedged stick: 0x0824, 0x086C, 0x0838, 0x0800, 0x0900 and RF 0x18 (0x00401) as before the wedge; the firmware's heartbeat alive; 0x0884 = 0x83BF4400 |
| 17:27:50 | 0x0884 written 0x000004D5 (`tools/regwrite.py`, logged; the register read 83BF4400 at 17:27:46 and in the tool's own reading) |
| 17:27:53 | authenticated, associated, connected; 17:27:55 the device activated. 0x0E08 and RF 0x18 were not written |

**The control on the healthy stick** (18:03–18:09, after the first review
asked for it; the predictions written down first). The link up since 17:27:55,
the same driver session, 0x0E08 at 0x00BF2800 and
0x0900 at 0x83040000. One value written into 0x0884
per cycle with the logged tool, 22 s watched, 0x000004D5 written back,
NetworkManager asked to connect:

| value written | what differs from 0x000004D5 | frames from the stick per second, before / after the write | link |
|---|---|---|---|
| 0x83BF4400 (the word of the wedge) | bytes 2 and 3, bit 14, bits 0, 2, 4, 6, 7 cleared | 4–12 / 0 for the 33 s to the write-back | beacon loss 1 s after the write, disconnected after 4 s; back 9 s after the write-back |
| 0x00004400 | bit 14, the five bits cleared | 9–27 / 10–35, no gap | stays up (30 s) |
| 0x00BF4400 (the word of the Nov 6 event) | byte 2, bit 14, the five bits cleared | 12–32 / 5 frames in 33 s | beacon loss after 1 s, disconnected after 4 s; back 9 s after the write-back |
| 0x83004400 | byte 3, bit 14, the five bits cleared | 9–28 / 2 frames in the 32 s to the write-back | beacon loss after 1 s, disconnected after 4 s; frames again 61 ms after the write-back |

n=1 per value, one stick, one session, a fixed order. The three values that
failed all carry 0x4400 with the low byte cleared, so "byte 2 alone" and
"byte 3 alone" mean: together with 0x00004400, which by itself did nothing in
one 30 s window. The low byte 0xD5 was not tried with the upper bytes.

**What this adds.**

- A third register whose wrong write-back by the driver ends the link, with
  the read in a capture: `REG_FPGA0_ANALOG2`, after `RF6052_REG_MODE_AG`
  (three events) and `REG_FPGA0_XA_HSSI_PARM2` (one). The word is the same
  form (b) as in the wedge of Dec 18, read earlier in the same call. The
  repair of this kind by one register write: n=1.
- **Sufficient to stop reception (n=1 per value), with 0x0E08 at
  0x00BF2800:** the word of the wedge written into 0x0884 by hand, and each
  of its upper bytes together with 0x00004400; the write of 0x000004D5 back,
  with NetworkManager asked to connect, brought the link back each time.
  Bit 14 with the low byte cleared did nothing in 30 s. What the bits do is
  not known: the kernel sources name the register and bit 10 only.
- This wedge and the one of the RF kind differ on the USB wire: on Dec 18 the
  stick went on receiving after the wrong write (17–25 frames a second for
  40 s; ERRATA 25), here it delivered nothing. One event of each kind, on
  different channels with different scan patterns.
- In the provoked cycles frames kept going to the stick while it received
  nothing (bursts of 1–22 a second: the authentication attempts and probe
  requests). Whether they left the antenna is not known. In one cycle three
  authentication attempts after the write-back went unanswered while the
  stick received again: not a reception problem; transmission, or the AP
  after repeated failed attempts, both open.
- The hourly check of 16:07:39 logged `link_bad=0` three and a half minutes
  after the onset: its rule needs 20 bad samples. The run began with the
  next check, an hour later.

**For the A/B test** (BACKLOG item 14). The unmodified module ran from
Dec 17 08:40:27 to this wedge in one session, 55 h 23 min, with two repairs
by register write. Three wrong reads were captured. Two further reads
proposed from logs remain hypotheses (review inconclusive).

The stock session ended with the planned reload on Dec 20 at 08:39:48,
after 71 h 59 min. The second stock night (Dec 19 22:00:12 to Dec 20
08:00:11, channel 11) had 4,323 config() groups and 3,179 four-byte reads
of 0x0800. No wrong read, outage, disconnect or beacon loss was detected.
0x0E08 was 0x00BF2800, RF 0x18 was 0x0040B and 0x0900 was 0x83040000.
See the [Dec 23 recount](#dec-23-recount) for all three windows.

**The dumps.** With a control of the healthy stick deliberately unassociated
for 75 s (two dumps, the same session, after the repair), the wedged dumps
differ from it in 56 bytes, the four of the wrong word among them. The rest
were sorted by state and time with a rule that the review found flawed: no
result is taken from that. `REG_CAM_CMD` (0x0670), equal in the ten wedged
dumps of Nov 28, Dec 1, Dec 18 and Dec 19 and different in the five
unassociated controls, reads 0x08 or 0x10 in healthy dumps as well (77 and 78
of 155): the hardware key index of the last key written, moving with the
group key. Over the 14 wedged dumps of six events and the five controls no
byte is common to every wedge and absent from every control.

**Not shown.** Which single bits of the two upper bytes matter; whether the
stick transmits in this state (a second receiver is needed); how the natural
wrong read arises (unchanged: BACKLOG item 2); whether the provocation gives
the same result with 0x0E08 at its init value.

## Dec 5-6: dips of the beacon rate without a wedge

Four times since Dec 4 the logger saw the beacon rate fall with no
disconnect, no reload and no wrong read (journals of Dec 5 and Dec 6;
n=4): Dec 4 17:30:34-17:36:04 at 6.6-8.3 beacons/s; Dec 4 21:24:34-21:32:34
at 5.1-6.7 with five beacon losses counted; Dec 5 23:57:35 to Dec 6
00:08:35 at 4.0-7.4 with three; Dec 6 04:31:05 to about 04:32:52 at 7.3-8.3
(the fourth was found in the capture on Dec 6; the review verified its
per-minute counts). 0x0884, 0x0E08 and bits 12-19 of RF 0x18 were
unchanged through all four (for the fourth by the daily run's check of
the marker and modeag logs, which covers 04:31). Only the third lies
inside a USB capture (the ring holds ten hours). It was analysed on Dec 6
from the first frame of every USB callback and reviewed once.

**Observed** (n = 1 dip; the logger's rate agrees with the capture):
- Beacon intervals with a delivered beacon of the AP: 1943 of 4102
  (47.4 %) from 23:58 to 00:05, against 3758 of 4101 (91.6 %) in the seven
  minutes before and 3717 of 4102 (90.6 %) in the seven minutes after.
  The gaps between delivered beacons are geometric in both states: one
  beacon is lost or kept without regard to its neighbours.
- The AP's broadcast and multicast frames, sent 3.5 ms after each beacon
  with the same sequence counter: as many as outside (intervals with such
  frames 1499 in the dip, 1536 before) and with the same PHY bytes. In
  beacon-less intervals such a burst is missing too in 11 % of the cases
  expected (87 of 788); in the window before the dip in none, in four
  other windows of that night in 13-22 %.
- In every beacon-less interval that holds such a burst (701 in the dip,
  133 before, 87 in the recovery window, 131 and 131 after) its first
  frame started 3.54 ms or later after the beacon interval boundary; a
  beacon at 1 Mbit/s is on the air for 3.3 ms. Nothing else was delivered
  in the first 3.4 ms.
- Sequence numbers: 0.700 per beacon interval consumed but not delivered
  in the dip against 0.245 before; across a beacon-less interval that
  follows one with a beacon, exactly one number was consumed in 240 of 340
  cases, none in 10.
- Over the night (eight capture files, 22:30 to 08:30): no other minute
  with 15 % or more lost; 9 % of the beacons missing all night (about
  40,000 delivered of 43,900 per 75 minutes). The beacon's received
  strength changed at 02:57 from -40 to -32 dBm (the driver's formula)
  with no event in the Pi's journal.

**Inferred** (labelled so by the review): the AP transmitted its beacon in
nearly every interval of the dip and the stick did not receive it — this
assumes that a sequence number is consumed only by a frame that is sent.
The stick received the AP's frames that start 3.5 ms or later after the
boundary at normal strength. So the loss lies in the stick's reception of
the beacon's own airtime, or in what is on the air in that time. It is not
a missing transmission and not a general receive problem.

**Not known: the cause.** Two other beacons on the channel, visible to the
stick in its five-minute scans, were at least 19 ms from the AP's beacon
slot during both dips that were captured; they passed through the slot at
about 00:35 and 04:14 (the 383-byte one, -60 to -66 dBm at the stick) and
at about 03:53 (the other) without raising the loss (n = 3 passages). A
sender that the stick's address filter hides
is not excluded. A byte pattern on 70 delivered beacons of the dip and the
two readings it allows are in the capture README only (review). Deciding
controls, none decisive so far: a second receiver next to the stick (none
run); RCR bit ACRC32, so that corrupted beacons reach the host (a register
write; the driver rewrites RCR at each scan; not done — with the bit clear,
0 of 878,756 received frames of Dec 5-6 carried the descriptor's crc32 bit,
so the capture cannot say what a lost beacon looked like); the router's
event log (read Dec 6: below).

**The router's event log** (export of Dec 6; one review; the main router
only; evidence in `~/wedge-captures/20261206-1232-inbox/`). *Observed:*
800 entries, Nov 26 13:25 to Dec 6 12:27, in 18 kinds; none reports a
beacon, its timing, or a mesh. The WLAN kinds are login and sign-off with
the band; there are three channel changes, the last on Dec 3 20:23:18. Its
timestamps are 0 to 1 s after the Pi's on eight matched events. It logs
logins and sign-offs incompletely: 4 of the stick's 10 logins and 2 of its
8 sign-offs that the Pi's journal holds for Nov 29 to Dec 3. In the four
dips, the ten minutes before each included, it has three entries, all at
the first dip (a 5 GHz client's login 7.4-7.9 minutes before the onset and
its sign-off inside); at the other three none, as in 62-83 % of the windows
of the same length on those days; no 2.4 GHz login or sign-off, no channel
change. The log also shows two 2.4 GHz clients with the same vendor prefix
that join for 82-127 s every 8 hours, about 20 s later each time; what they
are is not known. *Inferred:* the log cannot show whether the router skipped
or delayed beacons, and its silence at the dips shows little. *Hypothesis
(the review's lead; n=1, not supported):* the smallest dip (Dec 6 04:31)
began at the moment one of the two clients was due to leave. A scan of the
logger's whole log with one definition (Nov 27 to Dec 6; not reviewed) found
none of seven larger dips near a session of either client, and 3 of 43 low
samples inside sessions or in the four minutes after them, which are 2.7 %
of the time.

## Current monitoring

*[Dec 24: the register watcher, the MODE_AG logger and the three-hourly dump
are persistent units since 09:07 (repo `tools/pi-units/`, installed by
`tools/pi-units/install.sh`; verified by a clean reboot). They come back after
a reboot and are no longer recreated with `systemd-run`; the recipes below are
kept for a system without the unit files. `wifi-rstslog` logs the words at
five offsets of the SoC's power-management block at every boot
(`/var/log/wifi-calmond/rsts.log`; their meaning is not established). The
driver was verified again on Dec 24 at 09:22, after two clean reboots: 114 of
114 symbols.]*
*[Dec 28: the control build was verified again after the boot of Dec 27
15:33:20, which followed a stop of the Pi without a clean shutdown (all known
symbols agree with the installed file). The home network is on channel 6 since
that boot, and the stick reads about 6 beacons/s there with beacon losses: rule
A is not usable on that channel. The persistent units and `wifi-bsslog` came
up by themselves in that boot.]*

- **Driver last verified Dec 23, 17:36.** The alignment build first ran on
  Dec 2 at 17:14. The unmodified driver then ran in one session from
  Dec 17 08:40:27 to Dec 20 08:39:48, with repairs on Dec 18 and 19.
  The Dec 20 reload restored local alignment. `tools/whichmodule.py`
  matched all 114 symbols. Both builds share a `srcversion`, so check
  the loaded symbols before attributing new observations to either.
  At that check the AP was on channel 11, 0x0E08 read 0x0390282A and RF
  0x18 read 0x0740B. Compare changes with captures before counting errors.
  *[Dec 23: that session ended at 16:28:06 by the wifi-watchdog's reload
  during an outage upstream; the watchdog then loaded the vendor driver
  rtl8192cu. A new session of the control build runs from Dec 23 17:34:49 on
  channel 11 (114 of 114 symbols). The vendor driver was bound from 16:30:37
  to 17:34:49 and reports no beacon counter: `whichmodule.py` and the driver
  link, not the logger's rate, say which driver runs.]*
- **Module files on that kernel.** `tools/rtl8xxxu-fix/` built the
  v6.18.50 driver with `usb_buf ____cacheline_aligned` on the Pi.
  The local module at `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`
  (SHA-256 prefix `08be3112`) can override a packaged driver.
  `restore_stock.sh` restores `rtl8xxxu-stock.ko` (prefix `4d043f27`).
  The doorcam project’s `~/doorcam/pi/rtl8xxxu-build.sh` on homesever
  can also overwrite the local module. Recheck after upgrades.
- **`wifi-modeag-log`** (transient unit on the Pi since 2026-12-01
  02:30, log-only, `tools/modeaglog.py`): follows the usbmon capture and
  logs every change of bits 12–19 of RF 0x18 as the driver's channel
  writes carry them, plus the link state, to
  `/var/log/wifi-calmond/modeag.log`. It never opens the stick.
  *[Dec 18: its "rotated" line prints the last value it logged before the
  rotation, not the register's value at that moment (0xF4001 at 08:00:14
  against 0xF4401 since 07:34:31); the "change" line after it is right. Its
  line of 07:34:36 carries the time its poll saw the write, up to 5 s late.
  It logged the wedge while the link was still up, 61 min before the
  repair: a detector on its log would have seen it at once (not built:
  Hard limits).]* Gone
  after a reboot; recreate with `sudo systemd-run --unit=wifi-modeag-log
  -p Restart=always -p RestartSec=5 -p Nice=10 /usr/bin/python3 -I
  /home/florian/wedge-tools/modeaglog.py`. Not named `wedge-*` on
  purpose (the hourly check stands down while a `wedge-*` unit runs).
- **Watchdog** (`wifi-watchdog`, every minute): gateway ping pinned to
  wlan0. **While the Ethernet lifeline is connected it only logs**
  (since 2026-11-25); without it, 3 failures → driver reload, 10 →
  reboot. The signature check is removed. Reason for the log-only
  mode: from Nov 12 to Nov 25 the pinned ping failed in 663 episodes
  (205 reloads), and in 657 of them the passive logger shows the stick
  associated and receiving ~9 beacons/s. Those reloads reset the stick
  repeatedly, so **Nov 12–25 gives no usable wedge-frequency data**.
  The failures cluster at :05/:35 past the hour; why is open (the :35
  ones follow the router's hourly group-key renewal in 155 of 292
  cases — a correlation, not a mechanism). [2026-11-30: since the
  watchdog stopped reloading, no such failure in about 20 h of settled
  link (Nov 30 section).]
  *[Dec 23, wedge run: the log-only mode lasts only while eth0 has a
  carrier. In the outage upstream of 16:24 to 16:34 the watchdog found no
  carrier, reloaded rtl8xxxu twice (16:28:06, 16:29:21) and, at its fifth
  failed check (16:30:37), moved `/etc/modprobe.d/rtl8xxxu-edimax.conf` to
  `.disabled` and loaded rtl8192cu for good, as its script provides. Its
  three limits without a carrier are: 3 failed checks → reload, 5 → the
  vendor driver, 10 → reboot. After a reboot the vendor driver is bound
  until the file is put back (done at 17:34:41). The vendor driver gives the
  logger no beacon rate, so the hourly check reports a bad link. See the
  Dec 23 wedge run section.]*
- **ARP**: the Pi answered ARP for its WiFi address on its Ethernet
  port, so LAN traffic to the WiFi address went over the cable. Fixed
  2026-11-25 (`arp_ignore=1`, `arp_announce=2`); verified from another
  LAN host. Any "reachable from outside" observation made while the
  cable was in (since Nov 9) did not test the WiFi path.
- **Passive logger** (`tools/wifi-calmond.py` v2.2, every 30 s, never
  touches the driver): logs mac80211 station statistics — beacon-rx
  rate, rx-packet rate, beacon loss, signal — plus the two PHY error
  counters and the 8051 heartbeat. The station statistics do not
  saturate and measure the symptom directly; the PHY counters are
  informative only for the first hour after a (re)load and are logged
  as `SAT` afterwards. It writes a syslog marker when the stick is
  associated but beacons stop arriving, to timestamp the onset of a
  real event against the usbmon capture. Since v2.2 (2026-11-29) it
  also copies the journal from 30 min before an onset, the usbmon
  files and the health log to `/var/log/wifi-calmond/events/` once the
  link has been bad for 5 min (copy only, at most 10 events kept).
- **usbmon capture**: `cat /sys/kernel/debug/usb/usbmon/1u` appended to
  `/var/log/usbmon-wifi.log`, rotated every 15 min by `usbmon-rotate`
  when the file is above 20 MB; 32 rotated files are kept since Dec 23
  09:08, about 40 h (eight before). *[Dec 23, wedge run: a file that holds a
  reboot has two parts, before and after it; its stamps restart with the
  boot, which the unwrap rule of the tools takes for a wrap
  (`scripts/fileend.py` of that run finds the place). The stick's USB device
  number changes with a boot: 1:013 before Dec 23 16:43, 1:004 after. The
  journal clock of a boot runs about a minute behind until the time sync.]*
  *[Dec 2: rotation is by size, not time —
  7 to 75 min per file that day, less under a scan load — and a file
  longer than 4096 s holds every stamp twice.]* Only the first 32 bytes of each transfer are
  recorded: the RX descriptor without the frame header, the TX
  descriptor without the frame.
- **Healthy controls (Nov 29–30, user-approved, transient systemd
  timers on the Pi, gone after a reboot):** `tools/wedge-controls`
  reads the candidate registers and RF path A every 3 h until Nov 30
  16:00 (`assoc`), and on Nov 30 04:00 disconnects WiFi for ~75 min
  with continuous scanning and reads in the last 15 min (`disc`).
  Results in `/var/log/wifi-calmond/controls/` on the Pi. First read
  (4 min after the reload, associated, ch 11): RF 0x07 = 2AC00,
  0x0A = 1AD81, 0x0B = 54E67 — a third healthy RF 0x07 value. The reads
  at 18:17 and 21:17 gave (2A800, 1AD91, 54E67) and (4A400, 1ADB1,
  54667); 0x001D was 31 in all three. On Nov 30 the `disc` control ran
  (04:00:07–05:08:59) and the reconnect succeeded; 0x001D read 31 at
  00:17 and 03:17 and 21 at 06:17 (Nov 30 section).
- **Register watcher** (`wifi-regwatch`, transient unit on the Pi since
  2026-11-30 09:16, read-only, `tools/regwatch.py`): six registers once
  a second, every change logged to `/var/log/wifi-calmond/markers.log`.
  Gone after a reboot, like the controls. *[Dec 23: recreated at 17:37:55
  after the reboot of 16:43, with the MODE_AG logger (17:37:56) and the
  three-hourly dump timer (every third hour at :27); the watcher's sample
  numbers start at 1 again.]*

## Verdict so far

- **Dec 16, the long test (observed; three reviews):** in 13 days 15
  hours in one session the control build gave no counted wrong read in
  55,458 config() groups of thirteen captured nights and none in 52,488
  under the load of Dec 2; no wedge, no reload. The archives of the
  unmodified driver hold ten wrong reads without a load, seven of them in
  13,649 reads of 0x0800 in files that lie wholly inside an association
  (about 21 expected in 41,496 all-length reads, Dec 23 correction, ERRATA 24). The old reads
  cluster and partly come from windows kept because a wedge followed, and
  the unmodified driver's wedge rate without a load is not known: the
  controlled comparison of Dec 2 (8 wrong reads and 2 wedges against 0)
  remains the decisive one. Open: the mechanism's last step; the dips of
  the beacon rate and the changes of 0x001D and 0x1E, which the control
  build has as well; other sticks and hosts (Dec 16 section).
- **Dec 2, daily run (observed; hypothesis by the third review):**
  seventeen wrong reads by the driver, Nov 6 to Dec 2; each word is the
  content of the driver's register buffer from before the read, and
  that buffer shares a cache line with the driver's register mutex.
  Under a scan load the unmodified driver gave 8 wrong reads and 2
  wedges in 91 min 14 s of scan windows; the build with the buffer aligned away
  from the mutex gave 0 wrong reads in 225 load-minutes (the first 180
  reviewed), with threads queuing on the mutex as often. Two wedges
  were undone with one
  register write each (RF 0x18, n=2 with Dec 1; 0x0824, n=1). Open:
  when a queuing thread does harm; the wedge of 11:31 was not traced;
  whether the stick ever answers a register read wrongly itself (Dec 2
  section).
- **Dec 1, daily run (observed):** six times, in about 16 h of captured
  time, the driver read a register wrong inside a channel change of a
  scan, each time after something had delayed its sequence (four times a
  mailbox read of the rate-adaptation work item): four while the link
  went on working, one at the start of the Nov 6 outage, and one that
  started the Dec 1 wedge. One of the four (Nov 29) cleared bits 12–14 of
  RF 0x18. All six fell while the scan was on channel 11 or 12 (review
  3); whether that means anything is open (exposure table in the Dec 1,
  daily run section, not reviewed). *[Dec 2: the grouping does not
  hold, ERRATA #18.]* The bus pattern alone did not
  reproduce it from user space (54,000 pairs). Whether the stick or the
  host's handling of the driver's register buffer produces the wrong data
  is not known. *[Dec 2: the host's, by hypothesis; Dec 2 section.]*
- **Dec 1 (observed):** a wedge was undone without a driver reload by
  writing one RF register: clearing bits 12–19 of `RF6052_REG_MODE_AG`
  restored the link within seconds (n=3 on one stick in one evening). In
  the natural event those bits were set by the driver's read-modify-write
  after a wrong readback. On the healthy stick, values with bits 14, 16
  and 17 set make every transmission go unanswered. Open: what produces
  the wrong readback, why the bits matter, and the Nov 10 and Nov 25
  wedges, which had clean values there (Dec 1 section). *[Dec 2:
  hypotheses for the readback and for those two wedges (their 0x0824
  values), Dec 2 section; the same write repaired a second natural
  wedge.]
- One genuine stick-side RX wedge (Nov 10 06:53), fingerprinted live,
  **mechanism unknown**. The 8051-side suspects that were checked are
  eliminated (see the fingerprint table); nothing is established about
  baseband, RF, or the driver.
- Three live wedges now share the fingerprint. In the two with working
  reception (Nov 25, 28) nothing unicast reached the host in the USB
  capture of Nov 29 — no probe response, no authentication answer
  (n=1 wedge captured). Which side fails, transmissions not answered or
  answers dropped in the stick, is not known. *[Dec 1: in two of the
  four wedges an RF register held a value that makes the AP stop
  answering on the healthy stick; Dec 1 section.]*
- Re-authentication failed after every beacon-loss disconnect in the
  logs (6 of 6) until a reload; after those six reloads authentication
  succeeded without a retransmission. After the watchdog's other 197
  reloads in the same journals the first frame went unanswered and the
  answer came 2–5 s later, so one unanswered frame is not the wedge.
- A planned disconnect and reconnect 13 h 44 min after the driver load
  was answered at once (n=1, Nov 30). Uptime plus a local disconnect
  does not reproduce it. None of the natural onsets was a local
  disconnect: six began with a beacon loss, one with a deauth from the
  AP (Nov 25), two have no recorded trigger (Nov 10, Nov 28).
- 0x001D, the last register candidate of Nov 28, reads the "wedged"
  value on the healthy stick too. Two registers the driver writes only
  when it is loaded (0x0884, 0x0E08) read other values in every wedged
  dump, for four hours before the Nov 25 wedge with the link working,
  and in a recovery that worked (Nov 6); they read the driver's values
  in every session without a recorded fault so far (none older than
  19 h). What changes them, and whether they come before the fault,
  with it or independently of it, is not known (Nov 30). *[Dec 1: 0x0884
  is the driver's write after a read that returned zero and not a
  marker; 0x0E08 did not change in the Dec 1 wedge — Dec 1 section.
  Dec 2: both are the driver's writes after lost reads, harmless by
  themselves; ERRATA #20.]*
- "Reload recovers it" does **not** show the fault is in the firmware:
  a reload also resets the baseband and RF and reruns calibration.
- The Nov 7–9 zombie phase (2.5 days externally unreachable while
  gateway pings from the Pi succeeded) is real and unexplained. Whether
  it is the same failure as the Nov 10 wedge is a guess.
- One lab-reproduced failure mode exists (unpausable TX pause) with a
  real code path behind it and no field event matching it.
- Everything is n=1: one stick, one host (a Pi 1 on the dwc_otg USB
  controller), one router. The same stick also failed under the older
  rtl8192cu driver (46 "AP off" wedges on Nov 1–4), so neither driver
  is exonerated and neither is the environment.

## Open items

- **Dec 23 follow-up.** The [reported scan failures](upstream.md)
  leave two questions open. Has the separate allocation reached 6.18.y,
  and does it prevent stale reads on this Pi? The interrupted Dec 17–22
  comparison cannot establish a background failure rate. The [recount](#dec-23-recount)
  lists the surviving windows. No further stock run is scheduled.
- **Monitoring.** Compare isolated low samples with the timing of the
  logger and periodic Pi jobs. The AP changed to channel 1 on Dec 16
  and back to 11 on Dec 18. Keep the two channels separate. The Dec 16
  router log could help explain the suspected restart.
- **The beacon-rate dips** (Dec 5–6 section). The first four had no
  established cause. Of those four, only the third was in a capture.
  In that event, the AP's beacons were
  sent and not received (inferred, n=1) while the frames 3.5 ms later
  arrived. Next: the sniffer of BACKLOG 7 (the deciding control that is
  still open); the MAC's receive counters of BACKLOG 13 (calibrated Dec 6,
  to be used only after the soak, with a baseline first); RCR bit ACRC32 in
  a run that may write registers. The router's event log was read on Dec 6:
  it records no beacon events and is incomplete for client logins, so it
  cannot decide (Dec 5-6 section). The scripts
  are in `~/wedge-captures/20261206-0908-inbox/scripts/` for the next dip
  inside a capture.
- **The mechanism of the wrong reads** (Dec 1, daily run section): two
  hypotheses and their deciding controls are named there. Until one is
  run, every wedge may be one wrong read away: on a channel change whose
  readback of RF 0x18 comes back with bits 12–19 outside the healthy range
  (0x00 in the healthy session of Dec 1; 0x07 right after a reload).
  *[Dec 2: the control was run — "Dec 2, daily run" section. What
  remains: when a queuing thread does harm (all times on one clock,
  BACKLOG item 2), and the wedge of 11:31, which was not traced. With
  the control build on the Pi, a wedge would count against the
  hypothesis.]*
- **The seventh case** (Dec 1 07:13) cannot be told from lost capture
  lines (review 3) and is not counted; the 34 "other channel" readbacks
  of the wedged hours were not checked one by one — some may be wrong
  reads too.
- **Why all six fell while the scan was on channel 11 or 12** (Dec 1,
  daily run section): the exposure table is unreviewed and small; count
  it over every healthy capture first. *[Dec 2: withdrawn — they did
  not; ERRATA #18.]*
- **Count wrong reads after each wedge** with `tools/readbacks.py` over the
  archived captures (it needs the files before rotation), and note what
  delayed the driver before each.
- **0x001D is settled as a candidate** (2026-11-30): it reads 21 on the
  healthy stick too, so it is not specific to the wedge; what it
  reflects is unknown. The RF candidates 0x07/0x0A/0x0B are dropped
  (Nov 28 section).
- **0x0884 and 0x0E08** (Nov 30 section): settled on Dec 1. The
  watcher saw 0x0884 change in the healthy session at 23:53:21, twenty
  minutes before the wedge, because one read of the register returned
  zero and the driver wrote the result back; the link worked in between.
  0x0E08 did not change. Neither is a marker (ERRATA #14). *[Dec 19: still
  no marker — but a wrong word with its upper bytes in 0x0884 does end the
  link (Dec 19 section), and a wrong read of 0x0E08 left 0x00BF2800 in it for
  28 h 45 min with the link working.]*
- **RF6052_REG_MODE_AG bits 12–19** (Dec 1 section): what produces the
  wrong readback; which of bits 14, 16, 17 matter; whether a provoked
  state persists; other sticks and uptimes; why the healthy value of
  bits 12–14 went from 7 to 0 on Nov 29 without a reload. The log-only
  follower on the Pi (`wifi-modeag-log`) records every change in the
  healthy session; after 24 h its log gives the healthy range before
  any automatic repair is considered.
- **Router log** for each onset (all three APs), since the stick's own
  onset evidence was lost on Nov 28. *[Dec 6: an export of ten days shows
  the log incomplete — 4 of the stick's 10 logins and 2 of its 8 sign-offs,
  Nov 29 to Dec 2 (one review); the repeaters do not log to it.]*
- **On the next real wedge** (playbook in `agent/BACKLOG.md`, item 1,
  revised Dec 2): evidence first; read 0x0824 — if it is not 0x80390004,
  write that value back (`tools/regwrite.py`, n=1) and ask NetworkManager
  to connect; else read RF 0x18 — if its bits 12–19 hold anything but
  the healthy values, write the register back with bits 12–19 cleared
  (`tools/rfwrite.py`, n=2) and watch 90 s. *[Dec 19: a third register
  comes next in that order: 0x0884 not 0x000004D5 → write that value back
  (`tools/regwrite.py`, n=1); 0x0E08 needs no write. `tools/rfread.py` reads
  more than one RF register only when RCR shows bits 6-7 in two readings a
  second apart (the slip of Dec 18). Judge recovery by the frames of the
  stick alone (`scripts/bulkcount2.py` of the capture directory of Dec 19):
  ERRATA 25.]* The tests with 0x0884/0x0E08
  and `RCR_ACCEPT_AP` (`tools/rcrwatch.py`) come after that; reload
  last. Check the [last verified module](#current-monitoring) and the
  driver actually loaded before interpreting the results.
- **A second receiver** on the AP's channel during a wedge (an ESP32 in
  promiscuous mode, or another adapter in monitor mode): do the stick's
  probe and authentication frames go out, and do the APs answer? The
  USB capture cannot tell.
- **Deliberate disconnect and reconnect at several uptimes** (about
  10 min, 1 h, 6 h and 14 h after a reload; several cycles each, same
  script, similar hour, watchdog log-only): does re-authentication fail
  once the driver has been loaded for hours? A local disconnect is not
  the same event as a beacon loss or an AP deauthentication. One cycle
  done (13 h 44 min, answered at once, Nov 30 section); a beacon loss
  and a deauth from the AP still have to be provoked on purpose.
- **A control.** Second stick on the same Pi, or this stick on another
  host. Cheapest way to split stick / host / environment.
- **Driver as suspect.** The saturating counters show rtl8xxxu does
  not service the PHY error counters on this chip; check what gain /
  false-alarm adaptation it does at all compared with rtlwifi.
- RF registers: dumped since 2026-11-25 (`tools/rfread.py`).
- **Smaller diffs dismissed without a baseline**: 0x0C14/0x0C80 (IQ
  imbalance results) and the 0x0E9x block differ wedged vs healthy and
  were called "per-run variance" with no measurement of that variance.
- **Any future register claim**: look the address up in the kernel
  drivers' register headers *first*, and diff against a control of
  equal uptime. And when a register is dismissed because "the driver
  writes it", check whether the driver writes the whole value or only
  reads-modifies-writes one field (the mistake of Nov 26, ERRATA #12).
- Nov 12 daytime: the brief reports a "zombie with valid signature"
  after the last reload. Not re-examined; "valid signature" carried no
  information, so this event is unclassified.
- **Nov 18 13:06–13:14 (observed, n=1):** beacons fell from ~9/s to
  ~1.5/s with 86 beacon losses while associated, 8051 heartbeat alive;
  recovered on its own without a reload. The first partial-RX episode
  with full passive logging. Cause unknown; the ping watchdog did not
  notice it.
- Nov 5 07:09 event: unresolved (stick-side vs AP-side).
- MAC-disable timeout during driver unload: it occurred on reloads of
  a healthy stick (e.g. Nov 12 08:51), so it is routine unload noise,
  not wedge evidence.
- RSSI H2C cycle stopped 2 min before the AP-R1 backhaul death on
  Nov 6, while the link still worked — unexplained driver behavior.

## Appendix: retracted material (Nov 10–12)

**Everything in this appendix is wrong or unsupported** and is kept
only as a record of what was published. It interprets saturating PHY
error counters as lost calibration state; see "What the retraction
changes" above. Do not implement anything described here.

### [RETRACTED] The original "short version"

> **The short version** — after 14 years of unexplained "stick stops
> working until reload" reports on RTL8188CU/8192CU hardware, this
> investigation caught, interrogated, and explained one live:
> a skipped power-state transition leaves a chip power domain
> isolated; its **RX calibration registers float to 0xFF**; the stick
> demodulates garbage while its 8051 keeps running happily. Detection:
> read `0x0DA2:8` over USB — the wedge reads all-0xFF (healthy sticks
> hold values in the low 4 bytes). Fix: reload the driver, or better,
> detect early and reload automatically. Full chain below.

### [RETRACTED] First catch: the monitor's maiden capture (Nov 10, 18:02)

Deployed 15:40, first detection 18:02 — 2 h 22 min later. Full
sequence, all on tape (evidence in the capture archive):

1. **T−34 s**: the driver writes the MAC's CAM/BSSID table — an
   index loop over 0x0670/0x0674 pairs, the data containing the
   primary AP's BSSID, plus CR (0x0100) := 0xff02 and 0x0680 := 0xcf.
   The last driver action before the wipe; RSSI polling continues
   normally after it (fw H2C alive).
2. **T−20 s … T0**: the calibration register 0x0DA6 reads all-FF
   (wiped between two 20 s polls). A *different* domain's register
   (0x0FB8, a live counter — values incrementing every poll) stays
   alive for at least another minute: **the wipe is progressive
   across power domains, not a single event**.
3. **18:02:26**: the watchdog's own minute-cycle signature check
   fires (its `0x0DA2:8` view went all-FF) → driver reload. The
   "Disabling MAC timed out" on unload is now fully explained: the
   firmware cannot complete the power-down handshake on a chip whose
   domains are already dead.
4. **18:02:49**: calmond's poll finds its fd stale (the watchdog's
   reload re-enumerated the device), captures evidence (its
   register dump hit the stale fd — fixed in v1.1 to re-find the
   device and skip double recovery), reloads again, recovered
   18:03:23. Detection-to-recovery: **34 s**.

Net: the causal chain's trigger correlation is now on tape — a
CAM/BSSID re-programming burst, then domain wipes, with the fw's
command path alive throughout. The exact domain-loss mechanism
(why a register write burst precedes domain state loss) remains the
one open link; the trap is reset for the next event.

### [RETRACTED] Detection and mitigation

The wedge signature is readable from userspace over USB with no driver
support (`tools/regread.py` in this repo; works on Linux 6.18's
changed usbfs ABI):

    sudo python3 regread.py 0DA2:8

- Healthy: the last 4 bytes hold live calibration values
  (e.g. `FF FF FF FF 8A 39 D5 31` — the first 4 may read 0xFF healthy).
- Wedged: **all 8 bytes 0xFF** — the calibration domain has lost
  state. RX is dead or dying; the 8051 and H2C still answer.

Recovery is an immediate driver reload (`modprobe -r rtl8xxxu;
modprobe rtl8xxxu` — firmware re-download re-runs calibration; the
stick recovers in under 10 s).

**Automated prevention**: the capture Pi's watchdog now checks the
signature every minute *before* the gateway ping — on all-FF it
reloads the driver and logs `CALIBRATION WIPE DETECTED`. The zombie
phase lasts days before total RX death, so early detection turns a
multi-day silent degradation into a self-healing 30-second event.
Note for implementers: after a reload, wait ~2 min before trusting the
signature again (calibration repopulates during init).

**Catch-it-live monitor**: `tools/wifi-calmond.py` (deployed on the
capture Pi as `wifi-calmond.service`) polls the signature every 20 s.
On first detection it captures evidence *before* recovering — a full
register dump and a copy of the live usbmon logs (so the wipe-moment
driver↔firmware conversation cannot rotate away) — then reloads. The
next wipe will be caught in the act; correlating its onset with the
captured USB traffic is expected to close the one inferred link in the
causal chain without any vendor input.

### [RETRACTED] Root-cause closure, causal chain, provocation, recurring-wipe mode

**Root-cause closure (Nov 10 afternoon):** the driver was reloaded
from the Ethernet path — recovery in under 10 s (auth + assoc + IP on
the first attempt), confirming a firmware-level wedge by instant
recovery. The full readable register space (0x0000–0x0FFF) was dumped
wedged, healthy-associated, and healthy-scanning
(`tools/regread.py --dump`; snapshots in
`analysis/wedge-regdump-20261110.txt` and the capture archive).
Rigorous diff (wedged vs healthy in the same scanning state, 151
differing bytes) isolates a **corrupted register cluster**: all-0xFF
wipes at 0x0DA2–0x0DA9, 0x0F80–0x0F89, 0x0F90–0x0F98, 0x0FA2–0x0FA5,
0x0FB8–0x0FBB, plus 0x0403/0x040B/0x040F stuck at 0xFF — registers
unnamed in both kernel drivers (vendor-reserved; the IQK block at
0x0E28+ shows only normal per-run calibration variance). The wiped
cluster sits in the calibration/state storage region: with invalid RX
calibration the demodulator produces the observed stuck-length garbage
frame flood, zero BSS, zero beacon interrupts — every symptom
explained. H2C mailbox remnants date the death: the last processed
command was the JOINBSSRPT(opmode=0) of the 06:52:56 roam attempt,
with EXT staging still holding the final RA_MASK high bytes (00 F0).
The progressive arc (broadcast RX first → unicast → all RX) matches a
drifting-then-wiped calibration. Next refinement, when wanted: name
the 0x0Dxx/0x0Fxx cluster via the RTL8192C datasheet or vendor
driver, and diff the recovery capture (driver reload sequence is in
the usbmon window from 15:16).

**The causal chain (final).** Every link evidenced except one strongly
inferred:

1. Roam churn drives the fw's mode/PS state engine through repeated
   transitions (proven: mailbox remnants, blip cadence).
2. A transition can be skipped or interrupted — the mode nibble
   matches so the un-drain path never runs (proven possible: emulator
   repro; the power-veto at 0x6781 is mapped code).
3. The SPS0 power-isolation asserted by the drain paths is then left
   asserted on some domain (inferred — this machinery is the only
   domain manipulator on the chip).
4. The unpowered domain's registers float to 0xFF — the calibration
   cluster (proven: wiped cluster; fw and driver both provably never
   write those addresses).
5. RX demodulates garbage: stuck-length frame flood, zero BSS
   (proven).
6. The 8051 never notices — its RAM state says "calibrated", the
   heartbeat runs, H2C answers (proven).
7. Only a firmware re-download re-runs init and restores calibration
   (proven: <10 s recovery on reload).

The remaining unknown: which power domain, and whether the ROM or
silicon performs the wipe during the interrupted transition (the boot
ROM is unreadable). A RTL8192C datasheet would name the cluster.

Operational notes: the watchdog script deliberately does nothing while
eth0 has carrier ("wired link up, then WiFi isn't the problem") — with
the cable in, no automatic unwedge will occur; recovery when wanted =
driver reload from the Ethernet path. The stick stays wedged by choice
(preserved specimen); capture and heartbeat monitoring continue.

**Provocation experiment (Nov 11, 23:00–00:00): clean negative.**
40 connect/disconnect cycles (one CAM/BSSID re-programming each, the
operation seen 34 s before the first wipe) — 40/40 associations
succeeded, zero wipe detections, monitors idle throughout. The
CAM-write burst is therefore substantially decoupled from causation:
it was most plausibly the last ordinary driver activity before an
independently timed failure. The surviving hypothesis is firmware-
autonomous timing — the PS/state-engine transitions on the ~2–3 h blip
cadence observed on Nov 9 — which host-side activity neither triggers
nor prevents. Passive capture with the v1.2 kit remains the path; each
natural incident now yields a full pre-reload register snapshot.

**Nov 11–12: recurring-wipe mode + two detector blind spots found
and fixed.** Starting 15 minutes after the 40-cycle provocation ended
(Nov 11 00:15) and running ~31 h at a remarkably regular **~85-minute
period**, the stick entered a recurring-wipe mode: 21 signature fires,
each caught by the watchdog and recovered by reload. At ~07:27 Nov 12
the wipes stopped — leaving a *zombie* state: RX dead (0 BSS on scan)
with the calibration signature still valid and the 8051 heartbeating.
**The signature marks the end stage, not the onset** — RX dies before
0x0DA6 wipes. Two monitoring gaps surfaced and were fixed: (1) calmond
kept a stale USB fd after each reload and read 0xEA (= "healthy") —
now reopens the device every poll; (2) the watchdog's gateway ping
succeeded over the Ethernet lifeline, masking WiFi death (12 h outage)
— now pins the ping to wlan0 when eth0 carries. Open questions: what
triggered the recurring mode (the provocation's proximity is
suspicious), and why it stopped. A 120-cycle provocation remains the
planned next stress test.
