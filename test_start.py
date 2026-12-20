import json
from datetime import date
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import start
import journal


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

    def test_journal_workflow(self):
        start.install(self.home)
        note = dict(date=str(date.today()), kind='project', topic='展示', summary='Sample', source='A')
        old = dict(note, date='2020-01-01', source='B')
        batch = json.dumps([old, note, note])
        self.assertEqual(self.cli('import-notes', text=batch)['new'], 2)
        self.assertEqual(list((self.home / 'daily').iterdir()), [])
        self.assertEqual(self.cli('note', text=json.dumps(note))['new'], 1)
        self.assertEqual(self.cli('import-notes', '--apply', text=batch)['new'], 1)
        self.assertEqual(self.cli('import-notes', '--apply', text=batch)['duplicates'], 3)
        hits = self.cli('find', '展示')
        self.assertEqual([h['file'] for h in hits], [f'{date.today()}.md', '2020-01-01.md'])
        self.assertEqual(self.cli('weekly')['journal']['present'], [str(date.today())])
        self.assertEqual(self.cli('topics'), [])

    def test_batch_validation_precedes_write(self):
        self.home.mkdir()
        note = dict(date='2020-01-01', kind='lesson', topic='demo', summary='Sample', source='A')
        for bad in (dict(note, date='../escape'), dict(note, summary='two\nlines'), dict(note, kind='unknown')):
            with self.assertRaises(ValueError):
                journal.ingest(self.home, [note, bad], True)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_external_profile_metadata_only(self):
        self.home.mkdir()
        profile = self.home.parent / 'profile.toml'
        profile.write_text('daily_dir = ' + json.dumps(self.home.as_posix(), ensure_ascii=False), encoding='utf8')
        (self.home / '2025-01-01.md').write_bytes(b'\xff')
        (self.home / '2025-01-02.md').touch()
        self.assertEqual(journal.audit(profile, date(2025, 1, 3), 3),
                         {'present': ['2025-01-01'], 'empty': ['2025-01-02'], 'no_file': ['2025-01-03']})
        with self.assertRaises(ValueError):
            journal.audit(profile, date.today(), 367)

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
