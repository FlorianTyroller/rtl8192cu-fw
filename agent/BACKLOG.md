# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

1. **Wedge run playbook** (when the hourly check starts `doorpi-agent@wedge`).
   Likely first case: the `disc` control of 2026-11-30 04:00 reconnects at
   about 05:09, after 13.5 h of driver uptime. Whether that re-authentication
   works is an open experiment (it is the deciding control for the idea "a
   reconnect on a long-loaded driver fails"). Both outcomes go into the
   journal; a failed one cuts the controls short, say so.
   - No sudo (`ssh doorpi sudo -n true` fails): you can read no register and
     cannot reload. Push once (priority 4) pointing at `WAITING.md`, write
     the journal, end. Nothing else is possible; WiFi stays down until the
     user acts.
   - With sudo, in this order. Evidence before any recovery.
     a. Interrogate with the template
        `~/wedge-captures/20261128-0051-wedge/remote-interrogate.sh` into
        `~/wedge-captures/<date>-wedge/`. Add `001C:4 001D 0608:4 0610:6
        0618:6 06A0:6 0522 0100:2` (REG_RSV_CTRL and REG_RF_CTRL, REG_RCR,
        REG_MACID, REG_BSSID, REG_RXFLTMAP, REG_TXPAUSE, REG_CR; names in
        rtl8xxxu_regs.h).
     b. USB fingerprint: `sudo tail -n 300000 /var/log/usbmon-wifi.log > /tmp/usbmon-tail.txt`,
        then `python3 -I scanstats.py /tmp/usbmon-tail.txt` (usbstats.py must
        be alongside; `scp tools/scanstats.py tools/usbstats.py tools/regread.py
        tools/regwrite.py tools/rcrwatch.py doorpi:wedge-tools/` needs no
        root). Known wedge: `probe_req_sent` > 0 and no `rx_uc` at all.
        If `rx_uc` is above 0, it is not the known wedge: stop and look.
     c. **W1, register 0x001D** (21 in every wedged dump, 31 after a reload;
        bit 4 unnamed; the only register that differs). Only if it reads 0x21:
        `sudo python3 -I /home/florian/wedge-tools/regwrite.py --write 001D=31 --expect 21 --log /var/log/wifi-regwrite.log`
        then watch 90 s (`sudo journalctl -k --since -2min | grep -E "send auth|authenticated"`,
        `iw dev wlan0 link`). Question: does authentication proceed after
        this one write? Wrong if still unanswered with read-back 0x31.
        Never write another value there: bit 0 is the 8051 reset
        (`rtl8xxxu_reset_8051`).
     d. **W2, RCR bit 0** (RCR_ACCEPT_AP, "Accept all unicast packet") if W1
        changed nothing:
        `sudo python3 -I /home/florian/wedge-tools/rcrwatch.py --seconds 60 --log /var/log/wifi-regwrite.log`
        then b) again and the journal. Question: do unicast frames (probe and
        authentication responses) arrive once the MAC's own-address filter is
        bypassed? Wrong if still no `rx_uc`. The driver's next RCR write ends
        the effect; the tool restores nothing.
     e. Recover: `sudo modprobe -r rtl8xxxu; sleep 3; sudo modprobe rtl8xxxu`;
     up to 3 min; if still not connected, reboot the Pi. Copy
     `/var/log/wifi-regwrite.log` into the capture directory.
   - Tools: `tools/regwrite.py` (refuses the eFuse/EEPROM registers in code,
     logs every write; tests `tools/test_regwrite.py`) and `tools/rcrwatch.py`
     (`tools/test_rcrwatch.py`). They have never touched hardware: the first
     real use is c); check the log lines and the read-back.
   - ask-opus before any result of this playbook is published or pushed.
2. **Evaluate the Nov 29–30 healthy controls** (after 2026-11-30 16:00).
   Question: does 0x001D ever read 21, or RF 0x18 bits 12–14 take other
   values, on a healthy stick at long uptime and after a long disconnect?
   Data: `/var/log/wifi-calmond/controls/` on the Pi (reads at :17 every
   3 h; the `disc-*` files of the 04:00 control), compare with
   `~/wedge-captures/*/interrogation/`. If 21 appears healthy, it is state.
3. **Deliberate disconnect and reconnect at several uptimes** (after Nov 30
   16:00; watchdog is log-only). Question: does re-authentication fail once
   the driver has been loaded for hours? Cycles at about 5 min, 1 h, 6 h and
   14 h after a reload; record in usbmon whether unicast frames follow the
   probe requests after reconnecting. If every cycle reconnects, the idea is
   wrong and the wedge needs an AP-side or beacon-loss trigger. Deploy
   `tools/rfread.py` first so repo and Pi match again.
4. **Independent sniffer.** Question: do the stick's frames reach the air
   while wedged, and do the APs answer? The USB capture cannot tell: it has
   no frame types, and a broken own-address match would also hide the ACKs.
   Cheapest: an ESP32 in promiscuous mode on channel 11 logging frames from
   the stick with RSSI, and the AP's replies. Needs firmware (build first,
   test on homesever) and the user to plug it in near the router: ask only
   when it is ready (WAITING.md).
5. **Onset statistics:** with the v2.2 snapshots, collect the journal around
   each onset. Count over events, not one. Known so far: Nov 25 began with
   an AP deauthentication (reason 4) and the first auth attempt in the same
   second failed; Nov 28 began between two 30-s samples.
6. **Wedge frequency:** count onsets per week now that nothing reloads
   automatically. Since Nov 25: two in four days.
