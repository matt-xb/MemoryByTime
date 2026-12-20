"""Explicit, data-only transfers between trusted local directories."""
from contextlib import contextmanager, ExitStack
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile

import journal
import memory


HUB = '.mbt-data-v1'
TIMELINE = 'timeline.toml'


def outside(root, dest):
    dest = Path(dest).expanduser().absolute()
    resolved = dest.resolve()
    if resolved == root or root in resolved.parents or resolved in root.parents:
        raise ValueError('Choose a separate location')
    if any((p / '.git').exists() for p in (resolved, *resolved.parents)):
        raise ValueError('Data destinations must be outside Git')
    return dest


def create(folder, data):
    folder.mkdir(mode=0o700)
    (folder / 'daily').mkdir(mode=0o700)
    for name, body in data.items():
        with (folder / name).open('xb') as stream:
            stream.write(body)


def hub(root, dest):
    dest = outside(root, dest)
    create(dest, {TIMELINE: b''})
    (dest / HUB).touch(exist_ok=False)
    return {'created': True}


def collect(folder, timeline=True):
    journal.regular(folder, directory=True)
    daily = folder / 'daily'
    journal.regular(daily, directory=True)
    names = [TIMELINE] if timeline else []
    for path in sorted(daily.iterdir()):
        if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}\.md', path.name):
            date.fromisoformat(path.stem)
            names.append('daily/' + path.name)
    data = {}
    for name in names:
        path = folder / name
        journal.regular(path)
        body = path.read_bytes()
        journal.screen(body.decode('utf8'))
        if name == TIMELINE and body:
            memory.load(path)
        data[name] = body
    return data


@contextmanager
def lock(folder):
    journal.regular(folder, directory=True)
    journal.regular(folder / 'daily', directory=True)
    with ExitStack() as stack:
        for path in (folder / '.writer', folder / 'daily' / '.writer'):
            with path.open('x'):
                pass
            stack.callback(path.unlink)
        yield


def hashes(data):
    return {name: sha256(body).hexdigest() for name, body in data.items()}


def verified(folder):
    manifest = folder / 'manifest.json'
    journal.regular(folder, directory=True)
    journal.regular(manifest)
    data = collect(folder)
    if hashes(data) != json.loads(manifest.read_text(encoding='utf8')):
        raise ValueError('Snapshot verification failed')
    return data


def backup(root, dest):
    dest = outside(root, dest)
    with lock(root):
        data = collect(root)
    create(dest, data)
    with (dest / 'manifest.json').open('x', encoding='utf8') as out:
        json.dump(hashes(data), out, sort_keys=True)
    return {'verified_files': len(verified(dest))}


def restore(root, snapshot, dest):
    dest = outside(root, dest)
    outside(snapshot.resolve(), dest)
    data = verified(snapshot)
    create(dest, data)
    if collect(dest) != data:
        raise ValueError('Restored files differ')
    (dest / HUB).touch(exist_ok=False)
    return {'restored_files': len(data)}


def plan(local, remote):
    changes, conflicts, merged = [], [], {}
    for name in sorted(local.keys() | remote.keys()):
        a, b = local.get(name), remote.get(name)
        if a == b:
            merged[name] = a
        elif a is None or (b is not None and b.startswith(a)):
            changes.append({'direction': 'pull', 'file': name})
            merged[name] = b
        elif b is None or a.startswith(b):
            changes.append({'direction': 'push', 'file': name})
            merged[name] = a
        else:
            conflicts.append(name)
    return {'mode': 'blocked' if conflicts else 'preview', 'changes': changes, 'conflicts': conflicts}, merged


def update(folder, before, merged):
    for name, body in merged.items():
        if before.get(name) == body:
            continue
        path = folder / name
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            temp = Path(tmp.name)
        try:
            temp.write_bytes(body)
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def sync(root, peer, apply=False):
    peer = outside(root, peer)
    journal.regular(peer, directory=True)
    journal.regular(peer / HUB)
    with ExitStack() as stack:
        if apply:
            for folder in (root, peer):
                stack.enter_context(lock(folder))
        local, remote = collect(root), collect(peer)
        result, merged = plan(local, remote)
        if apply and not result['conflicts']:
            update(root, local, merged)
            update(peer, remote, merged)
            if collect(root) != collect(peer):
                raise ValueError('Post-sync verification failed')
            result['mode'] = 'verified'
        return result
