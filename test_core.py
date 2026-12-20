import asyncio
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import recall
import start
import transfer


class Core(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.a, self.b, self.hub = [self.base / name for name in ('one', 'two', 'hub')]
        start.install(self.a)
        start.install(self.b)
        transfer.hub(self.a, self.hub)
        self.note = {'date': '2025-01-01', 'role': 'user', 'approved': True, 'text': '展示样本 projector'}
        self.session = {'topic': 'demo', 'source': 'Fictional', 'messages': [self.note,
                        dict(self.note, approved=False, text='excluded'), dict(self.note, role='assistant', text='ignored')]}
        self.path = self.a / 'daily' / '2025-01-01.md'

    def add(self, root, text):
        obj = dict(self.session, messages=[dict(self.note, text=text)])
        return recall.session(root / 'daily', obj, True)

    def test_approved_only_and_stale_ref(self):
        self.assertEqual(recall.session(self.a / 'daily', self.session, False)['new'], 1)
        self.assertFalse(self.path.exists())
        recall.session(self.a / 'daily', self.session, True)
        self.assertEqual(len(list(recall.records(self.a))), 1)
        hit = recall.search(self.a, '展示')[0]
        self.assertEqual(recall.search(self.a, 'projecotr')[0]['ref'], hit['ref'])
        self.assertIn('projector', recall.read_ref(self.a, hit['ref'])['text'])
        self.add(self.a, 'second')
        for ref in (hit['ref'], '../timeline.toml'):
            with self.assertRaises(ValueError):
                recall.read_ref(self.a, ref)

    def test_data_only_round_trip(self):
        self.add(self.a, 'first')
        (self.a / 'private').mkdir()
        (self.a / 'private' / 'example').write_text('excluded')
        (self.a / 'daily' / 'config.md').write_text('excluded')
        self.assertEqual(transfer.sync(self.a, self.hub)['mode'], 'preview')
        self.assertFalse((self.hub / 'daily' / self.path.name).exists())
        transfer.sync(self.a, self.hub, True)
        self.assertFalse((self.hub / 'private').exists())
        self.assertFalse((self.hub / 'daily' / 'config.md').exists())
        transfer.sync(self.b, self.hub, True)
        self.add(self.b, 'second')
        transfer.sync(self.b, self.hub, True)
        transfer.sync(self.a, self.hub, True)
        self.assertIn('second', self.path.read_text(encoding='utf8'))
        self.assertFalse(transfer.sync(self.a, self.hub, True)['changes'])

    def test_conflict_blocks_all_changes(self):
        self.add(self.a, 'left')
        self.add(self.b, 'right')
        self.note['date'] = '2025-01-02'
        self.add(self.b, 'other')
        transfer.sync(self.b, self.hub, True)
        result = transfer.sync(self.a, self.hub, True)
        self.assertEqual(result['mode'], 'blocked')
        self.assertIn('left', self.path.read_text(encoding='utf8'))
        self.assertFalse(self.path.with_name('2025-01-02.md').exists())

    def test_backup_restore_and_tamper(self):
        self.add(self.a, 'first')
        dest, restored = self.base / 'snapshot', self.base / 'restored'
        (self.a / 'timeline.toml').write_bytes((start.ROOT / 'examples/story.toml').read_bytes())
        self.assertEqual(transfer.backup(self.a, dest)['verified_files'], 2)
        transfer.restore(self.a, dest, restored)
        self.assertEqual(transfer.collect(self.a), transfer.collect(restored))
        with self.assertRaises(FileExistsError):
            transfer.restore(self.a, dest, restored)
        (dest / 'daily' / self.path.name).write_bytes(b'changed')
        with self.assertRaises(ValueError):
            transfer.restore(self.a, dest, self.base / 'rejected')
        self.assertFalse((self.base / 'rejected').exists())

    def test_reject_sensitive_and_busy(self):
        with self.assertRaises(ValueError):
            self.add(self.a, 'password: fictional')
        self.assertFalse(self.path.exists())
        with self.assertRaises(ValueError):
            transfer.backup(self.a, self.a / 'backup')
        (self.hub / 'daily' / '.writer').touch()
        with self.assertRaises(FileExistsError):
            transfer.sync(self.a, self.hub, True)
        self.assertFalse((self.a / '.writer').exists())
        self.assertTrue((self.hub / 'daily' / '.writer').exists())

    def test_linked_file_not_collected(self):
        other = self.base / 'unrelated.md'
        other.write_bytes(b'fictional')
        self.path.hardlink_to(other)
        with self.assertRaises(ValueError):
            transfer.backup(self.a, self.base / 'snapshot')
        self.assertFalse((self.base / 'snapshot').exists())

    def test_sensitive_manual_change_blocks_transfer_and_search(self):
        self.path.write_text('- [session] demo: password: fictional', encoding='utf8')
        with self.assertRaises(ValueError):
            transfer.sync(self.a, self.hub, True)
        with self.assertRaises(ValueError):
            recall.search(self.a, 'demo')
        self.assertFalse((self.hub / 'daily' / self.path.name).exists())

    @unittest.skipUnless(importlib.util.find_spec('mcp'), 'Optional MCP SDK not installed')
    def test_stdio(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        async def run():
            params = StdioServerParameters(command=sys.executable,
                                           args=['-X', 'utf8', '-B', str(self.a / 'start.py'), 'serve'])
            async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as client:
                await client.initialize()
                self.assertEqual({t.name for t in (await client.list_tools()).tools}, {'search_notes', 'read_note'})
                result = await client.call_tool('search_notes', {'query': 'paper'})
                ref = json.loads(result.content[0].text)['hits'][0]['ref']
                result = await client.call_tool('read_note', {'ref': ref})
                self.assertIn('paper', result.content[0].text)
                self.add(self.a, 'changed')
                stale = await client.call_tool('read_note', {'ref': ref})
                self.assertIn('stale', stale.content[0].text)

        self.add(self.a, 'paper')
        asyncio.run(asyncio.wait_for(run(), timeout=45))
