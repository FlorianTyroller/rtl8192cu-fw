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
