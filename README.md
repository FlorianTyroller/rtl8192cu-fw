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

## WiFi outages on the Raspberry Pi 1 • December 23, 2026

**[Report published on linux-wireless](https://lore.kernel.org/linux-wireless/010201a2a08b67e7-4a732f55-fa42-4db3-8d2c-ef1c4cf793f0-000000@eu-west-1.amazonses.com/)**
on Dec 23 at 01:37 UTC. The report asks whether a Linux 6.18.y backport
is in progress. We have no confirmation yet.

On a Raspberry Pi 1 Model B with an RTL8188CUS (USB `7392:7811`), a
background scan could leave WiFi unable to reconnect for over an hour.
USB captures show the driver reading incorrect register values and
writing corrupted values back. Restoring one register recovered the link
without reloading the driver in several documented incidents.

On `6.18.50+rpt-rpi-v6` we requested NetworkManager scans about every
five seconds on the same host and adapter. The four Dec 2 windows are
listed in run order.

| Driver | Elapsed time (min:s) | Bad reads captured | Persistent outages |
|---|---:|---:|---:|
| Unmodified | 30:57 | 5 | 1 |
| Local alignment | 180:03 | 0 | 0 |
| Unmodified | 60:17 | 3 | 1 |
| Local alignment | 45:07 | 0 | 0 |

The windows include disconnected time and gaps in capture. In total we
counted eight bad reads and two outages in 91 min 14 s on the unmodified
driver, and zero of either in 225 min 10 s with local alignment.
The timing of the suspected DMA cache-line conflict remains uncertain.

The local change moved `usb_buf` off the mutex’s cache line.
[Mainline commit f7c98e720cad](https://github.com/torvalds/linux/commit/f7c98e720cad)
allocates the buffer separately. The patch applied to a temporary copy
of the 6.18.50 sources. We have yet to build or test it on this Pi.

## Documentation

| document | content |
|----------|---------|
| [analysis/firmware.md](analysis/firmware.md) | Factual reference: container, memory map, H2C/C2H protocols, interrupts, state engines, rate adaptation, ROM interface, diagnostics |
| [analysis/wedge.md](analysis/wedge.md) | The field investigation: capture setup, event analysis, discriminators, emulator evidence |
| [analysis/upstream.md](analysis/upstream.md) | Published report, backport status and plan for testing the upstream fix |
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
- **November.** During the first three outages the 8051 stayed alive,
  H2C kept answering and TXPAUSE stayed clear. The calibration-register
  explanation was [retracted](analysis/ERRATA.md).
- **Dec 1–2.** Restoring RF register `0x18` or baseband register `0x0824`
  recovered specific outages. Wrong reads matched earlier contents of
  the driver's USB buffer. On this ARMv6 system the mutex at offset 392
  and the buffer at 404 shared a 32-byte cache line. The local alignment
  experiment moved the buffer to offset 416 and shifted later fields.
- **Dec 2–16.** The alignment build ran for 13 days 15 hours without a
  recorded outage or reload. The captured portions of thirteen nights
  had no counted errors in 55,458 configuration groups. One differing
  read on Dec 4 remains unresolved. See the [field investigation](analysis/wedge.md)
  for monitoring gaps, beacon dips and the register traces.
- **Dec 17–20.** The planned nightly alternation became one continuous
  session on the unmodified driver. Restoring RF register `0x18`
  recovered the Dec 18 outage without a reload.
- **Dec 19 — second outage in the same session.** In a scan, the driver
  read 0x83BF4000 from 0x0884 and wrote 0x83BF4400 back (one natural
  event). The stick delivered no frames in the first four seconds and
  nine in 71 minutes. Restoring 0x000004D5 brought the link back in 3 s.
  Writing the corrupted value by hand reproduced the failure once, with
  0x0E08 at 0x00BF2800 and 0x0900 at 0x83040000. The window through
  onset held two wrong reads and 3,186 four-byte reads of 0x0800.
  See [the experiment and controls](analysis/wedge.md#dec-19-a-wedge-by-a-wrong-write-into-0x0884-repaired-and-provoked-on-the-healthy-stick).
- **Dec 20–23 — incomplete A/B test.** The last stock window had zero
  counted errors, 3,179 four-byte reads of 0x0800 and no outage. The
  three stock windows differed in channel, duration and register state.
  All three had 0x0900 at 0x83040000 in the dumps. Three wrong reads
  were captured. Two further events proposed from logs remain hypotheses
  (review inconclusive), as does the cause of the 0x0900 change.
  The alignment build was loaded again on Dec 20. Both follow-up jobs
  stopped at startup, leaving the last two control nights unmeasured.
  Four sessions of the alignment build have been counted since, the last
  on Dec 27: 0 wrong reads by the tool's rules and no wedge in each (the
  transfers longer than 2 ms, reads without a completion line and lines
  lost in capture holes are not judged; the limits are listed per day in
  the field investigation). On [Dec 28](analysis/wedge.md#dec-28-daily-run-the-pi-stopped-again-and-the-home-network-moved-to-channel-6-two-more-sessions-of-the-control-build-counted)
  two more were counted (0 wrong reads by the tool's rules, no wedge):
  the Pi had stopped again on Dec 27 without a clean shutdown, cause
  unknown, and the home network was on channel 6 from the next boot on; on
  [Dec 29](analysis/wedge.md#dec-29-daily-run-session-6-counted-on-the-weekly-audit-of-dec-27-applied-the-turns-of-the-signal-lie-at-clock-minutes-that-recur)
  the next 24 hours of that session (same result) and the corrections of the
  weekly audit. On [Dec 31](analysis/wedge.md#dec-31-daily-run-the-pi-stopped-a-fifth-time-session-6s-last-hours-and-session-7-counted-the-hourly-burst-has-not-reached-the-pi-since-the-boot-a-retraction)
  the rest of that session and the first 9 hours of the session that followed
  were counted (same result). The Pi had stopped a fifth time, on Dec 30 at
  about 23:06, without a clean shutdown, cause unknown. On
  [Jan 1](analysis/wedge.md#jan-1-daily-run-1931-session-7-counted-on-over-35-hours-the-hourly-receive-burst-is-back-the-changes-of-0x001d-come-in-weak-hours-with-or-without-the-burst-a-correction)
  the next 35 hours of that session were counted (same result). An hourly burst
  of frames that the stick receives came back that day after 14 hours without
  it, but not in every hour; what sends it is not known (observed at the Pi). On
  [Jan 2](analysis/wedge.md#jan-2-daily-run-1609-session-7-counted-on-over-21-hours-the-hourly-receive-burst-seen-by-a-listener-on-the-pi-identical-frames-addressed-to-the-pi-1500-zero-bytes-each-with-the-address-of-the-access-point-as-source-none-at-night)
  the next 21 hours were counted (same result), and a passive listener on the
  Pi's own interface caught four bursts: the frames are identical, addressed to
  the Pi, 1,500 zero bytes each, with the access point's address as source
  (observed; which function sends them, and whether the zeros are the sender's
  or the stick's decryption: not known).
  See the [Dec 23 recount](analysis/wedge.md#dec-23-recount) for four-byte
  request counts and the limits of this comparison.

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

The investigation began when this adapter stopped passing traffic and
a driver reload was the only known recovery. Mapping the firmware helped
us distinguish activity inside the chip from what the host driver saw
over USB. The field investigation now covers both sides of that boundary.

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
- documentation and analysis — CC-BY-4.0 (see [LICENSE-DOCS](LICENSE-DOCS))
