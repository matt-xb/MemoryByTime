"""Private, dedicated Git data branch. Never check out a remote working tree."""
from datetime import date
import os
from pathlib import Path
import re
import subprocess
import tempfile

import journal
import transfer


BRANCH = 'refs/heads/memorybytime-v1'


def git(folder, *args, body=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_TERMINAL_PROMPT='0', GIT_SSH_COMMAND='ssh -o BatchMode=yes -o StrictHostKeyChecking=yes')
    cmd = ['git', '-c', 'user.name=MemoryByTime', '-c', 'user.email=local@example.invalid',
           '-c', 'commit.gpgsign=false', '-c', 'protocol.allow=never', '-c', 'protocol.ssh.allow=always',
           '-c', 'protocol.file.allow=always', *args]
    try:
        return subprocess.run(cmd, cwd=folder, env=env, input=body or b'', capture_output=True,
                              timeout=90, check=True).stdout
    except subprocess.SubprocessError as exc:
        raise ValueError(f'Git {args[0]} failed; verify target, access and concurrent changes') from exc


def target(root, value):
    if Path(value).is_absolute():
        path = transfer.outside(root, value)
        journal.regular(path, directory=True)
        if git(path, 'rev-parse', '--is-bare-repository').strip() != b'true':
            raise ValueError('Expected a dedicated bare repository')
        return str(path)
    if not re.fullmatch(r'ssh://(?:[\w.-]+@)?[a-zA-Z0-9][\w.-]*(?::\d+)?/[\w./-]+\.git', value):
        raise ValueError('Expected an absolute bare repository path or private ssh:// URL')
    return value


def head(repo, url):
    output = git(repo, 'ls-remote', '--heads', url, BRANCH)
    return output.split()[0].decode() if output else None


def fetch(repo, url, peer, previous):
    if not previous:
        return
    git(repo, 'fetch', '--no-tags', '--depth=1', url, BRANCH)
    if git(repo, 'rev-parse', 'FETCH_HEAD').decode().strip() != previous:
        raise ValueError('Remote advanced; preview again')
    files = {}
    for entry in git(repo, 'ls-tree', '-rz', 'FETCH_HEAD').split(b'\0'):
        if not entry:
            continue
        meta, name = entry.decode().split('\t', 1)
        mode, kind, oid = meta.split()
        if mode != '100644' or kind != 'blob' or not re.fullmatch(r'timeline\.toml|daily/[0-9]{4}-[0-9]{2}-[0-9]{2}\.md', name):
            raise ValueError('Unexpected files on data branch')
        if name != transfer.TIMELINE:
            date.fromisoformat(name[6:16])
        files[name] = oid
    if transfer.TIMELINE not in files:
        raise ValueError('Missing data branch timeline')
    for name, oid in files.items():
        (peer / name).write_bytes(git(repo, 'cat-file', 'blob', oid))


def push(repo, url, previous, data):
    # Stage exact bytes, without clean filters, path expansion or a working-tree checkout.
    for name, body in data.items():
        oid = git(repo, 'hash-object', '-w', '--stdin', body=body).decode().strip()
        git(repo, 'update-index', '--add', '--cacheinfo', '100644', oid, name)
    tree = git(repo, 'write-tree').decode().strip()
    parent = ['-p', previous] if previous else []
    commit = git(repo, 'commit-tree', tree, *parent, '-m', 'Update reviewed journal data').decode().strip()
    git(repo, 'push', url, f'{commit}:{BRANCH}')
    if head(repo, url) != commit:
        raise ValueError('Remote verification failed; inspect before retrying')
    return commit


def sync(root, value, apply=False):
    url = target(root, value)
    with tempfile.TemporaryDirectory() as d:
        repo = Path(d)
        peer = repo / 'data'
        transfer.hub(root, peer)
        git(repo, 'init', '--quiet')
        previous = head(repo, url)
        fetch(repo, url, peer, previous)
        remote = transfer.collect(peer)
        with transfer.lock(root):
            local = transfer.collect(root)
            result, merged = transfer.plan(local, remote)
            result['revision'] = previous
            if apply and not result['conflicts']:
                if remote != merged:
                    result['revision'] = push(repo, url, previous, merged)
                elif previous != head(repo, url):
                    raise ValueError('Remote advanced; preview again')
                transfer.update(root, local, merged)
                if transfer.collect(root) != merged:
                    raise ValueError('Local verification failed')
                result['mode'] = 'verified'
            return result
