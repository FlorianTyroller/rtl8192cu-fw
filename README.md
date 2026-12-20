# rtl8192cu-fw — reverse engineering the Realtek RTL8188CUS WiFi firmware

Documentation of the 8051 firmware inside the Realtek RTL8188CUS /
RTL8192CU WiFi chips — the MAC of the ubiquitous Edimax EW-7811Un USB
stick (the Raspberry Pi WiFi adapter of 2012–2015) and countless
others.

The firmware blob (`rtl8192cufw*.bin` from linux-firmware) is a closed
16 KB 8051 binary. This project disassembles, maps, and documents it:
container format, memory map, the full host↔firmware command protocol,
interrupt architecture, power-save and rate-adaptation engines, and the
runtime structure of a Keil C51 build from December 2012. An emulator
replays captured command sequences against the image.

**Nothing here redistributes Realtek's firmware.** The blobs are
fetched from your own linux-firmware installation
(`tools/fetch-firmware.sh`); the tools then disassemble them locally.
Published are only analysis, annotations, and code (see
[Legal](#legal)).

## Documentation

| document | content |
|----------|---------|
| [analysis/firmware.md](analysis/firmware.md) | Factual reference: container, memory map, H2C/C2H protocols, interrupts, state engines, rate adaptation, ROM interface, diagnostics |
| [analysis/wedge.md](analysis/wedge.md) | The field investigation: capture setup, event analysis, discriminators, emulator evidence |
| [analysis/ERRATA.md](analysis/ERRATA.md) | Corrected claims, kept for transparency |
| [analysis/annotations.tsv](analysis/annotations.tsv) | Symbol database, confidence-tagged |
| [analysis/annotations-b.tsv](analysis/annotations-b.tsv) | B-cut symbol map |
| [analysis/functions.tsv](analysis/functions.tsv) | Function census (104 functions, every byte accounted) |

## What we know, in brief

- Three firmware variants (A, B, TMSC) built in three consecutive
  minutes on 5 Dec 2012; the library block is address-identical across
  builds — the boot ROM calls into the image at fixed addresses.
- Every host↔firmware channel is documented: H2C (mailbox + EXT +
  staging + dispatch + all 15 handlers, including six commands Linux
  never sends), C2H events, the ack register, the 8051 reset
  handshake, and a host-readable diagnostics register.
- All seven active interrupt sources are named. The TX power/queue
  state engine, power-save engine, and both halves of rate adaptation
  are decoded.
- **The wedge: three live events fingerprinted, root cause open**
  (see [wedge.md](analysis/wedge.md)): while the stick is wedged the
  8051 stays alive, H2C keeps answering, TXPAUSE stays clear, and only
  a driver reload revives it. The USB capture of 2026-11-29 showed a
  wedged stick receiving no unicast frame at all (no probe response, no
  authentication answer), while a freshly reloaded one is answered at
  once. A claimed root cause ("calibration register wipe") was
  published and then retracted after external review — the registers
  were saturating PHY error counters. Errata kept; the hunt continues
  with a passive RX-health logger and an autonomous research agent.
- **Nov 30:** a planned disconnect and reconnect 13 h 44 min after the
  driver was loaded was answered at once (n=1), so uptime alone does
  not explain it. The last register candidate (0x001D) is read on the
  healthy stick too. Two registers the driver writes only when it is
  loaded (0x0884, 0x0E08) read other values in every wedged dump — and
  on Nov 25 for four hours before the wedge, while the link still
  worked. Every session without a recorded fault has read the driver's
  values so far. What changes them, and whether they come before the
  fault or with it, is not known; a read-only watcher on the Pi now
  records every change. *[Dec 1: 0x0884 is the driver's own write after
  a read that returned zero, seen 20 min before a wedge with the link
  working — not a marker; see ERRATA #14. Dec 2: both registers are the
  driver's own writes after lost reads; see ERRATA #20.]*
- **Dec 1 — a recovery without reload:** the wedge of that night began
  when, during a background scan, the driver's read of the RF register
  `RF6052_REG_MODE_AG` returned a wrong value and the driver wrote it
  back (bits 14, 16 and 17 set instead of clear). Writing the register
  back with bits 12–19 cleared restored the link within seconds, with no
  driver reload. On the healthy stick, three values with those bits set
  made every transmission go unanswered, and clearing them restored the
  link each time (n=3, one stick, one evening). Hypothesis: those bits
  stop the AP from receiving the stick. Not known: what produces the
  wrong readback, why the bits matter, and the Nov 10 and Nov 25 wedges,
  whose values there were clean. Two independent reviews
  ([wedge.md, Dec 1 section](analysis/wedge.md)). *[Dec 2: a hypothesis
  for the wrong readback and for the two older wedges, see the last
  item.]*
- **Dec 1, daily run — the driver reads registers wrong:** six such
  reads are known from the captures (Nov 6, Nov 29 21:15, four in the
  files of Nov 30 21:30 – Dec 1 08:48; five of them in one driver
  session), each inside a channel change of a scan, each after
  something had delayed the driver's sequence — four times a mailbox read
  made by the rate-adaptation work item in another thread. Four happened
  while the link went on working; one fell at the start of the Nov 6
  outage; one started the wedge. One of the four, harmless, is why bits
  12–14 of the RF register read 0 on Nov 29 after a wrong read of
  `REG_FPGA0_XA_HSSI_PARM1`. All six fell while the scan was on channel
  11 or 12; whether that means anything is open. Repeating the
  bus pattern from user space 54,000 times (a C helper with microsecond
  timing, `tools/readprobe.c`) gave no wrong read, so the requests on the
  bus alone do not do it. The mechanism is not known: the stick answering
  with stale data, or the host returning the driver's buffer content from
  before the read (the driver keeps one 4-byte buffer for all register
  transfers); the controls that would decide are named in
  [wedge.md, Dec 1 daily run section](analysis/wedge.md). Three reviews.
  *[Dec 2: "all six on channel 11 or 12" does not hold (ERRATA #18);
  for the mechanism see the next item.]*
- **Dec 2, daily run — the wrong word is the host's buffer, and the
  buffer shares a cache line with the driver's register mutex
  (hypothesis, strongly supported; not the cause yet, by its third
  review).** Seventeen wrong reads are known (Nov 6 to Dec 2). In each
  the word is what the driver's register buffer held before the read:
  the payload of the last 4-byte transfer, or — when a 1-byte mailbox
  read came just before — that byte with the two bytes of the USB
  checksum of the packet. With a scan every 5 s the fault repeats: the
  unmodified driver gave 8 wrong reads and 2 wedges in 92 load-minutes
  (driver sessions 17 min and 68 h old at the first wrong read), a
  build with the buffer on a cache line of its own gave 0 wrong reads in
  225 load-minutes (38,508 channel changes in the first 180, which were
  reviewed; 0 wrong). A probe on the kernel's mutex routine saw another
  thread queue itself on the driver's register mutex during 14 register
  reads of the unmodified driver: 3 of them came back wrong, against 0
  of 112,849 reads without such a thread; on the watchdog's own mailbox
  reads it is 7 of 25 against 2 of 1,023. With the control build threads
  queued during 11 such reads and 35 mailbox reads, and nothing went
  wrong (after the review). When a waiting thread does harm is not
  resolved. Two wedges were reproduced under the load and
  repaired with one register write each: RF 0x18 back to 0x00401
  (n=2 with Dec 1) and 0x0824 back to 0x80390004 (n=1). The Nov 10 and
  Nov 25 wedges hold 0x0824 values of exactly the two wrong-word forms
  ([wedge.md, Dec 2 section](analysis/wedge.md)). Three reviews. The
  control build is the driver running on the Pi since 17:14.
- **Dec 16 — the two-week long test of the control build: no counted
  wrong read, no wedge, no reload (one stick, one host; three reviews,
  several figures corrected in their course; see the
  [wedge.md, Dec 16 section](analysis/wedge.md)).** From Dec 2 17:14 to
  Dec 16 08:36 (13 days 15 hours) the build ran in one driver session.
  `tools/readbacks.py` counted 0 wrong reads in 55,458 channel changes in
  the captured ten hours of each of thirteen nights (10 of 24 hours a
  day; the stick associated throughout); one differing read of Dec 4 is
  undecided. Under the scan load of Dec 2 it counted 0 in 52,488. Every
  archived capture of the unmodified driver, counted with the same tool,
  holds ten wrong reads without a load, all while the stick was
  associated: seven in 13,649 channel changes of files that lie wholly
  inside an association (one per 1,950) and three in files only partly
  associated. At one per 1,950 the control build's nights should hold 28;
  from the associated files not kept because a wedge followed (3 in
  7,857), 21. The old reads cluster, so Poisson chances are not to be
  read literally; the controlled comparison remains the load experiment
  of Dec 2. No wedge and no reload in 13.6 days; the only disconnect came
  13.4 days after the load, when the router probably restarted
  (*inferred*, n=1: its Ethernet link dropped four times, its WiFi came
  back on channel 1, and the stick reconnected by itself in 66 seconds
  after transmitting and receiving unicast frames in between). The
  unmodified driver wedged without a load on Nov 10, Nov 25, Nov 28 and
  Dec 1 and twice in 92 load-minutes on Dec 2; its rate without a load is
  uncertain. In the hours without a capture the full-time monitors cover
  wrong reads of 0x0884, 0x0E08 and of the RF readback register (8 of the
  17 known), probably those of 0x0820 (6 more), and 0x0824 at the
  three-hourly dumps: none was seen (0x0884 and 0x0E08 unchanged in 1.18
  million watcher samples, bits 12–19 of RF 0x18 in 1,850 logger lines).
  The session is 4.8 times as old as the oldest session of the unmodified
  driver in which a wrong read was seen. Counting the older archives
  found three wrong reads the list of seventeen did not hold (Nov 25 and
  two on Nov 30); that the Nov 25 wedge began with the one of Nov 25 is a
  *hypothesis* (review: cannot tell). **Still not shown:** the last step
  of the mechanism, other sticks and hosts. **Not explained by it:** the
  dips of the beacon rate (9 episodes in 12.3 days on channel 11 by one
  fixed rule, 11 by another; with the unmodified driver none by those
  rules in 3.07 days, where 2.2 were expected: not a difference) and the
  changes of 0x001D and 0x1E. Evidence in
  `~/wedge-captures/20261216-0830-daily/`.
- **Dec 17 — the A/B nights began ([BACKLOG](agent/BACKLOG.md) item 14; no
  result yet).** The unmodified module was loaded at 08:40 (one reload; WiFi
  back after 15 s) for the first of two nights; the control build returns
  with the daily run of Dec 18. The last night before the test, on the
  control build and on channel 1, held 0 wrong reads in 4,217 channel
  changes and no sample below 8.0 beacons/s in 24 hours. The two builds
  share one `srcversion`, so which code is in memory is read from the
  kernel's symbol table with [`tools/whichmodule.py`](tools/whichmodule.py)
  (the control build's code is 16 bytes longer): the unmodified build.
  Which module is loaded on a given day is in `agent/STATE.md`; wrong reads
  and wedges on the unmodified nights are the measurement, not news against
  the hypothesis. Evidence in `~/wedge-captures/20261217-0830-daily/`.
- **Dec 18 — a wedge on the first unmodified night, repaired without a
  reload ([wedge.md, Dec 18 section](analysis/wedge.md); one review).** On
  the unmodified module, 22 h 54 min after it was loaded and without any
  load, the driver's read of the RF readback register 0x08B8 returned
  `0x01BF4000` (the word of the events of Dec 1 and Dec 2) inside a
  five-minute scan; it wrote 0xF4401 into `RF6052_REG_MODE_AG` (healthy
  0x07401) and the AP dropped the stick about 26 s later: **observed
  (n=3, one stick)**, the same sequence of steps as on Dec 1 and Dec 2. The
  night's captured ten hours hold 1 wrong read in 3,046 channel changes
  with the stick associated (the control build's thirteen nights: 0; see
  ERRATA 24 for the two counters). One write of the register at 08:35:44
  brought the link back in 3 s; the stick stayed on the unmodified module.
  The A/B test goes on; the control build returns with the daily run of
  Dec 18. Evidence in `~/wedge-captures/20261218-0808-wedge/`.
- **Dec 19 — a second wedge in the same driver session, by a wrong write
  into 0x0884; repaired with one write and provoked on the healthy stick
  ([wedge.md, Dec 19 section](analysis/wedge.md); two reviews).** The daily
  runs of Dec 18 and Dec 19 did not take place, so the unmodified module ran
  on. 31 h 28 min after the repair, inside a five-minute scan, the driver's
  read of `REG_FPGA0_ANALOG2` (0x0884) returned the mailbox word
  0x83BF4000 and it wrote 0x83BF4400 back. From that second the stick
  delivered no frame; nothing answered for 83 min. One write of the healthy
  value brought the link back in 3 s. **Observed on the healthy stick
  (provoked, n=1 per value, one stick):** the word written into 0x0884 by
  hand is sufficient to stop reception, and so is each of its two upper
  bytes together with 0x00004400; that value by itself did nothing for 30 s;
  the write-back brought the link back each time. 0x0884 is the third
  register whose wrong write-back by the driver ends the link, after
  `RF6052_REG_MODE_AG` and `REG_FPGA0_XA_HSSI_PARM2`. The day's captured
  11.2 hours hold 2 wrong reads in 3,351 channel changes. The unmodified
  module has run since Dec 17 08:40 in one session: five wrong reads known
  (two inferred from logs), two wedges, both repaired by one write. Evidence
  in `~/wedge-captures/20261219-1707-wedge/`.
- **Dec 20 — the second unmodified night of the A/B test: no wrong read,
  no wedge; the control build is loaded again ([wedge.md, Dec 19 section](analysis/wedge.md),
  dated note of Dec 20; one review, as counts).** In the captured ten hours
  of the night of Dec 19-20 (channel 11, in the same driver session as the
  two wedges): **0 wrong reads in 3,182 channel changes** with the stick
  associated, and no 4-byte read of 0x0824, 0x0884, 0x0E08, 0x0820, 0x0800 or
  0x0900 differed from the session's value; no disconnect, no beacon loss.
  The unmodified module ran Dec 17 08:40 to Dec 20 08:39 (71 h 59 min): two
  wedges, both repaired with one write. Its three captured blocks hold 3
  wrong reads in 9,579 channel changes, each block for itself: they differ
  in channel and in the session's register state, and the first ends at its
  wedge read (the review's remark), so the sum is not a rate. The control
  build's fourteen earlier nights hold 44,679 channel changes (recounted).
  Two nights on the control build follow; the test ends with the run of
  Dec 22. Evidence in `~/wedge-captures/20261220-0830-daily/`.

## Quick start

    tools/fetch-firmware.sh
    tail -c +33 blobs/rtl8192cufw_TMSC.bin > /tmp/tmsc.img
    python3 -I tools/dis8051.py /tmp/tmsc.img --base 0x4000 --out /tmp/tmsc.dis
    python3 -I tools/sim8051.py /tmp/tmsc.img --script tools/sim-scripts/roam-burst.script

Tool sources: [dis8051.py](tools/dis8051.py) ·
[sim8051.py](tools/sim8051.py) · [fwl.py](tools/fwl.py) ·
[fetch-firmware.sh](tools/fetch-firmware.sh) (directory browsing is on
[GitHub](https://github.com/FlorianTyroller/rtl8192cu-fw), not Pages).

## Why

These chips still fail in the field (any rtl8xxxu thread): the stick
silently stops passing traffic and recovers only on driver reload.
Understanding the firmware is step one toward understanding the
failure. This repo is the map; the territory belongs to Realtek.

## Legal

The firmware is Copyright Realtek, shipped under the linux-firmware
`binary-redist-Realtek-restrictive` license (binary redistribution
allowed, disassembly formally not). This repository therefore contains
**no firmware bytes and no full disassembly dumps** — only factual
documentation, short excerpts, and original tooling. Analysis of your
own lawfully obtained copy is your affair; nothing here circumvents
any protection.

Licensing of this repository's own material:
- code in `tools/` — MIT (see [LICENSE](LICENSE))
- documentation and analysis — CC-BY-4.0
