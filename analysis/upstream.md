---
title: "RTL8188CUS scan failures and the Linux 6.18.y backport"
redirect_from:
  - /analysis/upstream.md
---

# Linux wireless report • December 23, 2026

Florian sent [wifi: rtl8xxxu: RTL8188CUS scan failures on ARMv6 and 6.18.y backport](https://lore.kernel.org/linux-wireless/010201a2a08b67e7-4a732f55-fa42-4db3-8d2c-ef1c4cf793f0-000000@eu-west-1.amazonses.com/)
to linux-wireless at 01:37 UTC (02:37 CET). The report opens its own
thread and links to [Kim Wooseok’s original patch](https://lore.kernel.org/linux-wireless/20261010-rtl8xxxu-usb-dma-v1-1-e670d9c08fdf@khu.ac.kr/).
It asks whether a 6.18.y backport is in progress. No maintainer response
or backport confirmation is recorded here yet.

The [sent message body](rtl8xxxu-gmail-body.txt) includes the four scan
windows and a separate Dec 19 USB trace. The archived copy lists only
linux-wireless in `To` and has no `Cc` header. Resend reported four
separate deliveries to linux-wireless, Kim Wooseok, Ping-Ke Shih and
Jes Sorensen. This confirms acceptance by the receiving servers. It
doesn’t tell us who read the report. No resend is needed.

## What upstream has changed

Kim Wooseok reported a similar failure with an RTL8192EU on a Raspberry
Pi 5 in the [original submission](https://lists.openwall.net/linux-kernel/2026/10/09/2599).
[Commit f7c98e720cad](https://github.com/torvalds/linux/commit/f7c98e720cad)
allocates the register buffer separately and already names the stable list.
[Mainline core.c](https://github.com/torvalds/linux/blob/master/drivers/net/wireless/realtek/rtl8xxxu/core.c)
uses that allocation. Our local build aligned the start of the buffer
and moved it off the mutex's cache line on ARMv6. It can still share a
line with the following union. The [DMA documentation](https://docs.kernel.org/core-api/dma-api-howto.html)
explains why both ends matter.

The [Linux 6.18.70 header](https://github.com/gregkh/linux/blob/v6.18.70/drivers/net/wireless/realtek/rtl8xxxu/rtl8xxxu.h)
and the [Raspberry Pi 6.18 branch header](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/drivers/net/wireless/realtek/rtl8xxxu/rtl8xxxu.h)
checked on Dec 23 still had the embedded member. Queue status is unknown.
The installed Pi kernel was last verified on Dec 20 as `6.18.50+rpt-rpi-v6`.

## Following up

Use the [published thread](https://lore.kernel.org/linux-wireless/010201a2a08b67e7-4a732f55-fa42-4db3-8d2c-ef1c4cf793f0-000000@eu-west-1.amazonses.com/) for replies.
Florian handles outgoing mail. The earlier local reply drafts
(`rtl8xxxu-followup.txt` and `.eml`) are superseded.

Before reporting a change in status, check the [6.18 queue](https://git.kernel.org/pub/scm/linux/kernel/git/stable/stable-queue.git/tree/queue-6.18),
[stable archive](https://lore.kernel.org/stable/?q=rtl8xxxu+isolate)
and the target kernel source. A backport can have a different commit ID.
Look for the separate allocation and cleanup paths. Record a dated link
to any reply, queue entry or released version and distinguish those
stages. See the [stable rules](https://docs.kernel.org/process/stable-kernel-rules.html)
if the backport fails.

## Offline check on 6.18.50

On Dec 23 all ten hunks in the [upstream diff](https://github.com/torvalds/linux/commit/f7c98e720cad19d3bcf9b2d90956ef5ea1657227.patch)
applied to a temporary copy of the archived stock sources. The web
rendering omitted blank context lines. Restoring those lines let
`git apply` check both directions. The changed code uses a pointer at
all twelve access sites, one allocation and two cleanup paths. This
checks source compatibility only. The module has yet to be built or
tested on ARMv6.

To reproduce with the original patch from GitHub, run from the repo
root using the archived 6.18.50 stock directory. The [preparation
script](../tools/rtl8xxxu-fix/prepare-upstream.sh) checks the two changed
files against the archived inputs and expected outputs and refuses to
reuse an existing destination. It leaves the alignment build untouched.

```sh
set -eu
rev=f7c98e720cad19d3bcf9b2d90956ef5ea1657227
work=$(mktemp -d)
stock="$HOME/wedge-captures/20261202-0830-daily/driver-build/stock"
curl -fsSL "https://github.com/torvalds/linux/commit/$rev.patch" -o "$work/fix.patch"
sh tools/rtl8xxxu-fix/prepare-upstream.sh "$stock" "$work/fix.patch" "$work/src"
```

Use a clean source tree matching the target if the kernel has changed.
On the original Pi kernel, the build step with matching headers is
`make -C "/lib/modules/$(uname -r)/build" M="$work/src" modules`.
This compiles without loading the module.

## Proposed test of the upstream fix

Use a maintenance window with Ethernet access and a known working module
available for rollback. No module change is scheduled. The last check
on Dec 20 found the local alignment build.

- Record the kernel release, source commit, USB product ID, firmware
  version, module path and hash. Verify the loaded module separately.
  The local `updates/` module may override a packaged fix. Check the
  actual source for a separate allocation and the matching frees.
- Prefer the packaged backport. Otherwise build the upstream change
  against matching sources and record any adjustments. Do not layer
  the alignment experiment on top. Verify association and services.
- On the same adapter and AP, record a fresh baseline and request scans
  about every five seconds for about 225 minutes to approximate the prior
  elapsed time. Preserve usbmon captures throughout. Stop at a suspected
  fault, save evidence before recovery and check services afterwards.
- Run `tools/readbacks.py --carry` in chronological order within each
  session. Separate reload artefacts and missing callbacks. Report
  elapsed time, [four-byte request counts](wedge.md#dec-23-recount),
  rejected candidates, verified wrong reads and outages. Any verified
  stale read on the upstream build challenges the mitigation. A clean
  run only supports the tested conditions.
- If Florian requests a follow-up, draft a reply with the exact build
  and result. For a recurrence, include a redacted trace and the last
  known register value, following the [wireless reporting guide](https://wireless.docs.kernel.org/en/latest/en/users/documentation/reporting_bugs.html).
  The local experiment and source check do not justify a `Tested-by`
  for the upstream commit.
