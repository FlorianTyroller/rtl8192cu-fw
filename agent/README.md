# Agent setup (homesever)

Everything lives on homesever as florian's systemd *user* units, per the
house skill `scheduled-tasks`. Scripts: `~/.local/lib/homebots/doorpi-agent/`
(versioned here in `agent/bin/`, installed by `agent/bin/install`).

| Unit | When | What |
|---|---|---|
| `doorpi-check.timer` | hourly :07 | No LLM. Reads the Pi's state. Wedge now → starts `doorpi-agent@wedge`. New inbox file → `doorpi-agent@inbox`. Agent run silent > 2 h → stops it. No agent running and the Pi unhealthy for 2 checks → last-resort restore (driver reload, then reboot) and a push. |
| `doorpi-agent@daily.timer` | daily 08:30 | The daily investigation run. |
| `doorpi-agent@<reason>.service` | on demand | One GLM 5.4 session (`claude -p --model opus` with the z.ai env). Serialised by a lock; no time limit. |
| `doorpi-audit.timer` | Sun 17:00 | Read-only Opus audit of the week's commits → `agent/audits/YYYY-MM-DD.md`, committed. |

- `ask-opus` (on PATH for the agent): read-only Opus review session.
- Run logs: `~/.local/share/doorpi-agent/runs/` (stream-json transcripts).
- Inbox: `~/doorpi-inbox/` (plus photodrop and Claude-web uploads, see CLAUDE.md).
- Start a run by hand: `systemctl --user start doorpi-agent@manual`.
- Pause everything: `systemctl --user stop doorpi-check.timer doorpi-agent@daily.timer`.

Files the agent keeps: `STATE.md` (now), `BACKLOG.md` (next), `JOURNAL.md`
(history, append-only), `WAITING.md` (requests to the user).
