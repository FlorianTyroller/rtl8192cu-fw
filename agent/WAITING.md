# Waiting for the user

## 2026-12-06 — the router's event log for Dec 4 to Dec 6 (pushed at the end of the daily run: "doorpi agent: request"; not pushed again)

- What: the export of the Speedport Smart 4's event log (Systemmeldungen), as on
  Nov 29 (a text file, sent through a Claude web chat or photodrop). It keeps
  about nine days: the entries of Dec 4 are gone by about Dec 13.
- Why: four dips of the beacon rate on the control build, cause not known
  (journals Dec 5 and Dec 6; wedge.md "Dec 5-6";
  `~/wedge-captures/20261206-0908-inbox/README.txt`). Windows (onset to end):
  Dec 4 between 17:30:04 and 17:36:04; Dec 4 between 21:24:04 and 21:32:34;
  Dec 5 between 23:57:20 and Dec 6 00:09; Dec 6 between 04:30:44 and 04:33.
  The third is in a usbmon capture: the AP sent its beacons (inferred from
  the sequence numbers and from frames that followed them) and the stick
  received fewer than half, while the AP's frames sent 3.5 ms after each
  beacon arrived normally. The router's log would show what the router did
  at those times (mesh, beacon timing, other clients).
- With the answer: copy the file into `~/wedge-captures/20261206-0908-inbox/router/`
  (or into the capture directory of the run that finds it) and remove this
  entry. Count the router's entries inside each dip, in the ten minutes
  before it, and in control windows of the same length on the same nights;
  compare the kinds of entries. A count or a conclusion is published only
  after ask-opus. Nothing is changed on the Pi.
- If nothing arrives: the daily runs go on; the dips are counted for the
  Dec 16 run. Ask once: do not push the request again.
