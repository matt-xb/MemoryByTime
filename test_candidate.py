from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import journal
import recall
import remote
import semantic
import start
import transfer
import workflow


class Candidate(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.a, self.b = self.base / 'A', self.base / 'B'
        start.install(self.a)
        start.install(self.b)
        self.repo = self.base / 'private.git'
        self.backups = self.base / 'snapshots'
        self.backups.mkdir()
        self.export = self.a / 'inbox' / 'selected.jsonl'
        self.msg = dict(type='event_msg', timestamp='2025-02-01T12:00:00',
                        payload=dict(type='user_message', message='Tested matte paper'))

    def cli(self, root, *args):
        p = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(root / 'start.py'), *args],
                           capture_output=True, encoding='utf8', timeout=90)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_daily_git_recovery(self):
        remote.git(self.base, 'init', '--bare', str(self.repo))
        profile = f'history = true\ngit = "{self.repo.as_posix()}"\nbackups = "{self.backups.as_posix()}"\n'
        (self.a / 'routine.toml').write_text(profile, encoding='utf8')
        self.export.write_text(json.dumps(self.msg), encoding='utf8')
        self.assertFalse(self.cli(self.a, 'integration')['installed_by_this_command'])
        self.assertEqual(self.cli(self.a, 'routine', 'daily')['history']['new'], 1)
        self.assertEqual(transfer.collect(self.a), {'timeline.toml': b''})
        first = self.cli(self.a, 'routine', 'daily', '--apply')
        self.assertTrue(first['sync']['revision'])
        second = self.cli(self.a, 'routine', 'daily', '--apply')
        self.assertEqual(first['sync']['revision'], second['sync']['revision'])
        self.assertEqual(second['history']['unchanged_files'], 1)
        names = remote.git(self.repo, 'ls-tree', '-r', '--name-only', remote.BRANCH).splitlines()
        self.assertEqual(names, [b'daily/2025-02-01.md', b'timeline.toml'])
        self.cli(self.b, 'git-sync', self.repo, '--apply')
        self.assertEqual(self.cli(self.b, 'search', 'matte')[0]['line'], 3)
        journal.ingest(self.b / 'daily', [dict(kind='project', topic='catalog', summary='Approved',
                                                source='Proof', date='2025-02-01')], True)
        self.cli(self.b, 'git-sync', self.repo, '--apply')
        self.assertEqual(self.cli(self.a, 'routine', 'weekly')['sync']['changes'][0]['direction'], 'pull')
        self.cli(self.a, 'git-sync', self.repo, '--apply')
        self.assertEqual(self.cli(self.a, 'dossier', 'project', '--topic', 'catalog')['total'], 1)
        self.assertEqual(self.cli(self.a, 'report', '--day', '2025-02-01')['total'], 2)
        restored = self.base / 'recovered'
        self.cli(self.a, 'restore', next(self.backups.iterdir()), restored)
        self.assertIn('matte', recall.search(restored, 'paper')[0]['text'])
        self.assertFalse((restored / 'inbox').exists())

    def test_conflict_does_not_push_or_overwrite(self):
        remote.git(self.base, 'init', '--bare', str(self.repo))
        for root, text in ((self.a, 'one'), (self.b, 'two')):
            (root / 'daily' / '2025-01-01.md').write_text(text, encoding='utf8')
        first = remote.sync(self.a, str(self.repo), True)
        self.assertEqual(remote.sync(self.b, str(self.repo), True)['mode'], 'blocked')
        self.assertEqual(remote.head(self.repo, str(self.repo)), first['revision'])
        self.assertEqual((self.b / 'daily' / '2025-01-01.md').read_text(), 'two')
        with self.assertRaises(ValueError):
            remote.target(self.a, 'https://example.invalid/public.git')

    def test_history_filters_and_resume(self):
        messages = [self.msg, dict(role='assistant', text='ignored'),
                    dict(role='user', date='2025-01-01', text='password: fictional'),
                    dict(role='user', text='unknown date')]
        self.export.write_text('\n'.join(map(json.dumps, messages)), encoding='utf8')
        result = workflow.history(self.a, True)
        self.assertEqual((result['new'], result['skipped_messages']), (1, 2))
        self.export.write_text(json.dumps(self.msg) + '\n{', encoding='utf8')
        with self.assertRaises(ValueError):
            workflow.history(self.a, True)
        self.export.write_text(json.dumps(self.msg) + '\n' + json.dumps(dict(role='user', date='2025-01-01', text='late')), encoding='utf8')
        self.assertEqual(workflow.history(self.a, True)['new'], 1)
        obj = {'author': {'role': 'user'}, 'content': {'content_type': 'text', 'parts': ['Early']},
               'create_time': 1710000000}
        (self.a / 'inbox' / 'conversations.json').write_text(json.dumps([{'mapping': {'a': {'message': obj}}}]))
        self.assertEqual(workflow.history(self.a, True)['new'], 1)
        self.assertEqual(workflow.dossier(self.a, 'session')['total'], 3)

    def test_profiles_and_defaults(self):
        self.export.write_text(json.dumps(self.msg))
        self.assertNotIn('history', workflow.routine(self.a, 'daily', True))
        for kind in ['device', 'preference', 'project']:
            journal.ingest(self.a / 'daily', [dict(kind=kind, topic='demo', date=str(date.today()),
                                                   summary=kind, source='Review')], True)
            self.assertEqual(workflow.dossier(self.a, kind)['total'], 1)
        self.assertEqual(workflow.routine(self.a, 'daily')['today'], 3)
        with self.assertRaises(ValueError):
            workflow.routine(self.a, 'weekly', True)

    def test_cross_platform_append_preserves_bytes(self):
        path = self.a / 'daily' / '2025-01-01.md'
        original = b'# 2025-01-01\r\n\r\n- [lesson] demo: First (source: demo)\r\n'
        path.write_bytes(original)
        journal.ingest(self.a / 'daily', [dict(kind='lesson', topic='demo', date='2025-01-01',
                                               summary='Second', source='demo')], True)
        self.assertTrue(path.read_bytes().startswith(original))

    @unittest.skipUnless(os.getenv('MBT_TEST_MODEL'), 'Set MBT_TEST_MODEL to a verified E5 directory')
    def test_semantic_retrieval_and_incremental_index(self):
        folder = Path(os.environ['MBT_TEST_MODEL'])
        texts = ['Airplanes travel between airports.', 'A cookbook contains recipes.', 'Paper samples are matte.']
        notes = [dict(kind='lesson', topic='demo', date='2025-02-01', summary=text, source='Example') for text in texts]
        journal.ingest(self.a / 'daily', notes, True)
        self.assertEqual(semantic.build(self.a, folder, recall.records(self.a))['embedded'], 3)
        self.assertEqual(semantic.build(self.a, folder, recall.records(self.a))['embedded'], 0)
        query = '哪种交通工具在天上飞'
        self.assertEqual(recall.search(self.a, query), [])
        self.assertIn('Airplanes', recall.search(self.a, query, folder)[0]['text'])
        self.assertNotIn('.vectors.json', transfer.collect(self.a))
