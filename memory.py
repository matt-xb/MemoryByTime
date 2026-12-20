"""Read-only decision timeline. Python 3.11+, standard library only."""
import argparse
from datetime import date
import json
from pathlib import Path
import tomllib


def load(path):
    with path.open('rb') as f:
        events = tomllib.load(f).get('event')
    if not isinstance(events, list) or not events:
        raise ValueError('Expected at least one [[event]]')
    ids = {}
    for i, e in enumerate(events, 1):
        if not isinstance(e, dict):
            raise ValueError(f'Invalid event {i}')
        for key in ('id', 'topic', 'value', 'source'):
            if not isinstance(e.get(key), str) or not e[key].strip():
                raise ValueError(f'Event {i}: missing or invalid {key}')
        extra = set(e) - {'id', 'topic', 'value', 'source', 'effective', 'recorded',
                          'until', 'occurred', 'replaces', 'reason'}
        if extra or ('reason' in e and not isinstance(e['reason'], str)):
            raise ValueError(f'Event {i}: invalid field or reason')
        for key in ('effective', 'recorded', 'until', 'occurred'):
            if key in ('until', 'occurred') and key not in e:
                continue
            if type(e.get(key)) is not date:
                raise ValueError(f'Event {i}: use unquoted YYYY-MM-DD for {key}')
        if e['id'] in ids or ('until' in e and e['until'] <= e['effective']):
            raise ValueError(f'Event {i}: duplicate id or invalid end date')
        links = e.get('replaces', [])
        if not isinstance(links, list) or not all(isinstance(x, str) for x in links):
            raise ValueError(f'Event {i}: replaces must be a list of ids')
        ids[e['id']] = e
    for e in events:
        for key in e.get('replaces', []):
            old = ids.get(key)
            if not old or old['topic'] != e['topic'] or old['effective'] >= e['effective']:
                raise ValueError(f"{e['id']}: replacement must target an earlier event in the same topic")
    return events


def view(events, topic, at, known, history=False):
    visible = sorted((e for e in events if e['topic'] == topic and
                      e['effective'] <= at and e['recorded'] <= known),
                     key=lambda e: (e['effective'], e['recorded'], e['id']))
    replaced = {key for e in visible for key in e.get('replaces', [])}
    active = [e for e in visible if e['id'] not in replaced and
              ('until' not in e or at < e['until'])]
    status = 'unknown' if not active else 'conflict' if len(active) > 1 else 'active'
    return {'topic': topic, 'at': at, 'known': known, 'status': status,
            'active_ids': [e['id'] for e in active], 'events': visible if history else active}


def review(events, at, known, days=7):
    groups = {}
    for event in events:
        if event['recorded'] <= known:
            groups.setdefault(event['topic'], []).append(event)
    items = []
    for topic, rows in sorted(groups.items()):
        state = view(rows, topic, at, known, history=True)
        if not state['events']:
            continue
        if state['status'] != 'active':
            items.append({'topic': topic, 'issue': state['status'], 'ids': state['active_ids']})
            continue
        current = next(e for e in rows if e['id'] in state['active_ids'])
        end = current.get('until')
        if end and (end - at).days <= days:
            after = view(rows, topic, end, known)
            if after['status'] != 'active':
                items.append({'topic': topic, 'issue': 'expiring', 'until': end,
                              'ids': state['active_ids']})
    return {'at': at, 'known': known, 'days': days, 'items': items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('topic', nargs='?')
    parser.add_argument('--review', action='store_true', help='Flag conflicts, gaps and expiring decisions')
    parser.add_argument('--days', type=int, help='Review horizon in days (default: 7)')
    parser.add_argument('--at', type=date.fromisoformat, default=date.today(), help='Effective on this day')
    parser.add_argument('--known', type=date.fromisoformat, default=date.today(), help='Recorded by this day')
    parser.add_argument('--history', action='store_true')
    args = parser.parse_args()
    if args.review == bool(args.topic) or (args.review and args.history):
        parser.error('Choose TOPIC [--history] or --review')
    if args.days is not None and (not args.review or args.days < 0):
        parser.error('--days requires --review and a non-negative integer')
    try:
        events = load(args.file)
        if args.review:
            result = review(events, args.at, args.known, 7 if args.days is None else args.days)
        else:
            result = view(events, args.topic, args.at, args.known, args.history)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, default=str, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
