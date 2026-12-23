# Working rules for this repository

Use [AGENTS.md](AGENTS.md) for shared repository guidance. The run
procedure below applies to investigations launched by `doorpi-agent`
on homesever. Interactive work follows the user's requested scope.

Keep claims tied to evidence. See [ERRATA](analysis/ERRATA.md), especially
#11, for why an unresolved cause is worth recording.

## Linux wireless report

Florian sent the [report](analysis/upstream.md) on Dec 23, 2026 as a
new linux-wireless thread. All four deliveries were recorded. Leave
outgoing mail to Florian. Use the existing thread for any requested
reply draft. Check for new evidence before changing the backport status.
The Pi experiment used local alignment. The upstream separate allocation
has only passed an offline source check here. Do not claim a `Tested-by`
on that basis.

## How a run works

The [runner](agent/README.md) supplies a reason of `daily`, `wedge`,
`inbox` or `manual`. Daily runs have a 250-turn cap. Allow time for
the end-of-run checks. The hourly guard can stop a run after two hours
of silence. Check deployment status in `agent/STATE.md`.

1. **Start:** read `agent/STATE.md`, `agent/BACKLOG.md`, the latest
   entries of `agent/JOURNAL.md`, `agent/WAITING.md` and the inbox
   (below). Check the [corrected counts](analysis/wedge.md#dec-23-recount)
   and [upstream status](analysis/upstream.md) before using older notes.
2. **Work:** if the stick is wedged, interrogate it *before* any
   recovery (the templates are in `~/wedge-captures/*/remote-*.sh`).
   Otherwise run the next useful experiment from the backlog, or
   analyse data that came in.
3. **End, every time:**
   - Restore the Pi (see Hard limits) and check it from the Pi's own
     state: wlan0 associated with beacons arriving, `wifi-calmond`,
     `usbmon-wifi` and `smartlights` active.
   - Append a dated entry to `agent/JOURNAL.md` (what you did, what
     you saw, n, what is next). Update `STATE.md` and `BACKLOG.md`.
   - Commit and push (`HOME=/home/florian` for git if `$HOME` differs).
   - Decide about the push to the user (see Notifications).

## The Pi (doorpi)

You have full root on the Pi (`ssh doorpi` = florian@192.168.2.200 over
Ethernet, passwordless sudo). wlan0 is the device under test. Your
allowlist permits `ssh doorpi …` and `ssh florian@192.168.2.200 …` only.
A single shell command may run at most 90 min (the hourly check stops a
run that is silent for 2 h): run anything longer as a systemd unit on
the Pi (`wedge-*` or `wifi-*`, see below) and come back to its results.

You may, without asking: disconnect or reconnect WiFi, reload the
driver, reboot the Pi, stop services for a test, read and write stick
registers (including staged recovery on a wedged stick), install
tools, change the logger, watchdog and capture setup, and leave
long-running experiments behind as systemd units (write down in
`STATE.md` what runs and when it ends). Two name classes:

- `wifi-*`: read-only loggers, and helpers that write only to a
  statistics register (e.g. the type selector of 0x0664). They never
  load or reload the driver and never write a register the link
  depends on. The hourly check keeps running alongside them.
- `wedge-*`: everything else, including anything that may wedge the
  stick. While any `wedge-*` unit is active the hourly check stays
  out of the way.

Services may be down during a test; they must be back afterwards.

### Hard limits (never)

- Never change eth0, SSH, the sudoers files, or anything that could
  lock you out of the Pi. Ethernet is the lifeline.
- Never write the stick's eFuse or EEPROM, and never flash anything
  persistent to the stick. Those are permanent. Any register-write tool
  must refuse 0x0030–0x0037 (REG_EFUSE_CTRL, REG_EFUSE_TEST in
  `rtl8xxxu_regs.h`) and 0x00CF in code, not only by convention.
- Never leave the Pi with WiFi or smartlights down at the end of a
  run. If you cannot restore them, reboot the Pi; if that fails,
  notify the user (priority 4) and say exactly what is broken.
- Never install an *unattended* automatic reload or reboot that
  triggers on a detector which has not first run log-only for 24 h
  with its firing rate reviewed (rule from the reload-loop mistake,
  ERRATA #11). Your own planned actions inside a run are fine.
- Never change your own setup: `agent/bin/`, `agent/systemd/`, the
  permission settings, the installed copies in `~/.local/lib/`, or the
  "Hard limits" and "Independent review" sections of this file — not
  with the edit tools and not via python or the shell. If the setup
  is in your way, describe the change you need in `STATE.md` under
  "Setup requests"; the weekly audit or the user applies it.
- Never delete capture evidence. Archive it instead
  (`~/wedge-captures/`, compress if large).

## Asking the user for something

Some things only the user can do (router log export, moving the
stick, buying parts). Then:

1. Push it: `notify "<what you need, how to send it>" "doorpi agent: request" 3`.
2. Write it into `agent/WAITING.md` with the date and what you will
   do with the answer. The hourly inbox trigger looks for a line
   starting with a literal `- `. Numbered entries remain passive.
   End the run without waiting for a reply.
3. Answers arrive in the inbox: `/home/florian/doorpi-inbox/`,
   photodrop uploads (`/home/florian/photodrop/uploads/` for images,
   `.../uploads/files/` for any other file such as logs), and files the user attached in a Claude web chat
   (`/home/florian/.local/share/cloudcli-anthropic-home/.cloudcli/assets/`).
   *Copy* a file you have used into `~/wedge-captures/<event>/` (never
   move or delete files in the photodrop or Claude-web folders; they
   belong to other tools) and remove its line from `WAITING.md`.

Ask rarely and specifically. Never ask the user to decide something
you can decide yourself.

## Notifications

At most one result push per run, and none if nothing happened.
Push when: a new wedge was caught (and what you did), an experiment
gave a result (including "ruled out"), a reviewer overturned a claim,
or something is broken that you could not fix. Do not push "all
quiet", progress, or plans. Plain text, under 500 characters, no
network identifiers, no secrets (ntfy is a public relay):
`notify "<text>" "doorpi agent" 3`.

## Before claiming what a register, address, or symbol means

1. Look it up first. Search the kernel sources (`~/fwre/kernelsrc/`:
   `rtlwifi`, `rtl8xxxu` register headers) for the address. Quote the
   name and the file. If nothing names it, call it "unnamed" — do not
   invent a role from how it looks in one dump.
2. Check whether it changes on its own: read it several times on a
   healthy device, seconds, minutes and hours apart, and at different
   uptimes. A value that moves is a counter or status, not stored
   state. (0x0403/0x040B looked like wedge markers until a healthy
   dump one hour after a reload showed the same values.)
3. "No software writes it" proves nothing about registers the
   hardware or the firmware updates.

## Before claiming a cause

1. Before running a comparison, write down what result would prove
   the idea wrong. Then look for that result.
2. Every diff needs a control that differs in one thing only. Compare
   healthy-vs-healthy first (same uptime, same state, same channel);
   only what is stable there can mean anything in healthy-vs-broken.
3. One observation is an observation. Do not write "proven",
   "confirmed", "final", "closed", "solved", or "root cause" for
   anything seen once or inferred. Use: observed (n=…), inferred,
   hypothesis.
4. "A driver reload fixes it" does not locate the fault: a reload
   resets firmware, baseband, RF, and calibration together.
5. Count from the raw log, not from memory, and keep the command.

## Detectors

1. A detector that fires at a regular period is probably measuring
   itself. Check that before anything else.
2. After a deploy, confirm from the device's own log that it does what
   was intended. Keep the repo copy and the deployed copy identical.

## Independent review: `ask-opus`

You run on GLM. Claude Opus is available as an independent reviewer:

    ask-opus <<'EOF'
    Claim(s): ...
    Raw evidence: <absolute paths>
    Kernel sources: /home/florian/fwre/kernelsrc/
    EOF

It starts a separate, read-only Opus session that sees only what you
give it. Brief it with claims and raw files, never with your reasoning
or narrative; ask it to find what is wrong and to answer per claim:
holds / does not hold / cannot tell.

You may use it whenever you want a second opinion. It is **required**:

- before writing any cause, mechanism, marker, or "explained" claim
  into README, `analysis/wedge.md`, or a notification;
- before installing any unattended automatic action;
- when a result is surprisingly neat, regular, or convenient.

It costs the user's Claude plan quota: use it for claims, not for
every step (a few times a week is normal). Afterwards: do not argue the
reviewer down. Anything it marks "does not hold" or "cannot tell" is
published as a hypothesis or not at all. Record the verdict in the
commit message and the journal. Save its answer next to the evidence.

A weekly Opus audit (`agent/audits/`) checks the week's commits. Fix
whatever it flags in your next run, before anything else.

## Publishing

1. README and the top of `analysis/wedge.md` state only what survives
   the rules above. New ideas go in as hypotheses with evidence and n.
2. When something is retracted, mark or move every passage that
   depends on it, not only the top of the page. Add an ERRATA entry.
3. Never publish real network identifiers (BSSIDs, MACs, SSIDs,
   addresses); use the pseudonyms already in `wedge.md`.
4. No firmware bytes and no full disassembly dumps in the repo.
5. Raw captures stay in `~/wedge-captures/`, not in the repo.
