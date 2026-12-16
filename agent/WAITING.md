# Waiting for the user

Two things were said to the user in the push of Dec 16 (result of the long
test). Neither needs an answer for the Pi to work; both are cheap.

1. **The router's event log for Dec 16** (asked Dec 16, about 10:00). In the
   night the router's cable link to the Pi dropped four times (03:45:34 to
   03:46:21) and its WiFi came back on channel 1 (channel 11 before): it
   probably restarted, and why is not known (a nightly update or restart
   would fit). What I will do with the export (Systemmeldungen, Dec 16,
   through photodrop "Upload any file" or as before): read whether it
   restarted or updated at about 03:45, copy the file to
   `~/wedge-captures/20261216-0830-daily/`, and put the answer into
   wedge.md "Dec 16" (the sentence "why is not known"). The earlier
   exports showed the log has holes; it cannot decide the beacon dips
   (Dec 6), so nothing else is asked of it.

2. **A week of A/B nights, opt-out** (said Dec 16, about 10:00). From the
   daily run of Dec 17 I plan to load the *unmodified* driver on two
   nights (Dec 17-18 and Dec 19-20) and the patched one on the nights
   between, to measure how often the unmodified one reads wrong and wedges
   in today's conditions (the reviewers' control; BACKLOG item 14). On the
   unmodified nights WiFi and smartlights may drop for up to about an hour
   when the stick wedges, until the hourly check and the wedge playbook
   repair it; the Pi is on the patched driver again at the end of each
   run. If the user says no (any file in the inbox, or a short message
   through the usual folders), item 14 is not run and the control build
   stays loaded; write that here and in STATE.

Still open under "Setup requests" in STATE.md (not pushed again): the
PlatformIO permission for the ESP32 sniffer.
