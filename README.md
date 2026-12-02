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
