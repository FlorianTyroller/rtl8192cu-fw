---
title: "The wedge investigation"
redirect_from:
  - /analysis/wedge.md
---

# The wedge investigation

> **Dec 1, daily run — the wedge's trigger is one of several wrong
> register reads by the driver (see the section "Dec 1, daily run").** Six
> such reads are known from the captures, Nov 6 to Dec 1, five of them in
> one driver session. Four happened while the link was working and it went
> on working; the fifth, on Dec 1, put 0xF400B into
> `RF6052_REG_MODE_AG` and started the wedge; the sixth fell at the start
> of the Nov 6 outage. In each, something had delayed the driver's
> sequence just before (four times a mailbox read made by the
> rate-adaptation work item in another thread), and each fell while a
> scan was on channel 11 or 12 (review 3). Repeating the bus pattern
> from user space 54,000 times gave no wrong read. The mechanism is not
> known: the stick answering with stale data, or the host returning the
> driver's buffer content from before the read; the controls that would
> decide are named in the section. A wrong read of Nov 29 21:15, harmless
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
> clean. Two independent reviews; evidence in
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
>
> **A root cause published here on Nov 10 ("calibration register
> wipe") was wrong and is retracted.** The registers it was built on
> (0x0DA2–0x0DA9, 0x0F80+) are saturating PHY error counters, not
> calibration storage. **Do not use `0x0DA2:8` all-0xFF as a wedge
> signature and do not reload on it** — it only means the stick has
> been up for about an hour. The retracted text is kept, clearly
> marked, in the [appendix](#appendix-retracted-material-nov-1012);
> see also [ERRATA](ERRATA.md) #11.

The RTL8188CU/8192CU family has a long-standing field problem: the
stick silently stops passing traffic and only a driver reload (firmware
re-download) recovers it. This document records the investigation:
the capture setup, the captured events, the emulator evidence, and the
standing discriminators. Factual firmware documentation lives in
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
  box. It runs the stick as its only network link, a watchdog service
  (gateway ping every ~90 s; 3 consecutive failures → driver reload,
  10 → reboot), and a usbmon capture service writing all USB traffic
  to `/var/log/usbmon-wifi.log` (rotated; ~15 min granularity after
  the rotation fix, roughly 2 h of history).
- **Radio environment**: one primary AP (an ISP router,
  the gateway, with the Pi 10 cm beside it) and two same-SSID mesh
  repeaters. BSSIDs used below are pseudonyms; the real values are
  deliberately not published:
  - **AP-P** `AA:00:00:00:00:01` — primary AP / gateway
  - **AP-R1** `AA:00:00:00:00:02` — repeater 1 (auth-flaky in every
    observed event; one 13-minute backhaul outage)
  - **AP-R2** `AA:00:00:00:00:03` — repeater 2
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
  bits 12–14, without a reload.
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

### Exposure: mailbox reads inside channel changes, by the channel the scan was on (not reviewed)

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

## Current monitoring

- **`wifi-modeag-log`** (transient unit on the Pi since 2026-12-01
  02:30, log-only, `tools/modeaglog.py`): follows the usbmon capture and
  logs every change of bits 12–19 of RF 0x18 as the driver's channel
  writes carry them, plus the link state, to
  `/var/log/wifi-calmond/modeag.log`. It never opens the stick. Gone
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
  when the file is above 20 MB; 8 rotated files are kept (60–90 min of
  capture each on Nov 29). Only the first 32 bytes of each transfer are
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
  Gone after a reboot, like the controls.

## Verdict so far

- **Dec 1, daily run (observed):** six times, in about 16 h of captured
  time, the driver read a register wrong inside a channel change of a
  scan, each time after something had delayed its sequence (four times a
  mailbox read of the rate-adaptation work item): four while the link
  went on working, one at the start of the Nov 6 outage, and one that
  started the Dec 1 wedge. One of the four (Nov 29) cleared bits 12–14 of
  RF 0x18. All six fell while the scan was on channel 11 or 12 (review
  3); whether that means anything is open (exposure table in the Dec 1,
  daily run section, not reviewed). The bus pattern alone did not
  reproduce it from user space (54,000 pairs). Whether the stick or the
  host's handling of the driver's register buffer produces the wrong data
  is not known.
- **Dec 1 (observed):** a wedge was undone without a driver reload by
  writing one RF register: clearing bits 12–19 of `RF6052_REG_MODE_AG`
  restored the link within seconds (n=3 on one stick in one evening). In
  the natural event those bits were set by the driver's read-modify-write
  after a wrong readback. On the healthy stick, values with bits 14, 16
  and 17 set make every transmission go unanswered. Open: what produces
  the wrong readback, why the bits matter, and the Nov 10 and Nov 25
  wedges, which had clean values there (Dec 1 section).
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
  marker; 0x0E08 did not change in the Dec 1 wedge — Dec 1 section.]*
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

- **The mechanism of the wrong reads** (Dec 1, daily run section): two
  hypotheses and their deciding controls are named there. Until one is
  run, every wedge may be one wrong read away: on a channel change whose
  readback of RF 0x18 comes back with bits 12–19 outside the healthy range
  (0x00 in the healthy session of Dec 1; 0x07 right after a reload).
- **The seventh case** (Dec 1 07:13) cannot be told from lost capture
  lines (review 3) and is not counted; the 34 "other channel" readbacks
  of the wedged hours were not checked one by one — some may be wrong
  reads too.
- **Why all six fell while the scan was on channel 11 or 12** (Dec 1,
  daily run section): the exposure table is unreviewed and small; count
  it over every healthy capture first.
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
  0x0E08 did not change. Neither is a marker (ERRATA #14).
- **RF6052_REG_MODE_AG bits 12–19** (Dec 1 section): what produces the
  wrong readback; which of bits 14, 16, 17 matter; whether a provoked
  state persists; other sticks and uptimes; why the healthy value of
  bits 12–14 went from 7 to 0 on Nov 29 without a reload. The log-only
  follower on the Pi (`wifi-modeag-log`) records every change in the
  healthy session; after 24 h its log gives the healthy range before
  any automatic repair is considered.
- **Router log** for each onset (all three APs), since the stick's own
  onset evidence was lost on Nov 28.
- **On the next real wedge** (playbook in `agent/BACKLOG.md`):
  evidence first; read RF 0x18; if its bits 12–19 hold anything but the
  healthy values, write the register back with bits 12–19 cleared
  (`tools/rfwrite.py`) and watch 90 s. The tests with 0x0884/0x0E08 and
  `RCR_ACCEPT_AP` (`tools/rcrwatch.py`) come after that; reload last.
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
