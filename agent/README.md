# Agent setup (homesever)

The automation runs as florian's systemd user units on homesever.
[CLAUDE.md](../CLAUDE.md) describes the investigation procedure.
See [STATE](STATE.md) for the last device check and the [report record](../analysis/upstream.md)
for the published linux-wireless thread. Florian handles correspondence.

| Unit | When | What |
|---|---|---|
| `doorpi-check.timer` | hourly :07 | Checks the Pi, starts wedge or inbox runs and watches for stalled runs. No LLM. |
| `doorpi-agent-daily.timer` | daily 08:30 | Starts the daily investigation with a 250-turn cap. |
| `doorpi-agent@<reason>.service` | on demand | One GLM 5.4 session (`claude -p --model opus` with the z.ai environment). A lock serializes runs. The stall threshold is two hours of silence. |
| `doorpi-audit.timer` | Sun 17:00 | Read-only Opus audit of the week's commits → `agent/audits/YYYY-MM-DD.md`, committed. |

The hourly check can restart monitored Pi services after two consecutive
failed checks with no agent running. Automatic driver reload and reboot
are log-only (`RESCUE=0`). The inbox trigger checks for a line beginning
with `- ` in [WAITING.md](WAITING.md). The numbered router-log request
is passive.

- `ask-opus` (on PATH for the agent): read-only Opus review session.
- Run logs: `~/.local/share/doorpi-agent/runs/` (stream-json transcripts).
- Inbox: `~/doorpi-inbox/` (plus photodrop and Claude-web uploads, see CLAUDE.md).
- Start a run by hand: `systemctl --user start doorpi-agent@manual`.
- Pause the hourly and daily jobs with `systemctl --user stop doorpi-check.timer doorpi-agent-daily.timer`. The weekly audit has its own timer.

## Watchdog deployment pending • Dec 23, 2026

The Dec 21 and 22 daily jobs stopped at startup because the installed
watchdog used the previous run's transcript. Both installed scripts in
`~/.local/lib/homebots/doorpi-agent/` still matched commit `e6a48fb` on
Dec 23. The two missing collections leave gaps in the A/B comparison.

Deploy the revised `doorpi-check` and `doorpi-agent` together. The agent publishes its
systemd invocation ID, reason and transcript path in `active-run` while it
holds the lock. The hourly check ignores older transcripts and the weekly
audit. Direct shell runs without a systemd invocation are outside the stall
guard. Run `python3 -m unittest discover -s agent/tests` for offline tests.

The full installer is `agent/bin/install`. To update only these scripts
from the repo root between runs, the operator can use

```sh
dest="$HOME/.local/lib/homebots/doorpi-agent"
install -m 755 agent/bin/doorpi-check agent/bin/doorpi-agent "$dest/"
cmp agent/bin/doorpi-agent "$dest/doorpi-agent"
cmp agent/bin/doorpi-check "$dest/doorpi-check"
```

The units are unchanged. After the next scheduled run check the journal
with `journalctl --user -u doorpi-check -u doorpi-agent@daily --since today`
and check `runs.log` for the new transcript and exit code.

Files the agent keeps: `STATE.md` (now), `BACKLOG.md` (next), `JOURNAL.md`
(history, append-only), `WAITING.md` (requests to the user).
