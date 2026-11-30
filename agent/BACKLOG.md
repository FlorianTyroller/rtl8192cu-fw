# Experiment backlog (top = next)

Each item: question, what result would disprove the idea, how.

Revised 2026-11-30 10:15 (morning of the daily run). Items 1–3 are being
worked on in that run after 16:00; the journal of Nov 30 says what came
of them — read it before repeating anything.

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
        REG_CR; names in rtl8xxxu_regs.h). The first two read 0x000004D5 and
        0x0390xx2A on the healthy stick and 0x00000400 and 0x01802 8xx in every
        wedged dump so far (wedge.md, Nov 30 section).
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
        reload? Wrong if still unanswered with the values read back. Whatever
        the Nov 30 journal says about this step on the healthy stick: on a
        wedged stick it has not been tried.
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
        log): it shows when 0x0884, 0x0E08 and 0x001D last changed, to the
        second, relative to the link event. If the watcher is not running
     (`systemctl is-active wifi-regwatch`), restart it as described in
     STATE.md.
   - ask-opus before any result of this playbook is published or pushed.
2. **Registers 0x0884 and 0x0E08** (wedge.md, Nov 30 section). Questions: do
   they change before the link fails or after it; does writing the wedged
   values into the healthy stick stop its traffic; does writing the driver's
   values into a wedged stick recover it; do they hold other values or read
   back wrongly. Watcher: running. Writes on the healthy stick: planned in
   the run of Nov 30 after 16:00.
3. **Trigger types not yet provoked**: a beacon loss on a long-loaded driver
   (blind the RX filter for 10 s: RXFLTMAP0/2 = 0, then FFFF) and a deauth
   from the AP (starve the host's transmissions with `ip rule` blackhole
   routes until the AP deauths; gives the AP's inactivity timeout). Planned
   in the run of Nov 30 after 16:00.
4. **Independent sniffer.** Question: do the stick's frames reach the air
   while wedged, and do the APs answer? The USB capture cannot tell: it has
   no frame types, the host gets no TX status on this chip, and a faulty
   read path would look the same as changed registers. Firmware and
   collector exist since 2026-11-30 (`tools/esp32-sniffer/`,
   `tools/snifferd.py`) but were never built: blocked on "Setup requests"
   in STATE.md. Then: build and test on homesever, collect a healthy
   baseline with the stick associated, and only then ask the user to plug
   the board in near the router (WAITING.md).
5. **Healthy register dumps at long uptime** (none later than 16.6 h after a
   driver load exists): a full dump every 3 h on the healthy stick, read-only.
6. **Onset statistics:** with the v2.2 snapshots, collect the journal around
   each onset. Count over events, not one. Known so far: Nov 25 began with
   an AP deauthentication (reason 4) and the first auth attempt in the same
   second failed; Nov 28 began between two 30-s samples.
7. **Wedge frequency:** count onsets per week now that nothing reloads
   automatically. Since Nov 25: two in four days.
8. **The :05/:35 ping failures of the reload era** have not recurred in the
   log-only era (about 20 h by Nov 30 10:14). Before reading anything into
   the pattern, check it against periodic jobs on the Pi and the router.
