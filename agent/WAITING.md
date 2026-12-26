# Waiting for the user

Three things are open from the pushes of Dec 16, Dec 24, Dec 25 and Dec 26. None needs
an answer for the Pi to work, and all are cheap.

- **Was anything moved or switched on near the router, or is something standing in
  front of it?** (asked Dec 25, with the day's push; Dec 26: it went on all day). The signal
  the Pi receives from the router steps between about -34 and -50 dBm: weaker from Dec 24
  23:29 to Dec 25 01:27, from Dec 25 09:38 to 17:43, from Dec 26 01:37 to 05:36 and again
  from 05:50 on; the link works throughout. The router's log would tell whether it reduced
  its transmit power; only you can tell whether something stood in the way (a box, a bag, a
  lamp or a screen in front of it). What I will do with a line in the inbox ("nothing moved"
  or what it was): put the answer next to the observation in wedge.md ("Dec 25" and "Dec 26",
  daily run) and decide what to ask of the router's log. Since Dec 26 09:34 the Pi logs the
  signal of the other access points it sees; if they step together with the router's, it is
  the stick's receiver.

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
  settings between 23:29 and 01:27.)*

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
to the clean reboots of Dec 24 morning, a fourth runs from Dec 24 09:20 (its
first 47 hours counted on Dec 25 and 26: 0 wrong reads by the tool's rules).
See [STATE](STATE.md) for the incomplete comparison.

**Closed • Linux wireless report.** Florian sent the [report](../analysis/upstream.md)
on Dec 23. All four deliveries were recorded. No resend is needed.

Still open under "Setup requests" in STATE.md (not pushed again): the
PlatformIO permission for the ESP32 sniffer, and since Dec 23 the
question whether the Pi's wifi-watchdog should keep replacing the tested
driver during an outage of the router (mentioned in the push of that day).
