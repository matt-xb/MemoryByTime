"""Install or operate a single-writer MemoryByTime workspace. Python 3.11+."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import tempfile
import tomllib
import uuid

import memory
import journal
import recall
import transfer
import workflow
import semantic
import remote


ROOT = Path(__file__).resolve().parent
DEFAULT = Path.home() / 'MemoryByTime-private'
MARKER = '.memorybytime-v1'
FILES = ('memory.py', 'start.py', 'journal.py', 'recall.py', 'transfer.py', 'workflow.py',
         'remote.py', 'semantic.py', 'requirements-mcp.txt', 'requirements-semantic.txt', 'AGENTS.md')


def read(folder):
    path = folder / 'timeline.toml'
    journal.regular(path)
    return memory.load(path) if path.stat().st_size else []


def capture(folder, text):
    journal.screen(text)
    # One approved event per call. Validate the entire proposed timeline before replacing it.
    path = folder / 'timeline.toml'
    with (folder / '.writer').open('x') as lock:
        try:
            rows = read(folder)
            record = tomllib.loads(text)
            if set(record) != {'event'} or not isinstance(record['event'], list) or len(record['event']) != 1:
                raise ValueError('Provide exactly one [[event]] on stdin')
            event = record['event'][0]
            if not isinstance(event, dict) or 'id' not in event:
                raise ValueError('Missing event id')
            if event in rows:
                return 'unchanged'
            if event.get('recorded') != date.today():
                raise ValueError('Use today as recorded; effective may differ')
            tmp = folder / (uuid.uuid4().hex + '.tmp')
            try:
                with tmp.open('xb') as out:
                    out.write(path.read_bytes() + b'\n' + text.encode('utf8') + b'\n')
                if memory.load(tmp) != rows + [event]:
                    raise ValueError('Unexpected edit to prior history')
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
            return 'added'
        finally:
            lock.close()
            (folder / '.writer').unlink()


def check():
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        (folder / 'timeline.toml').touch()
        today = date.today()
        sample = f'''[[event]]
id = 'demo'
topic = 'demo.paper'
value = 'Matte'
source = 'Fictional proof'
effective = {today}
recorded = {today}'''
        capture(folder, sample)
        rows = read(folder)
        if (memory.view(rows, 'demo.paper', today, today)['active_ids'] != ['demo']
                or memory.review(rows, today, today)['items']):
            raise ValueError('Self-test failed')


def install(folder):
    check()
    if folder == ROOT or ROOT in folder.parents or any((p / '.git').exists() for p in [folder, *folder.parents]):
        raise ValueError('Choose a private location outside Git and the source directory')
    if not folder.exists():
        folder.mkdir(mode=0o700)
        (folder / 'daily').mkdir(mode=0o700)
        (folder / 'inbox').mkdir(mode=0o700)
        (folder / 'routine.toml').write_text('history = false\n', encoding='utf8')
        for name in FILES:
            with (folder / name).open('xb') as dest:
                dest.write((ROOT / name).read_bytes())
        (folder / 'timeline.toml').touch(exist_ok=False)
        (folder / MARKER).touch(exist_ok=False)
    elif not (folder / MARKER).is_file():
        raise ValueError('Existing folder is not a managed workspace; choose another path')
    for name in FILES:
        path = folder / name
        if path.is_symlink() or path.read_bytes() != (ROOT / name).read_bytes():
            raise ValueError(f'{name} differs; inspect before upgrading. Nothing overwritten.')
    journal.regular(folder / 'daily', directory=True)
    return {'workspace': str(folder), 'events': len(read(folder)), 'self_test': 'passed',
            'personalization': 'not configured by installer', 'schedules': 'not configured by installer'}


def main():
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('init').add_argument('--home', type=Path, default=DEFAULT)
    audit = commands.add_parser('audit', help='Check dated file presence only; no content access')
    audit.add_argument('--profile', required=True, type=Path)
    audit.add_argument('--end', type=date.fromisoformat, default=date.today())
    audit.add_argument('--days', type=int, default=7)
    commands.add_parser('find').add_argument('phrase')
    search = commands.add_parser('search')
    search.add_argument('query')
    search.add_argument('--model', type=Path)
    commands.add_parser('read-ref').add_argument('ref')
    commands.add_parser('serve').add_argument('--model', type=Path)
    commands.add_parser('model-download').add_argument('folder', type=Path)
    commands.add_parser('index').add_argument('folder', type=Path)
    commands.add_parser('history').add_argument('--apply', action='store_true')
    commands.add_parser('integration')
    commands.add_parser('report').add_argument('--day', type=date.fromisoformat, default=date.today())
    dossier = commands.add_parser('dossier')
    dossier.add_argument('kind', choices=journal.KINDS)
    dossier.add_argument('--topic')
    routine = commands.add_parser('routine')
    routine.add_argument('period', choices=['daily', 'weekly'])
    routine.add_argument('--apply', action='store_true')
    git = commands.add_parser('git-sync')
    git.add_argument('target')
    git.add_argument('--apply', action='store_true')
    commands.add_parser('session').add_argument('--apply', action='store_true')
    commands.add_parser('hub-init').add_argument('dest', type=Path)
    commands.add_parser('backup').add_argument('dest', type=Path)
    restore = commands.add_parser('restore')
    restore.add_argument('snapshot', type=Path)
    restore.add_argument('dest', type=Path)
    sync = commands.add_parser('sync')
    sync.add_argument('peer', type=Path)
    sync.add_argument('--apply', action='store_true')
    commands.add_parser('import-notes').add_argument('--apply', action='store_true')
    for cmd in ('capture', 'note', 'daily', 'weekly', 'topics', 'doctor'):
        commands.add_parser(cmd)
    query = commands.add_parser('ask')
    query.add_argument('topic')
    query.add_argument('--at', type=date.fromisoformat, default=date.today())
    query.add_argument('--known', type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    today = date.today()
    try:
        if args.command == 'audit':
            result = journal.audit(args.profile, args.end, args.days)
        elif args.command == 'init':
            result = install(args.home.expanduser().resolve())
        elif not (ROOT / MARKER).is_file():
            parser.error('Run init first, then use start.py in the private workspace')
        elif args.command == 'session':
            result = recall.session(ROOT / 'daily', json.loads(sys.stdin.buffer.read().decode('utf-8-sig')), args.apply)
        elif args.command == 'model-download':
            result = semantic.download(args.folder)
        elif args.command == 'index':
            result = semantic.build(ROOT, args.folder, recall.records(ROOT))
        elif args.command == 'search':
            result = recall.search(ROOT, args.query, args.model)
        elif args.command == 'history':
            result = workflow.history(ROOT, args.apply)
        elif args.command == 'integration':
            result = workflow.integration(ROOT)
        elif args.command == 'report':
            result = workflow.dossier(ROOT, day=args.day)
        elif args.command == 'git-sync':
            result = remote.sync(ROOT, args.target, args.apply)
        elif args.command == 'dossier':
            result = workflow.dossier(ROOT, args.kind, args.topic)
        elif args.command == 'routine':
            result = workflow.routine(ROOT, args.period, args.apply)
            if args.period == 'weekly':
                result['review'] = memory.review(read(ROOT), today, today)
        elif args.command == 'read-ref':
            result = recall.read_ref(ROOT, args.ref)
        elif args.command == 'serve':
            return recall.serve(ROOT, args.model)
        elif args.command == 'hub-init':
            result = transfer.hub(ROOT, args.dest)
        elif args.command == 'sync':
            result = transfer.sync(ROOT, args.peer, args.apply)
        elif args.command == 'backup':
            result = transfer.backup(ROOT, args.dest)
        elif args.command == 'restore':
            result = transfer.restore(ROOT, args.snapshot, args.dest)
        elif args.command in ('note', 'import-notes'):
            item = json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
            single = args.command == 'note'
            result = journal.ingest(ROOT / 'daily', [item] if single else item, single or args.apply)
        elif args.command == 'find':
            result = journal.find(ROOT / 'daily', args.phrase)
        elif args.command == 'capture':
            result = {'status': capture(ROOT, sys.stdin.buffer.read().decode('utf-8-sig'))}
        else:
            rows = read(ROOT)
            if args.command == 'doctor':
                check()
                journal.regular(ROOT / 'daily', directory=True)
                result = {'events': len(rows), 'self_test': 'passed', 'today': today}
            elif args.command == 'ask':
                result = memory.view(rows, args.topic, args.at, args.known)
            elif args.command == 'topics':
                result = sorted({e['topic'] for e in rows if e['recorded'] <= today})
            elif args.command == 'daily':
                result = {'date': today, 'journal': journal.coverage(ROOT / 'daily', today, 1),
                          'recorded': [e['id'] for e in rows if e['recorded'] == today],
                          'effective': [e['id'] for e in rows if e['effective'] == today and e['recorded'] <= today]}
            else:
                result = memory.review(rows, today, today)
                result['journal'] = journal.coverage(ROOT / 'daily', today)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, default=str, ensure_ascii=False, indent=2))
    if isinstance(result, dict) and result.get('sync', result).get('conflicts'):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
