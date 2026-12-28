# Waiting for the user

Four things are open from the pushes of Dec 16, Dec 24, Dec 25, Dec 27 and Dec 28. None needs
an answer for the Pi to work, and all are cheap.

- **What happened at about 15:30 on Dec 27 (Sunday)?** (asked Dec 28, with the day's push.) The Pi
  stopped writing at 15:30:46 and started again at 15:33:20 without a clean shutdown, and the home
  WiFi changed from channel 11 to channel 6 in the same four minutes. Three answers each tell
  something: "Pi unplugged" makes the reset register's reading of that boot the power-on reference
  (asked for since Dec 24); "router restarted" or "power cut" explains the channel and makes one
  cause for both likely; "neither" leaves both unexplained. A line in the inbox starts an inbox
  run. If the router can be set back to channel 11, the sessions stay comparable with those before
  Dec 27; on channel 6 the stick receives about 6 of the access point's beacons a second instead
  of 9 and logs beacon losses. Either way the Pi works, and the sessions on channel 6 are recorded
  as their own.

- **Was anything moved or switched on near the router, or is something standing in
  front of it?** (asked Dec 25 and Dec 26; renewed Dec 27 with what the day showed.) The
  signal the Pi receives from the router steps between about -34 and -50 dBm: strong from Dec
  26 09:37 to 11:53, weak otherwise since Dec 25 (and weak since Dec 26 11:54). What is known
  since Dec 27: only the router's beacons and its slow broadcasts are affected; its fast data
  frames to the Pi arrive as strongly as before, other networks' beacons are unchanged, and
  reloading the stick's driver did not help. So it is what the router sends for those frames,
  their path, or the stick's reception of them. What I will do with a line in the inbox
  ("nothing moved" or what it was): put the answer next to the observation in wedge.md ("Dec
  25" to "Dec 27", daily run).
- **Two things that would decide it** (asked Dec 27, with the day's push; each a minute or
  two, neither urgent): (a) **restart the router once while the Pi's signal is weak** (unplug
  it for ten seconds; two or three minutes offline) and put a line "router restarted at HH:MM"
  in the inbox. If the signal is strong afterwards, it was the router's state; if it stays
  weak, the path or the stick. Keep the restart under two minutes: while the router is off the
  Pi's watchdog reloads the driver after three failed checks (a longer outage costs a repair
  run of about 25 minutes). (b) **A second receiver next to the Pi** for a change of the
  signal: a phone app that logs the beacon's strength, or the ESP32 board with a small
  firmware (needs the permission below). If the phone sees the drop at the same second, it is
  the router or the path; if not, the stick.

1. **The router's event log for Dec 16 and Dec 23** (asked Dec 16, about
   10:00; Dec 23 added by the wedge run of that day). Dec 16: in the night
   the router's cable link to the Pi dropped four times (03:45:34 to
   03:46:21) and its WiFi came back on channel 1 (channel 11 before): it
   probably restarted, and why is not known (a nightly update or restart
   would fit). Dec 23: at 16:24:04 the Pi's cable link to the router dropped
   and the stick lost its access point in the same second; the router
   answered again at 16:34, its access point then on channel 11. What I will
   do with the exports (Systemmeldungen of both days, through photodrop
   "Upload any file" or as before): read whether the router restarted or
   updated at about 03:45 on Dec 16 and at about 16:24 on Dec 23, copy the
   files to `~/wedge-captures/20261216-0830-daily/` and
   `~/wedge-captures/20261223-1708-wedge/`, and put the answers into
   wedge.md ("Dec 16" and "Dec 23, wedge run": the sentences "why is not
   known" and "consistent with a router restart"). The earlier exports
   showed the log has holes; it cannot decide the beacon dips (Dec 6), so
   nothing else is asked of it. *(Dec 25, passive: an export of Dec 24-25 would
  also be read: whether the router changed its transmit power or its wireless
  settings between 23:29 and 01:27. Dec 27, passive: an export of Dec 26 would
   be read for about 09:37 and 11:53, where the signal became strong and weak
   again. Dec 28, passive: an export of Dec 27 would be read for about 15:30:
   whether the router restarted or changed its channel when the Pi stopped.)*

- **The Pi stopped three times in the night of Dec 23-24** (asked Dec 24,
  about 10:10, with the day's push). Between 22:45:56 and about 22:46:20 the
  Pi stopped writing anything, twice more within the next nine minutes while
  booting, and then ran normally from 22:55:26. It had done the same at
  16:43 on Dec 23. The stick's link and registers were healthy to the last
  record each time, and no kernel message says why: power, a hang of the
  system and storage are open. Two things only you can do, neither urgent:
  (a) **If you touched the Pi's power at about 16:43 or 22:45 on Dec 23**
  (unplugged, a power strip, a reset), a line in the inbox would close the
  question.
  (b) **One power-cycle by hand, when you pass the Pi**: unplug it from
  power for ten seconds and plug it back (WiFi and smartlights are down for
  about two minutes). Since Dec 24 a logger on the Pi records five words of
  the SoC's power-management block at every boot; one of them read
  differently after the night's last stop than after two clean reboots. What
  I will do with a line "power-cycled at HH:MM" in the inbox: start an inbox
  run, read that log, and put the power-on reference next to the other two
  in wedge.md ("Dec 24, daily run"), after a review.

**Closed • A/B nights.** The opt-out window ended Dec 17. The stock
driver ran in one session until Dec 20, when the local alignment
build was restored. The Dec 21 and 22 collections are missing. The
alignment build's first session ended on Dec 23 at 16:28, by the Pi's
watchdog during an outage of the router; a second session ran from
17:34 of that day until the Pi stopped at about 22:46, a third from 22:57
to the clean reboots of Dec 24 morning, a fourth ran from Dec 24 09:20 until the daily
run's own reload of Dec 27 08:56 (71.6 hours: 0 wrong reads by the tool's rules; the reload
was a test of the weak signal), a fifth ran from Dec 27 08:56:53 until the Pi stopped at about
15:30:46 that day (0 wrong reads by the tool's rules), a sixth runs from Dec 27 15:35 on
channel 6.
See [STATE](STATE.md) for the incomplete comparison.

**Closed • Linux wireless report.** Florian sent the [report](../analysis/upstream.md)
on Dec 23. All four deliveries were recorded. No resend is needed.

Still open under "Setup requests" in STATE.md (not pushed again): the
PlatformIO permission for the ESP32 sniffer, and since Dec 23 the
question whether the Pi's wifi-watchdog should keep replacing the tested
driver during an outage of the router (mentioned in the push of that day).
