"""Run both launch scripts with a temporary home and no access to live services."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

BIN = Path(__file__).resolve().parents[1] / 'bin'


class Watchdog(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.local_bin = home / '.local/bin'
        self.lib = home / '.local/lib/homebots/doorpi-agent'
        self.state = home / '.local/share/doorpi-agent'
        self.calls = home / 'calls'
        for directory in (self.lib, self.state / 'runs', home / 'rtl8192cu-fw',
                          home / '.config/cloudcli', home / '.local/bin'):
            directory.mkdir(parents=True)
        (home / '.config/cloudcli/glm.env').touch()
        self.env = dict(HOME=str(home), INVOCATION_ID='new', PATH='/usr/bin:/bin')
        for script in ('doorpi-agent', 'doorpi-check'):
            source = (BIN / script).read_text().replace('/home/florian', str(home))
            self.script(script, source)
        self.script('systemctl', '''#!/bin/sh
echo "$@" >> "$HOME/calls"
echo new
''')
        self.script('notify', '#!/bin/sh\necho notify >> "$HOME/calls"\n')
        self.script('ssh', '#!/bin/sh\necho ssh >> "$HOME/calls"\nexit 1\n')
        self.script('glm-quota', '#!/bin/sh\ndoorpi-check\n')
        self.script('claude', '#!/bin/sh\ndoorpi-check\n')
        old = self.state / 'runs/old-daily.jsonl'
        old.touch()
        os.utime(old, (1, 1))
        self.marker = self.state / 'active-run'
        self.old = old

    def script(self, name, content):
        path = self.lib / name
        path.write_text(content)
        path.chmod(0o755)
        (self.local_bin / name).symlink_to(path)

    def check_busy(self):
        subprocess.run(['flock', self.state / 'lock', self.lib / 'doorpi-check'],
                       check=True, env=self.env, stdout=subprocess.PIPE)
        return self.calls.read_text() if self.calls.exists() else ''

    def test_startup_or_audit(self):
        self.assertEqual(self.check_busy(), '')

    def test_check_during_quota_and_launch(self):
        subprocess.run([self.lib / 'doorpi-agent', 'daily'], check=True, env=self.env)
        self.assertFalse(self.calls.exists())
        self.assertFalse(self.marker.exists())
        self.assertEqual((self.state / 'check.log').read_text().count('agent running'), 2)

    def test_old_invocation(self):
        self.marker.write_text(f'old daily {self.old}\n')
        self.assertNotIn('stop', self.check_busy())

    def test_stop_only_the_stalled_service(self):
        self.marker.write_text(f'new wedge {self.old}\n')
        calls = self.check_busy().splitlines()
        self.assertEqual(calls[1:], ['--user stop doorpi-agent@wedge.service', 'notify'])
