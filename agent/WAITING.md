# Waiting for the user

## 2026-12-06 — the router's event log for Dec 4 to Dec 6 (pushed at the end of the daily run: "doorpi agent: request")

- What: the export of the Speedport Smart 4's event log (Systemmeldungen), as on
  Nov 29 (a text file, sent through a Claude web chat or photodrop). It keeps
  about nine days: the entries of Dec 4 are gone by about Dec 13.
- Why: three dips of the beacon rate on the control build, cause not known
  (journal Dec 5 and Dec 6; `~/wedge-captures/20261206-0830-daily/README.txt`
  section 3). Onsets: Dec 4 between 17:30:04 and 17:30:34 (over at 17:36:04),
  Dec 4 between 21:24:04 and 21:24:31 (over at 21:32:34), Dec 5 between
  23:57:20 and 23:57:30 (over at Dec 6 00:08:35). The third is in a usbmon
  capture: no wrong read, no USB error, only fewer frames arriving. The
  router's log is the only other source until the sniffer exists.
- With the answer: copy the file into `~/wedge-captures/20261206-0830-daily/router/`
  (or into the capture directory of the run that finds it) and remove this
  entry. Count the router's entries inside each dip, in the ten minutes
  before it, and in control windows of the same length on the same evenings
  and at the times of the flash-call clusters of Dec 5 that had no dip
  (README Dec 6, section 5); compare the kinds of entries. A count or a
  conclusion is published only after ask-opus. Nothing is changed on the Pi.
- If nothing arrives: the daily runs go on; the dips are counted for the
  Dec 16 run. Ask once: do not push the request again.
