---
title: "The wedge investigation"
redirect_from:
  - /analysis/wedge.md
---

# The wedge investigation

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
    checked for drift over hours on a healthy stick.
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
disconnect; the first attempt after the reload succeeded in each. The
sixth was reloaded in the same second. None of the 404 other episodes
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
bit 0 of `REG_RCR`, rtl8xxxu_regs.h).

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

## Current monitoring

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
  cases — a correlation, not a mechanism).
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
  54667); 0x001D was 31 in all three.

## Verdict so far

- One genuine stick-side RX wedge (Nov 10 06:53), fingerprinted live,
  **mechanism unknown**. The 8051-side suspects that were checked are
  eliminated (see the fingerprint table); nothing is established about
  baseband, RF, or the driver.
- Three live wedges now share the fingerprint. In the two with working
  reception (Nov 25, 28) nothing unicast reached the host in the USB
  capture of Nov 29 — no probe response, no authentication answer
  (n=1 wedge captured). Which side fails, transmissions not answered or
  answers dropped in the stick, is not known.
- Re-authentication failed after every beacon-loss disconnect in the
  logs (6 of 6) until a reload; after a reload the first attempt is
  answered.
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

- **Controls for 0x001D** (21 in all three wedges, 31 in every healthy
  read so far, up to 6 h of uptime): still missing at long uptime and
  after a long disconnect (running until 2026-11-30 16:00). The RF
  candidates 0x07/0x0A/0x0B are dropped (Nov 28 section).
- **Router log** for each onset (all three APs), since the stick's own
  onset evidence was lost on Nov 28.
- **On the next real wedge** (playbook in `agent/BACKLOG.md`):
  evidence first, then with `tools/regwrite.py` write 0x001D = 0x31
  (the healthy value) and, if that changes nothing, keep `RCR_ACCEPT_AP`
  set across the driver's own writes (`tools/rcrwatch.py`); reload last.
  Neither tool has touched hardware yet.
- **A second receiver** on the AP's channel during a wedge (an ESP32 in
  promiscuous mode, or another adapter in monitor mode): do the stick's
  probe and authentication frames go out, and do the APs answer? The
  USB capture cannot tell.
- **Deliberate disconnect and reconnect at several uptimes** (about
  10 min, 1 h, 6 h and 14 h after a reload; several cycles each, same
  script, similar hour, watchdog log-only): does re-authentication fail
  once the driver has been loaded for hours? A local disconnect is not
  the same event as a beacon loss or an AP deauthentication.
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
  equal uptime.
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
