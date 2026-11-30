# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

Revised 2026-11-30 11:15 (end of the daily run). Read the journal entry of
Nov 30 first: several items were started, corrected or postponed there.

1. **Wedge run playbook** (when the hourly check starts `doorpi-agent@wedge`).
   - No sudo (`ssh doorpi sudo -n true` fails): you can read no register and
     cannot reload. Push once (priority 4) pointing at `WAITING.md`, write
     the journal, end. Nothing else is possible; WiFi stays down until the
     user acts.
   - With sudo, in this order. Evidence before any recovery.
     a. Interrogate with the template
        `~/wedge-captures/20261128-0051-wedge/remote-interrogate.sh` into
        `~/wedge-captures/<date>-wedge/`. Add `0884:4 0E08:4 04E8:2 0484 001D
        0608:4 0610:6 0618:6 06A0:6 0522 0100:2` (REG_FPGA0_ANALOG2,
        REG_TX_AGC_A_CCK1_MCS32, two unnamed, REG_INIDATA_RATE_SEL, byte 1 of
        REG_RSV_CTRL, REG_RCR, REG_BSSID, REG_MACID, REG_RXFLTMAP, REG_TXPAUSE,
        REG_CR; names in rtl8xxxu_regs.h).
     b. USB fingerprint: `sudo tail -n 300000 /var/log/usbmon-wifi.log > /tmp/usbmon-tail.txt`,
        then `python3 -I scanstats.py /tmp/usbmon-tail.txt` and
        `python3 -I cwtally.py /tmp/usbmon-tail.txt 0884:4 0E08:4` (the tools are
        in `~florian/wedge-tools/`, no root needed to copy them there with scp).
        Known wedge: `probe_req_sent` > 0 and no `rx_uc` at all.
        If `rx_uc` is above 0, it is not the known wedge: stop and look.
     c. **W1 (0x001D = 0x31) is withdrawn.** The healthy stick reads 0x21 too
        (Nov 30 06:17 and 09:15), so it is not a marker. Never write it.
     d. **W1' (new): the driver's values back.** Only if 0x0884 reads 0x00000400:
        `sudo python3 -I /home/florian/wedge-tools/regwrite.py --write 0884:4=000004D5 --expect 00000400 --log /var/log/wifi-regwrite.log`,
        then watch 90 s (`sudo journalctl -k --since -2min | grep -E "send auth|authenticated"`,
        `/usr/sbin/iw dev wlan0 link`). If nothing changed and 0x0E08 reads
        0x0180xxxx, write `0E08:4=0390YY2A` where YY is the byte the driver
        wrote for the channel (the byte at 0x0E09 as read: 28 or 2A).
        Question: does authentication proceed after these writes, without a
        reload? Wrong if still unanswered with the values read back. These
        values were also present four hours before the Nov 25 wedge with the
        link working, so they need not be the fault — which makes the test
        cheap to fail and worth making.
     e. **W2, RCR bit 0** (RCR_ACCEPT_AP, "Accept all unicast packet") if W1'
        changed nothing:
        `sudo python3 -I /home/florian/wedge-tools/rcrwatch.py --seconds 60 --log /var/log/wifi-regwrite.log`
        then b) again and the journal. Question: do unicast frames (probe and
        authentication responses) arrive once the MAC's own-address filter is
        bypassed? Wrong if still no `rx_uc`. The driver's next RCR write ends
        the effect; the tool restores nothing.
     f. Recover: `sudo modprobe -r rtl8xxxu; sleep 3; sudo modprobe rtl8xxxu`;
        up to 3 min; if still not connected, reboot the Pi. Copy
        `/var/log/wifi-regwrite.log` into the capture directory.
   - Also copy `/var/log/wifi-calmond/markers.log` (the register watcher's
     log) and `/var/log/wifi-calmond/controls/dump-*.txt` (the healthy
     snapshots): together they show whether and when 0x0884, 0x0E08 and
     0x001D changed before the onset — the question of item 2. Compare the
     wedged dump with the last healthy dump of the same session
     (`tools/regcmp.py`). If the watcher is not running
     (`systemctl is-active wifi-regwatch`), restart it as in STATE.md.
   - ask-opus before any result of this playbook is published or pushed.
2. **Let the healthy session run undisturbed and see when 0x0884 and 0x0E08
   change.** Question: in a session that is healthy now (driver's values
   at 19.5 h on Nov 30), do these registers change at some point, and if
   so, how long before a wedge, and with what in the journal at that
   second? On Nov 25 they had changed by at most 14.2 h after the load and
   the wedge came about four hours later; today's session had not changed
   at 19.5 h. Nothing here can be read from archives: it needs the watcher.
   Data: `markers.log` (once a second), the snapshots every 3 h, the health
   log, the journal. Wrong if a wedge comes and the watcher shows the
   driver's values right up to it (then they change at the onset or after,
   which is also an answer). **No register writes, no provoked link
   events, no reload** until the natural wedge or, if none comes, a session
   of 48 h (the Nov 28 wedge came at 48.5 h) — from 2026-12-01 16:00 on,
   the next run may go on with items 3 and 4.
3. **Provoked link events on a long-loaded driver.** Scripts are installed
   on the Pi (`/usr/local/sbin/exp-rxblind.sh`, `exp-txstarve.sh`,
   `linkmon.sh`; sources in `tools/`): a beacon loss (RX filters closed
   for 10 s, then reopened) and a deauth from the AP (the host's
   transmissions blackholed until it comes; also gives the AP's inactivity
   timeout). Questions: does the reconnect work; do the registers change at
   the link event (on Nov 6 0x0884 changed at the beacon stop)? Run each
   under `sudo systemd-run --unit=wedge-exp-N --wait --collect
   -p StandardOutput=append:/tmp/exp-N.log ...` with a `linkmon.sh` unit
   alongside. Never tested on hardware. If the stick does not reconnect,
   item 1 applies.
4. **Register writes on the healthy stick** (`/usr/local/sbin/exp-regval.sh`):
   does traffic stop while 0x0884 reads 0x00000400 (then 0x0E08 with the
   wedged bytes), and does it return when the driver's values are written
   back? Since the Nov 25 capture shows four hours of working link with
   these values, expect nothing; run it once item 2 is decided. The first
   write of a register by these tools on hardware: start with a write of
   the value that is already there and check the log line and the
   read-back.
5. **Independent sniffer.** Question: do the stick's frames reach the air
   while wedged, and do the APs answer? The USB capture cannot tell: it has
   no frame types, the host gets no TX status on this chip, and a faulty
   read path would look the same as changed registers. Firmware and
   collector exist since 2026-11-30 (`tools/esp32-sniffer/`,
   `tools/snifferd.py`) but were never built: blocked on "Setup requests"
   in STATE.md. Then: build and test on homesever, collect a healthy
   baseline with the stick associated, and only then ask the user to plug
   the board in near the router (WAITING.md).
6. **Onset statistics:** with the v2.2 snapshots, collect the journal around
   each onset. Count over events, not one. Known so far: Nov 25 began with
   an AP deauthentication (reason 4) and the first auth attempt in the same
   second failed; Nov 28 began between two 30-s samples.
7. **Wedge frequency:** count onsets per week now that nothing reloads
   automatically. Since Nov 25: two in four days.
8. **The :05/:35 ping failures of the reload era** have not recurred in the
   log-only era (about 20 h by Nov 30 10:14). Before reading anything into
   the pattern, check it against periodic jobs on the Pi and the router.
9. **Firmware reading to document (unreviewed).** Read from the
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
