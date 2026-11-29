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
