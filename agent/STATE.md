# Current state (overwrite, keep short)

Updated: 2026-12-02 20:10 (end of the daily run)

## Run policy (user decision 2026-12-02)
- Until 2026-12-16: SOAK MODE. The patched driver (control build) stays
  loaded as a long test; daily runs are short checks (cap 60 turns, set by
  the runner); no experiments or driver changes in daily runs. Wedge,
  inbox and manual runs stay unlimited — a wedge on the control build is
  the most important possible event: interrogate it fully.
- The Dec 16 daily run evaluates the long test (uncapped) and pushes the
  result. After that daily runs are capped at 250 turns.
- Reason: the Dec 2 run (851 turns) used up the weekly z.ai quota, which
  trendbot and the user's own GLM use share.

## Stick
- Healthy since 16:51:37 on Dec 2 (after the wedge of 16:25:20 was undone
  with one write). **The driver is the control build**: rtl8xxxu with
  `usb_buf ____cacheline_aligned` (the register buffer on a cache line of
  its own), loaded 17:14:40; installed as
  `/lib/modules/6.18.50+rpt-rpi-v6/updates/rtl8xxxu.ko`, sha256 08be3112….
  The unmodified module is kept as
  `~florian/wedge-tools/rtl8xxxu-build/rtl8xxxu-stock.ko` (sha256
  4d043f27…); `restore_stock.sh` puts it back, `install_patched.sh` the
  control build. It survives a reboot. `~/doorcam/pi/rtl8xxxu-build.sh`
  (homesever) would overwrite it with the unmodified build.
- End-of-run check (from the Pi): associated, 8.4 beacons/s, pings through
  wlan0 ok, smartlights HTTP 200, 0x0884 = 0x000004D5, 0x0E08 =
  0x0390282A (the init value; it changed on the unmodified driver after
  the wrong read of Dec 2 16:03), 0x0824 = 0x80390004, RF 0x18 =
  0x07406; wifi-calmond, usbmon-wifi, smartlights, wifi-regwatch,
  wifi-regdump and wifi-modeag-log active; no wedge-* unit; tracing off,
  no kprobe.
- Registers written in this run (all logged in `/var/log/wifi-regwrite.log`):
  0x0884 = 0x000004D5 at 10:36:25 (experiment, no effect); 0x0824 =
  0x80390004 at 11:39:17 (repair of the 11:31 wedge, n=1 for this kind);
  RF 0x18 = 0x00401 at 16:51:36 (repair of the 16:25 wedge, n=2 for this
  kind with Dec 1). Driver reloaded three times (11:49 control build,
  15:46 unmodified, 17:14 control build) for the A-B-A experiment.
- Two wedges today, both under the scan load on the unmodified driver:
  11:31:40 (0x0824 = 0x800004D5) and 16:25:20 (RF 0x18 = 0xF4001, then
  0xF4401). With the control build: 0 wrong reads in 180 + 45 load-minutes.
- Beacon rate since the 17:14 reload: 6-8.6/s (6.1-6.5/s on every session
  since the AP's channel switch until then). Not understood (BACKLOG 13).

## What the day showed (details: wedge.md "Dec 2, daily run"; three reviews)
- 17 wrong reads by the driver, Nov 6 to Dec 2. Each word is the content
  of the driver's register buffer from before the read (payload of the
  last transfer, or mailbox byte + USB checksum bytes + old byte 3).
- The buffer (+404) shares a 32-byte cache line with the register mutex
  (+392, 12 bytes on this uniprocessor build). Control experiment with a
  scan every 5 s: unmodified driver 8 wrong reads and 2 wedges in 92
  load-minutes (driver sessions 17 min and 68 h old); control build 0
  wrong reads in 225 load-minutes (45,125 channel changes by the
  reads-of-0x0800 counter; the first 180 min reviewed).
- A kprobe on `__mutex_add_waiter` showed threads queuing on the register
  mutex during register reads: unmodified 3 wrong of 14 (0 of 112,849
  without); control build 0 wrong of 11, and on the mailbox reads 0 of 35
  (unmodified 7 of 25). *Hypothesis, strongly supported (review 3), not
  the cause*: a write into the shared line during the DMA read; that the
  queuing thread is the writer is inferred; when it does harm is open.
- The Nov 10 and Nov 25 wedges hold 0x0824 values of the two wrong-word
  forms (hypothesis: same fault, same repair, not tried then).
- Review 3's two open points were settled after it (unreviewed): the
  0x0800 read of 16:04 is a capture artefact (lost callback line paired
  with a later callback; same on the control build at 18:59), and the
  waiter trace under the control build (above).

## Running on the Pi
Reads are fine. Register writes only with the tools (log to
`/var/log/wifi-regwrite.log`).
- `wifi-modeag-log.service` (transient, log-only, since Dec 1 02:30):
  logs every change of bits 12-19 of RF 0x18 and the link state to
  `/var/log/wifi-calmond/modeag.log`. Healthy range seen: 0x00 and 0x07.
  Gone after a reboot; recreate as in wedge.md "Current monitoring".
- `wifi-regwatch.service` (transient, read-only, since Nov 30 09:16):
  six MAC registers once a second -> `markers.log`. With the control
  build 0x0E08 and 0x0884 should not change (they did on the unmodified
  driver after wrong reads: Dec 1 17:13, Dec 2 11:20, 16:03).
- `wifi-regdump.timer` (transient, read-only): dump + RF every 3 h at :27.
- Permanent: wifi-calmond v2.2, wifi-watchdog (log-only while eth0
  is in), usbmon-wifi, smartlights.
- No wedge-* unit is left; the waiter trace is stopped and tracefs is as
  it was (clock local, buffer 1413 KiB, tracing off).
- Tools on the Pi, in `~florian/wedge-tools/` (new today): waitertrace.sh,
  functrace.sh, clockmark4.py, pgwalk.py, kfun.py, ptrchain.py,
  scanload2.sh, phasecheck.sh, spool.sh, linkcheck.sh, repair.sh (mask
  fixed today, **not yet run end to end**), repair0824.sh,
  remote-interrogate-1626.sh, and `rtl8xxxu-build/` (stock/ sources,
  patched/, build-patched/, the two modules, get.sh, patch.py, build.sh,
  Kbuild, install_patched.sh, restore_stock.sh). Scratch that may be
  deleted: `layout/`, `layout2/`, `dbgprobe.py`, `ktrace/` (two kernel
  files), `rtl8xxxu-build/probe-*`, `spool/` (copies of capture files,
  540 MB; the originals of Dec 2 are in the capture directory).
- Analysis scripts are all in the repo's `tools/` now (49 tests for
  readbacks.py); the Dec 1 capture directory's `scripts/` are not.

## Next run
1. Daily: fetch the rotated capture files of the night; `tools/readbacks.py
   --carry` (expect 0 wrong reads with the control build); read
   `modeag.log` and `markers.log` for changes of RF 0x18 / 0x0E08 / 0x0884
   (a change = a wrong read = news); health since the 17:14 reload.
2. BACKLOG item 2 (iii): all times on one clock — function tracer on
   `usb_hcd_map_urb_for_dma`, `usb_hcd_giveback_urb`, `dwc_otg_hcd_urb_enqueue`
   with the waiter probe, unmodified module, one hour of load in a run that
   can repair. Then (iv) cause it on purpose; then the upstream patch (vi).
3. From the first hours of the control build: nothing to decide yet
   (automatic repair stays off, BACKLOG 4).

## Setup status
- Write, Edit and output redirection work. Refused by the permission mode
  today: shell loops, variables, `tee`, `rm`, `git -C`, `find /`, process
  substitution `<(...)`, `cd dir && ...` with long commands, `cp` with
  more than four arguments, paths outside the working directories
  (also inside an ask-opus heredoc), and **ask-opus heredocs longer than
  about 8 kB** (three refusals): write the brief into a file of the capture
  directory and point a short heredoc at it — that passes, and the brief
  is archived next to the evidence.
- ask-opus saves its answer under `~/.local/share/doorpi-agent/reviews/`;
  `cp` it into the capture directory.
- On this kernel: kprobes on the rtl8xxxu module arm but never fire;
  kprobes on kernel functions work; the ftrace function tracer works for
  module functions; selecting a tracer empties the ring buffer (copy the
  trace first); `available_filter_functions` takes minutes to read on the
  Pi; ftrace's "global" clock is the scheduler clock, 54 s ahead of
  CLOCK_MONOTONIC and drifting 33 ppm (measure with `tools/clockmark4.py`
  before and after; never extrapolate further than minutes).
- usbmon: the driver reuses one URB address for all its transfers, so a
  lost callback line pairs a submit with a later callback; `readbacks.py`
  now needs the driver's next step everywhere.
- A Python process on the Pi needs about 1.5 ms between two control
  transfers; the C helper (tools/readprobe.c) manages 0-500 µs.

## Setup requests
- **Build and flash the ESP32 sniffer** (`tools/esp32-sniffer/` and
  `tools/snifferd.py`, written 2026-11-30, never built or run on hardware).
  1. Allow the agent to run PlatformIO: add `"Bash(/home/florian/.venvs/pio/bin/pio:*)"`
     to the allow list in `agent/bin/glm-settings.json`. It runs build
     scripts from the repo, which `python3:*` already allows; it adds no
     privilege beyond that.
  2. Provide the home WiFi credentials as `tools/esp32-sniffer/include/secrets.h`
     (gitignored; template `secrets.example.h`), or name a file the agent
     may read them from. The board needs them only to upload its log.
  The agent then builds, flashes a free classic ESP32 on homesever's rear
  USB port, tests it against `tools/snifferd.py` (3 offline tests pass),
  installs the collector on the Pi as `wifi-snifferd`, and asks the user to
  plug the board into a USB charger near the router (WAITING.md).
  Why it matters: it would tell "frames never reach the air" from "answers
  are dropped in the stick" (BACKLOG 7 and 13).
- *(Withdrawn: the request for a test build of the driver. The agent built
  the control build itself on the Pi on Dec 2; it is running there.)*
- For the user to know: the Pi now runs a self-built rtl8xxxu that is not
  from the Raspberry Pi kernel package. If the kernel is upgraded, the
  `updates/` module stays and is used with the new kernel only if it
  rebuilds against it (the package's own rtl8xxxu would otherwise be
  overridden by an incompatible one; `depmod` would warn). Check after any
  kernel update, or run `restore_stock.sh` first.

## Open threads
- When a queuing thread does harm (the DMA arrival time is not measured;
  the trace alignment is good only between clock anchors); BACKLOG 2.
- The wedge of 11:31 (0x0824) was not traced; only 16:25 was.
- Whether the stick ever answers a register read wrongly itself (needs a
  receiver on the USB wire).
- Which bits of RF 0x18 (14, 16, 17) and of 0x0824 matter and why
  (BACKLOG 3); Nov 10 / Nov 25 repairs untested (BACKLOG 5).
- Why healthy bits 12-14 read 7 after a reload (BACKLOG 6).
- Beacon rate: 9.1/s before the AP's channel switch of Dec 1 19:50, then
  6.1-6.5/s, since the 17:14 reload 6-8.6/s (BACKLOG 13).
- Why the reload era had :05/:35 ping failures and the settled link none.
- The Nov 25 session: reloads between 03:01 and 16:45 that day are not
  excluded (journal gone).
- In `~/wedge-captures/20261129-controls/usbmon-healthy/usbmon-wifi.log.5.gz`
  four reads of the control script (Nov 29 15:31-15:32) are flagged by
  tools/readbacks.py against a shadow of 0xF4401 that is not accounted
  for; not counted anywhere.
