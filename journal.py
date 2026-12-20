"""Dated Markdown notes and read-only coverage checks for existing archives."""
from datetime import date, timedelta
import os
import re
from pathlib import Path
import stat
import tempfile
import tomllib


KINDS = ('project', 'device', 'preference', 'lesson', 'session', 'outcome')


def screen(text):
    # Conservative tripwire, not a substitute for reviewing the input.
    if re.search(r'(?i)-----BEGIN [^\n]*PRIVATE KEY|\bBearer\s+\S+|(?:password|passwd|api[_ -]?key|token|cookie|secret|密码|密钥|口令)[\s\x22\x27]*[:=：]|\b(?:ghp_|sk-)[\w-]{12,}', text):
        raise ValueError('Potential sensitive content; review and redact offline')


def regular(path, directory=False):
    info = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if (not expected(info.st_mode) or (not directory and info.st_nlink != 1)
            or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError('Refusing links or unexpected file types')
    return info


def coverage(folder, end, days=7):
    """Stat exactly the requested calendar filenames. Never read their contents."""
    if not 1 <= days <= 366 or days > end.toordinal():
        raise ValueError('Choose a valid period of 1 to 366 days')
    regular(folder, directory=True)
    result = {'present': [], 'empty': [], 'no_file': []}
    for offset in reversed(range(days)):
        day = (end - timedelta(days=offset)).isoformat()
        try:
            info = regular(folder / (day + '.md'))
        except FileNotFoundError:
            result['no_file'].append(day)
        else:
            result['present' if info.st_size else 'empty'].append(day)
    regular(folder, directory=True)
    return result


def audit(profile, end, days):
    regular(profile)
    with profile.open('rb') as stream:
        config = tomllib.load(stream)
    if set(config) != {'daily_dir'} or not isinstance(config['daily_dir'], str):
        raise ValueError('Expected only daily_dir in local profile')
    folder = Path(config['daily_dir'])
    if not folder.is_absolute():
        raise ValueError('Use an absolute daily_dir')
    return coverage(folder, end, days)


def format_note(item):
    fields = {'date', 'kind', 'topic', 'summary', 'source'}
    if not isinstance(item, dict) or set(item) != fields:
        raise ValueError('Expected date, kind, topic, summary and source')
    if any(not isinstance(v, str) or not v.strip() or not v.isprintable() or len(v) > 500
           for v in item.values()):
        raise ValueError('Use nonempty single-line strings up to 500 characters')
    day = date.fromisoformat(item['date'])
    if day > date.today() or item['kind'] not in KINDS:
        raise ValueError('Expected a past or current day and a supported note kind')
    line = '- [{kind}] {topic}: {summary} (source: {source})'.format(**item)
    screen(line)
    return day, line


def ingest(folder, items, apply=False):
    if not isinstance(items, list) or not 1 <= len(items) <= 500:
        raise ValueError('Expected 1 to 500 reviewed notes')
    groups = {}
    for item in items:
        day, line = format_note(item)
        groups.setdefault(day, []).append(line)
    regular(folder, directory=True)
    lock = folder / '.writer'
    if apply:
        with lock.open('x'):
            pass
    try:
        updates = {}
        count = 0
        for day, lines in groups.items():
            path = folder / f'{day}.md'
            try:
                regular(path)
            except FileNotFoundError:
                text = f'# {day}\n\n'
            else:
                text = path.read_bytes().decode('utf8')
            seen = set(text.splitlines())
            fresh = [line for line in dict.fromkeys(lines) if line not in seen]
            if fresh:
                count += len(fresh)
                updates[path] = text + ('' if text.endswith('\n') else '\n') + '\n'.join(fresh) + '\n'
        if apply:
            for path, body in updates.items():
                with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
                    temp = Path(tmp.name)
                try:
                    temp.write_bytes(body.encode('utf8'))
                    os.replace(temp, path)
                finally:
                    temp.unlink(missing_ok=True)
        return {'mode': 'apply' if apply else 'preview', 'new': count, 'duplicates': len(items) - count,
                'dates': sorted(p.stem for p in updates)}
    finally:
        if apply:
            lock.unlink()


def find(folder, phrase):
    regular(folder, directory=True)
    if not phrase.strip():
        raise ValueError('Expected a search phrase')
    hits = []
    for path in sorted(folder.glob('????-??-??.md'), reverse=True):
        try:
            day = date.fromisoformat(path.stem)
        except ValueError:
            continue
        if day > date.today():
            continue
        regular(path)
        with path.open(encoding='utf8') as stream:
            for number, line in enumerate(stream, 1):
                if line.startswith('- [') and phrase.casefold() in line.casefold():
                    screen(line)
                    hits.append({'file': path.name, 'line': number, 'text': line.strip()[:320]})
                    if len(hits) == 10:
                        return hits
    return hits
