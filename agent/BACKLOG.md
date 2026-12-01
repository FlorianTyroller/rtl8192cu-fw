# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

Revised 2026-12-01 03:20 (end of the wedge run). Read the journal entry of
Dec 1 and the "Dec 1" section of `analysis/wedge.md` first: the wedge of that
night (and the Nov 28 one) is marked by a wrong value in the RF register
`RF6052_REG_MODE_AG` (RF 0x18), and writing that register back restored the
link without a reload. The Nov 10 and Nov 25 wedges are not covered by it.

1. **Wedge run playbook** (when the hourly check starts `doorpi-agent@wedge`).
   With sudo, in this order. Evidence before any recovery.
   a. Interrogate with the template
      `~/wedge-captures/20261201-0107-wedge/remote-interrogate.sh` (sudo -n)
      into `~/wedge-captures/<date>-wedge/`. Add
      `python3 -I /home/florian/wedge-tools/rfread.py --regs 18:19` and
      `regread.py 0840:4 0884:4 0E08:4 08B8:4`. Copy `/var/log/wifi-calmond/modeag.log`,
      `markers.log`, `controls/`, the usbmon files and the journal since the
      last good hourly check. `scanstats.py` on the usbmon tail: known wedge
      = probes sent, no `rx_uc`.
   b. What do bits 12–19 of RF 0x18 hold? (`rfread.py 18`, `regread.py 0840:4`
      = the last word the driver wrote, `modeaglog.py --once` on the live capture,
      `cwtally.py FILE 0840`.) Healthy so far: 0x00 (all of Nov 30–Dec 1) and
      0x07 (Nov 26, Nov 29 until 18:17). Wedged: 0xF4 (Dec 1, Nov 28).
   c. If they hold anything else, once the evidence is copied: read the register
      twice outside a scan (REG_RCR reads `700060ce`), then
      `sudo python3 -I /home/florian/wedge-tools/rfwrite.py --write 18=<current value with bits 12-19 cleared, e.g. 401 or 40B> --expect <current value> --log /var/log/wifi-regwrite.log`
      and watch 90 s (`iw dev wlan0 link`; `journalctl -k --since -2min | grep -E "send auth|authenticated"`).
      rfwrite refuses unless two reads agree with `--expect`.
      Expected (n=3, one stick): probe responses and authentication within
      seconds. If the link is back and 0x0884 reads 0x00000400, write
      `0884:4=000004D5` with regwrite.py (the driver's init value; it is not
      the fault). Do not reload: the session stays un-reloaded; note the load
      time in STATE. Then look for the wrong readback: the 0x08B8 line just
      before the first bad write to 0x0840 in the capture (`rawlines.py`,
      `loggerglitch.py` in the Dec 1 capture directory), and whether the
      driver's H2C mailbox code ran in that channel switch.
   d. If they hold a healthy value, it is not the Dec 1 / Nov 28 kind: 0x0884 and
      0x0E08 back to the driver's values (expect nothing; n=1 each way), then
      `rcrwatch.py --seconds 60` (RCR bit 0), then reload as before.
   e. ask-opus before any result of this playbook is published or pushed.
   f. Never write 0x001D (withdrawn Nov 30).
2. **What produces the wrong readback** (the start of the Dec 1 and Nov 28
   wedges). Facts: in 3.3 h of capture three driver reads were wrong
   (23:10:45 RF 0x18 with the bandwidth bit clear; 23:53:21 0x0884 read 0;
   00:13:42 RF 0x18 read 0x…F4000), all in channel switches in which the
   driver's periodic H2C mailbox code also ran — about 5 % of switches.
   Wrong if wrong reads occur at the same rate in switches without the H2C code.
   How: (i) a log-only follower for the usbmon stream that counts wrong
      readbacks of 0x08B8, 0x0884, 0x0E08 per hour and notes H2C activity in
      the same switch (the logic is `loggerglitch.py`); (ii) run it over the
      archived captures (Nov 25, Nov 29 after the reload) for a base rate;
      (iii) in the firmware listing, what the 8051 does with H2C command 0x05
      (the RSSI report sent every 2.08 s) and whether it touches the RF
      interface; (iv) Nov 6: "0x0884 changed at the beacon stop" — find the
      read of that moment.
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
   0x01807401, Nov 25's RF 0x18 read 0x0740B. Is there another wrong readback
      in their captures? The driver read-modify-writes 0x0E08, 0x086C, 0x0838,
      0x0800, 0x0900, 0x0884, 0x0824, 0x0603, 0x0440 at every channel change.
      Nov 25's 0x0E08 = 0x0180280B kept bytes 3, 2, 0 of what the driver read:
      find the first read of 0x0E08 that returned 0x0180xxxx in
      `~/wedge-captures/20261125-2047-wedge/` and what followed.
6. **Why do healthy bits 12–14 of RF 0x18 read 7 after a reload and 0 later
   without one** (Nov 29: 0x0740B at 18:17, 0x0040B at 21:17)? Who changes
   them, and is that a wrong readback that happened to be harmless?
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
   Ties in with item 2: does that routine touch the RF interface while
   the driver is reading it?
