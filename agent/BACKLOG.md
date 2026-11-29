# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

1. **Evaluate the Nov 29–30 healthy controls** (after 2026-11-30 16:00).
   Question: do 0x001D = 21 or RF 0x07 = 4A400 ever appear on a healthy
   stick (long uptime, ~1 h disconnected and scanning)? If yes, they are
   state, not wedge markers. Data: `/var/log/wifi-calmond/controls/` on the
   Pi; compare with `~/wedge-captures/*/interrogation/`. Review with
   ask-opus before writing any marker claim.
2. **Next wedge: staged recovery ladder** instead of a plain reload, one
   step at a time, re-checking auth after each: (a) RF re-init (rewrite
   the radio init table / LCK) ; (b) baseband reset; (c) firmware
   re-download only; (d) full reload. Records which layer holds the
   fault. Needs a write path in `tools/regread.py` (build and test it on
   a healthy stick first; register writes are allowed).
   Acceptance criteria for the write path: it refuses 0x0030–0x0037
   (REG_EFUSE_CTRL / REG_EFUSE_TEST) and 0x00CF with an error, tested;
   it logs every write (address, old value, new value, time).
3. **Does TX reach the air while wedged?** Without a sniffer: during a
   wedge, send frames and look for any AP reaction (ACKs show up as TX
   status in the driver / usbmon interrupt-in; mac80211 tx status
   counters). Plan the measurement on a healthy stick first.
4. **Onset statistics:** with the v2.2 snapshots, collect the journal
   around each onset (roam? deauth reason? rekey at :35?). Count over
   events, not one.
5. **Wedge frequency:** count wedges per week now that nothing reloads
   automatically (Nov 12–25 data is unusable, see wedge.md).
