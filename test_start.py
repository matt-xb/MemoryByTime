import json
from datetime import date
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import start


class Setup(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / 'Private notes 记忆'
        self.event = f'''[[event]]
id = 'one'
topic = 'demo.review'
value = '周四'
source = 'Fictional review'
effective = {date.today()}
recorded = {date.today()}'''

    def cli(self, *args, text=''):
        script = start.ROOT if args[0] == 'init' else self.home
        proc = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(script / 'start.py'), *args],
                              input=text, capture_output=True, encoding='utf8', timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_fresh_install_to_recall(self):
        self.assertEqual(self.cli('init', '--home', self.home)['events'], 0)
        self.assertEqual(self.cli('doctor')['self_test'], 'passed')
        self.assertEqual(self.cli('topics'), [])
        self.assertEqual(self.cli('ask', 'demo.review')['status'], 'unknown')
        self.assertEqual(self.cli('capture', text=self.event)['status'], 'added')
        self.assertEqual(self.cli('capture', text=self.event)['status'], 'unchanged')
        self.assertEqual(self.cli('init', '--home', self.home)['events'], 1)
        self.assertEqual(self.cli('ask', 'demo.review')['events'][0]['value'], '周四')
        self.assertEqual(self.cli('daily')['recorded'], ['one'])
        self.assertEqual(self.cli('weekly')['items'], [])

    def test_existing_directory(self):
        self.home.mkdir()
        with self.assertRaises(ValueError):
            start.install(self.home)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_invalid_capture_and_lock_preserve_original(self):
        start.install(self.home)
        start.capture(self.home, self.event)
        path = self.home / 'timeline.toml'
        before = path.read_bytes()
        for text in ('bad', self.event.replace('周四', '周五'), self.event + '\n' + self.event):
            with self.assertRaises(ValueError):
                start.capture(self.home, text)
        (self.home / '.writer').touch()
        with self.assertRaises(FileExistsError):
            start.capture(self.home, self.event)
        self.assertEqual(before, path.read_bytes())

    def test_edited_rules_preserved(self):
        start.install(self.home)
        rules = self.home / 'AGENTS.md'
        rules.write_text('Custom', encoding='utf8')
        with self.assertRaises(ValueError):
            start.install(self.home)
        self.assertEqual(rules.read_text(encoding='utf8'), 'Custom')
