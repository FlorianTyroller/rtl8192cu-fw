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
