# Working on rtl8192cu-fw

This repository documents the RTL8188CUS firmware and investigates
scan-related WiFi outages on one Raspberry Pi 1. Start with the
[README](README.md) and [current device and job status](agent/STATE.md).
For investigations launched by `doorpi-agent`, follow [CLAUDE.md](CLAUDE.md),
including its hard limits, evidence rules, reviews and end-of-run checks.
A documentation edit alone does not require a live run or deployment.

## Investigation record

- Read the [Dec 23 recount](analysis/wedge.md#dec-23-recount) and
  [errata](analysis/ERRATA.md) before using older counts. Separate captured
  reads from inferred events. Keep gaps, reloads and observation windows
  explicit. A health check alone cannot establish which module is loaded.
- The [linux-wireless report](analysis/upstream.md) was sent Dec 23, 2026.
  Florian handles replies. Do not resend the report. Record dated evidence
  there for replies, stable backports and hardware results. Local alignment
  and mainline’s separate allocation are different builds. The source check
  alone does not justify a `Tested-by`.
- [BACKLOG](agent/BACKLOG.md) items 1, 2(vi) and 14 cover recovery,
  upstream work and the interrupted comparison. Preserve evidence before
  recovery. Check [agent setup](agent/README.md) for differences between
  the workspace and installed scripts.
- Keep [STATE](agent/STATE.md) current and append dated observations to
  [JOURNAL](agent/JOURNAL.md). Preserve earlier entries and dated reviews.
  Record corrections in the errata and update affected summaries.
- Keep firmware blobs, full disassemblies, raw captures, private network
  identifiers, credentials and mail headers out of Git. Use the published
  archive link and redacted excerpts for correspondence.

## Offline checks

Run the checks relevant to the change from the repository root.

```sh
python3 -B -m unittest discover -s tools
python3 -B -m unittest discover -s agent/tests
python3 -B tools/test_regwatch.py
git diff --check
```

For documentation changes, verify relative links and keep new public
analysis pages in `analysis/findings.md` and `sitemap.xml`. Private
agent instructions and local mail drafts are excluded in `_config.yml`.
