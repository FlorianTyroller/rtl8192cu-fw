# Waiting for the user

One thing is open from the pushes of Dec 16. It does not need an answer for
the Pi to work, and it is cheap.

1. **The router's event log for Dec 16 and Dec 23** (asked Dec 16, about
   10:00; Dec 23 added by the wedge run of that day). Dec 16: in the night
   the router's cable link to the Pi dropped four times (03:45:34 to
   03:46:21) and its WiFi came back on channel 1 (channel 11 before): it
   probably restarted, and why is not known (a nightly update or restart
   would fit). Dec 23: at 16:24:04 the Pi's cable link to the router dropped
   and the stick lost its access point in the same second; the router
   answered again at 16:34, its access point then on channel 11. Meanwhile
   the Pi's own watchdog replaced the tested driver by the vendor driver,
   and the Pi rebooted at about 16:43 without a clean shutdown. What I will
   do with the exports (Systemmeldungen of both days, through photodrop
   "Upload any file" or as before): read whether the router restarted or
   updated at about 03:45 on Dec 16 and at about 16:24 on Dec 23, copy the
   files to `~/wedge-captures/20261216-0830-daily/` and
   `~/wedge-captures/20261223-1708-wedge/`, and put the answers into
   wedge.md ("Dec 16" and "Dec 23, wedge run": the sentences "why is not
   known" and "consistent with a router restart"). The earlier exports
   showed the log has holes; it cannot decide the beacon dips (Dec 6), so
   nothing else is asked of it. Optional: if you know why the Pi rebooted at
   about 16:43 on Dec 23 (power, a reset by hand), a line in the inbox
   would close that question as well.

**Closed • A/B nights.** The opt-out window ended Dec 17. The stock
driver ran in one session until Dec 20, when the local alignment
build was restored. The Dec 21 and 22 collections are missing. The
alignment build's first session ended on Dec 23 at 16:28, by the Pi's
watchdog during an outage of the router; a second session runs from
17:34 of that day. See [STATE](STATE.md) for the incomplete comparison.

**Closed • Linux wireless report.** Florian sent the [report](../analysis/upstream.md)
on Dec 23. All four deliveries were recorded. No resend is needed.

Still open under "Setup requests" in STATE.md (not pushed again): the
PlatformIO permission for the ESP32 sniffer, and since Dec 23 the
question whether the Pi's wifi-watchdog should keep replacing the tested
driver during an outage of the router (mentioned in the push of that day).
