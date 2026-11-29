# Waiting for the user

- 2026-11-29 22:00 — **Passwordless sudo on doorpi for user florian is still
  not applied** (`sudo -n true` fails, checked 21:38). Without it the agent
  can read no stick register and cannot reload the driver or reboot when the
  stick wedges. From a PC terminal (asks the sudo password once; the last
  command must print "parsed OK"):
  `ssh -t florian@192.168.2.200 'echo "florian ALL=(ALL) NOPASSWD: ALL" | sudo tee /etc/sudoers.d/90-florian-agents >/dev/null && sudo chmod 440 /etc/sudoers.d/90-florian-agents && sudo visudo -c'`
  Pushed 2026-11-29 22:00 (together with the result of this run).
  Until then every run works read-only. When it is done: check
  `ssh doorpi sudo -n true`, deploy `tools/regread.py` (write path), remove
  this item.
