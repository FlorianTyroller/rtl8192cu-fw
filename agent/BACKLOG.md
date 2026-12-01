# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

Revised 2026-12-01 13:25 (daily run, after its third review). Read the
"Dec 1, daily run" section of `analysis/wedge.md` first: six times, Nov 6
to Dec 1, the driver read a register wrong inside a channel change of a
scan; on Dec 1 one such read started the wedge. The mechanism is not known
(two hypotheses in item 2). The wedge playbook stays as it is (item 1).

1. **Wedge run playbook** (when the hourly check starts `doorpi-agent@wedge`).
   With sudo, in this order. Evidence before any recovery.
   a. Interrogate with the template
      `~/wedge-captures/20261201-0107-wedge/remote-interrogate.sh` (sudo -n)
      into `~/wedge-captures/<date>-wedge/`. Add
      `python3 -I /home/florian/wedge-tools/rfread.py --regs 18:19` and
      `regread.py 0840:4 0884:4 0E08:4 08B8:4`. Copy `/var/log/wifi-calmond/modeag.log`,
      `markers.log`, `controls/`, the usbmon files (all rotated ones, before
      rotation removes them) and the journal since the last good hourly check.
      `scanstats.py` on the usbmon tail: known wedge = probes sent, no `rx_uc`.
   b. What do bits 12–19 of RF 0x18 hold? (`rfread.py 18`, `regread.py 0840:4`
      = the last word the driver wrote, `modeaglog.py --once` on the live capture,
      `cwtally.py FILE 0840`.) Healthy so far: 0x00 (all of Nov 30–Dec 1) and
      0x07 (Nov 26, Nov 29 until 18:17).
   c. If they hold anything else, once the evidence is copied: read the register
      twice outside a scan (REG_RCR reads `700060ce`), then
      `sudo python3 -I /home/florian/wedge-tools/rfwrite.py --write 18=<current value with bits 12-19 cleared, e.g. 401 or 40B> --expect <current value> --log /var/log/wifi-regwrite.log`
      and watch 90 s (`iw dev wlan0 link`; `journalctl -k --since -2min | grep -E "send auth|authenticated"`).
      rfwrite refuses unless two reads agree with `--expect`.
      Expected (n=3, one stick): probe responses and authentication within
      seconds. If the link is back and 0x0884 reads 0x00000400, write
      `0884:4=000004D5` with regwrite.py (the driver's init value; it is not
      the fault). Do not reload: the session stays un-reloaded; note the load
      time in STATE.
   d. **New (Dec 1, daily run): if the bits hold a healthy value, it is a
      wedge of the Nov 10 / Nov 25 kind or another wrong read.** Before
      anything else run `python3 -I tools/readbacks.py --carry --context 16
      <rotated capture files in order>` here (fetch them first) and read
      its events: which register was read wrong in the last channel
      changes, and what delayed the driver before it. Candidates to
      restore with the tools (each once, watching 90 s): 0x0884 to
      0x000004D5 (tested: no effect on the Dec 1 wedge), 0x0E08 to
      0x03902A2A and 0x086C to 0x00282800 / 0x0838 to 0 (never tested),
      0x0824 to 0x80390004 (never tested; the Nov 25 dump read 0x80BF4000).
      Then `rcrwatch.py --seconds 60` (RCR bit 0), then reload as before.
   e. ask-opus before any result of this playbook is published or pushed.
   f. Never write 0x001D (withdrawn Nov 30).
2. **What produces the wrong reads — decide between the two hypotheses.**
   Facts: six wrong reads by the driver in about 16 h of captured time
   (four in one night; events 2–6 in one driver session), each inside a
   channel change of a scan and each after something delayed the driver's
   sequence: four times the mailbox read of the rate-adaptation work item
   (88–342 µs before, or 0.4–4.2 ms after), twice a pause of 0.38–3.5 ms
   in the driver's own sequence. All six fell while the scan was on channel
   11 or 12 (review 3 holds). A seventh case (Dec 1 07:13) is not counted:
   it cannot be told from lost capture lines (review 3).
   54,000 user-space repetitions of the bus pattern (1-byte read of 0x01CC,
   then a 4-byte read) in the quiet minutes: 0 wrong.
   Hypothesis (a): the stick answers with stale data of its register bus
   (firmware using the bus at that moment). Hypothesis (b): the host
   returns the content of the driver's register buffer from before the
   read (one 4-byte union, `priv->usb_buf`, 12 bytes behind its mutex, on a
   host without coherent DMA).
   Wrong if: (a) a driver build with its own cache-line-aligned register
   buffer still reads wrong; (b) the same stick on a host with coherent
   DMA reads wrong.
   How, in order of cost:
   (0) **Exposure table (unreviewed lead of Dec 1).** With
       `scripts/changetypes.py` (in `~/wedge-captures/20261201-0830-daily/`)
       over every healthy capture — the rotated files of the Pi before they
       are gone, `20261130-agent-run/`, `20261129-controls/usbmon-healthy/`
       — extend the table in wedge.md: mailbox reads inside a channel
       change by the channel the scan was on, and the wrong reads after
       them. Dec 1's count: channels 11–12: 5 wrong of 7; other channels:
       0 of 11 (Nov 6: 1 of 1, 0 of 5). Then ask-opus. If it holds with
       more data: is it the channel (what the stick receives there: its own
       AP's frames on 11, the same strong signals one channel up on 12) or
       the place in the scan (the last slots)? They can be told apart when
       the stick is associated on another channel.
   (0b) Count the `rtl8xxxu_config()` calls that show no write to 0x0840
       afterwards (review 3 saw four in the dumps of the six events: lost
       lines, or something else?). Same tool, small extension.
   (i) Check the 34 "other channel" readbacks of the wedged hours one by
       one (`scripts/channelevents.py` in the Dec 1 capture directory):
       each is either lost write lines or a wrong readback. The seventh
       case of Dec 1 (07:13) is of this kind until its lines are accounted
       for. More cases = better timing statistics (how long before the
       read was the stick last busy?).
   (ii) Find out whether `struct rtl8xxxu_priv` starts on a 32-byte cache
       line (it is `hw->priv` of the `ieee80211_hw`; `sizeof(struct
       ieee80211_hw)` and the allocation's alignment in the kernel
       sources; the Pi has the headers, not the sources of mac80211).
   (iii) Ask the user (STATE, "Setup requests") for a test build of rtl8xxxu
       whose register transfers use a separate, cache-line-aligned buffer
       and which logs (dynamic debug) every transfer that comes back short
       or late and every time the channel-change thread waits for the
       mutex. With it, the existing log-only followers record the same
       quantities from the outside; wrong reads that persist under it
       decide for (a).
   (iv) The user-space probe timed to the driver's channel changes (the
       helper can watch the capture for the driver's writes and fire its
       pair right after them). This can provoke a wrong read in the driver
       — only in a run that can repair a wedge (playbook 1c), with pings
       running and the capture archived first. Wrong for (a) if nothing
       wrong is read in the driver or by the probe over several hundred
       channel changes.
   (v) Firmware listing: which routines use the baseband register bus or
       the RF 3-wire interface, and when (H2C command 0x05's handler; the
       routine at 0x7D42, item 11).
3. **Finish the bit tests** (the reviewer's controls of Dec 1). All on the
   healthy stick with pings, restore in a `finally`, never without a way back:
   bits 12 and 13 alone (0x1040B, 0x2040B), bit 14 alone (0x0440B), bit 14 with
   one of bits 16/17 (0x1440B, 0x2440B), bits 16 and 17 without 14 (0x3040B).
   Hold 0xF440B for at least 10 min: does the stick stay wedged? Repeat the
   provoke-and-recover cycle at least three times at different uptimes.
   Scripts: `exp_modeag.py --bad-mask`, `exp_roundd.py` in the Dec 1 capture
   directory (copied to `~florian/wedge-tools/`).
4. **Automatic repair?** Not before `wifi-modeag-log` has run log-only for
   24 h (since 2026-12-01 02:30) and its log has been read for the healthy
   range of bits 12–19, and not without an ask-opus review. Shape: link down
   for 2 min and the last driver write of RF 0x18 carrying a value outside the
   healthy range → one logged rfwrite as in 1c; never a loop.
5. **Nov 10 and Nov 25 are not covered.** Their 0x0840 read 0x01800401 and
   0x01807401, Nov 25's RF 0x18 read 0x0740B. The wrong values of their dumps
   (0x0E08 = 0x01802809/0x0180280B, 0x0884 = 0x00000400, Nov 25 0x0824 =
   0x80BF4000) look like what the driver writes after wrong reads of
   those registers; the reads themselves are not in any capture. With the
   readbacks tool, the next such wedge will show them.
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
   the transmissions stopped.
9. **Wedge frequency:** count onsets per week now that nothing reloads
   automatically. Since Nov 25: three in six days (Nov 25, Nov 28, Dec 1).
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
   Ties in with item 2: does that routine touch the RF interface or the
   baseband bus while the driver is reading it?
12. **Capture quality.** usbmon drops about 0.36 % of its text events
   (counter 1,342,600 of 369.8 M). `cat` on a Pi 1 does not keep up at
   times. A file longer than 4096 s holds every stamp twice: a script must
   unwrap the stamp and find an event by stamp *and* data (ERRATA #17 d).
   If counts from the capture matter, say so with the numbers; a
   faster reader (binary usbmon `1b`, or reading through the binary API)
   would need a tool on the Pi — propose it under "Setup requests" before
   building it.
