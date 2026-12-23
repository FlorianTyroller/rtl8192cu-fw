---
title: "Findings index"
redirect_from:
  - /analysis/findings.md
---

# Findings

This file was the running investigation log. The content now lives in
structured documents:

- **[firmware.md](firmware.md)** — factual reference: container,
  memory map, H2C/C2H protocols, interrupt architecture, state
  engines, rate adaptation, ROM interface, diagnostics, tooling.
- **[wedge.md](wedge.md)** — the wedge investigation: test setup,
  captured events, discriminators, emulator evidence, open items.
- **[upstream.md](upstream.md)** — published linux-wireless report, 6.18.y
  backport status and proposed hardware test.
- **[ERRATA.md](ERRATA.md)** — corrected claims, kept for transparency.
- **[annotations.tsv](annotations.tsv)** — symbol database (243 lines,
  confidence-tagged).
- **[annotations-b.tsv](annotations-b.tsv)** — B-cut symbol map.
- **[functions.tsv](functions.tsv)** — function census (TMSC build).

The full dig history remains in the git log.
