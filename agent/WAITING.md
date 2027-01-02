# Waiting for the user

Five things are open from the pushes of Dec 16, Dec 24, Dec 25, Dec 27, Dec 28, Dec 31, Jan 1 and
Jan 2.
None
needs an answer for the Pi to work, and all are cheap.

- **What happened at about 23:06 on Dec 30 (Wednesday), and did anything on the home WiFi get
  switched off, unplugged or restarted that evening?** (asked Dec 31, with the day's push.) The
  Pi stopped writing at 23:06 and its kernel started again at 23:10:30, the fifth time without a
  clean shutdown. Two things changed around it: the router's answer to the Pi's pings failed nine
  times that afternoon and evening (13:31 to 21:17; the cable link to the router stayed up),
  after days without one; and the hourly burst of frames that the stick had received for weeks
  (about 1,400 KB in two seconds, every hour at about :29) has not reached it since: the last one
  at 22:28, the one of 20:29 already missing. *(Jan 1: that burst is back. It returned at 13:28
  of Dec 31, was away again for 13 hours, and came in every hour of Jan 1 from 05:29 to 19:29,
  not at 20:29. So nothing was switched off for good; the question about the device with the
  hourly job stands.)* *(Jan 2: the frames are seen now. As the Pi receives them, their sender
  address is that of the router's access point and their receiver address is the Pi's WiFi
  address: about 1,000 to 1,700 identical frames of 1,500 zero bytes each, in 6 to 10 s, which the
  Pi drops as malformed. So they are the router's own doing, or something it sends under its own
  address, not a device of yours behind it. The question is now whether the router has a function
  that measures or probes a WiFi client hourly (a mesh or WLAN optimisation, a repeater test): if
  you know its name or see a setting for it in the router's menu, a line would name the sender.
  On Jan 2 it came in every hour from 04:28 to 15:28 and in none of the hours from 20:29 to
  03:29 before.)* "I unplugged or restarted something" (what, and
  when) would explain the stop and perhaps the end of the burst; "power blip or fuse" the same
  for both; "nothing" leaves the stop unexplained. If you know which of your devices does
  something hourly at about half past the hour (a scheduled job, a sync, a speed test), a line
  would say where to look for the burst. What I will do with a line in the inbox: start an inbox
  run and put the answer next to the observations in wedge.md ("Dec 31").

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

- **Was anything moved or switched on near the router, or does something run on a schedule
  there?** (asked Dec 25 and Dec 26; rewritten Dec 29: the earlier text stated more than was
  shown.) The signal the Pi receives from the router's beacons steps between about -34 and
  -50 dBm, in blocks of one to eight hours: mostly strong on Dec 24 and 25, weak from Dec 26
  11:54 to Dec 27 13:27, strong until Dec 28 01:27, then weak at night (01:27 to 05:37 on
  Dec 28, 01:37 to 04:27 on Dec 29) and in the afternoons. What is shown: the reported level of
  the beacons and the slow broadcasts (CCK) changes; that of the Pi's own data frames changes
  little (medians within 4 dB); the other networks' scan values move by little; one module
  reload of the stick's driver was followed by the same weak reading in the station's signal
  (one scan right after it read strong, so the reload shows nothing either way). So "what the
  router sends for these frames, their path, or the stick's reception of them" is a hypothesis,
  not a result. Corrected Dec 30: the turns lay at the same clock minutes (:27 to :38) from
  Dec 24 on, and ten of the 72 turns since the logger's record began in November lie between
  01:14 and 01:54 at night, on eight days; before Dec 24 the minutes did not stand out. If you
  know of anything that runs on a schedule there (a timer, a device that wakes at about half
  past one at night, a device that joins the router's WiFi three times a day, the router's
  own routines), a line in the inbox would say where to look. What I will do with a line in
  the inbox: put the answer next to the observation in wedge.md.
- **Two things that would decide it** (asked Dec 27; the test and how to read it were fixed on
  Dec 29, before any answer, and corrected after the day's review): (a) **restart the router
  while the Pi's signal is weak** (unplug it for ten seconds; the house is offline for the two
  or three minutes the router takes to come back) and put a line "router restarted at HH:MM"
  in the inbox. **Do it between :40 and :15 of the hour, not between :20 and :40**: from
  Dec 24 on the signal became strong by itself around :27 and :37 in 8 of 12 turns (before
  Dec 24 that was 6 of 23), and a restart there would be harder to read (corrected Dec 30).
  The Pi's watchdog will probably reload the stick's
  driver once while the router is off (one check a minute, a reload after three failures): that
  is logged and does not spoil the reading, as the logger writes the signal all the time. Plug
  it back in after ten seconds and leave it on: an outage of five checks or more makes the
  watchdog swap the driver (a repair run of about 25 minutes). **How to read it:** outside
  those minutes the signal turned strong by itself four times in the 71 hours of weak signal
  from Dec 24 to 30 (about 9 in 1,000 for one ten-minute window; corrected Dec 30). So:
  strong within ten minutes after the restart, three times in three different
  weak blocks, speaks for the router's state; weak until :20 after each of three restarts drops
  "a restart clears it", and the path or the stick stay. One restart alone tells little.
  (b) **A second receiver next to the Pi** for a change of the signal: a phone app that logs
  the beacon's strength, or the ESP32 board with a small firmware (needs the permission
  below). If the phone sees the drop at the same second, it is the router or the path; if not,
  the stick.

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
run's own reload of Dec 27 08:56 (71.2 hours counted of 71.6: 0 wrong reads by the tool's rules; the reload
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
