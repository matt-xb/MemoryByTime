import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from memory import load, view, review


class Timeline(unittest.TestCase):
    def setUp(self):
        self.events = load(Path(__file__).parent / 'examples/story.toml')

    def test_late_entry(self):
        day = date(2025, 3, 5)
        self.assertEqual(view(self.events, 'studio.review', day, day)['active_ids'], ['review-1'])
        self.assertEqual(view(self.events, 'studio.review', day, date(2025, 3, 8))['active_ids'], ['review-2'])

    def test_future_not_active(self):
        v = view(self.events, 'studio.review', date(2025, 2, 28), date.max)
        self.assertEqual(v['active_ids'], ['review-1'])

    def test_conflict_and_expiry(self):
        for day, expected in [(date(2025, 3, 2), 'conflict'), (date(2025, 4, 1), 'unknown')]:
            self.assertEqual(view(self.events, 'studio.room', day, day)['status'], expected)

    def test_history_and_no_revival(self):
        self.events[1]['until'] = date(2025, 5, 1)
        v = view(self.events[::-1], 'studio.review', date.max, date.max, True)
        self.assertEqual((v['status'], len(v['events'])), ('unknown', 2))

    def test_invalid_link(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.toml'
            text = (Path(__file__).parent / 'examples/story.toml').read_text(encoding='utf8')
            path.write_text(text.replace("['review-1']", "['room-1']"), encoding='utf8')
            with self.assertRaises(ValueError):
                load(path)

    def test_review(self):
        day = date(2025, 3, 5)
        items = review(self.events, day, day)['items']
        self.assertEqual([x['issue'] for x in items], ['expiring', 'conflict'])
        self.assertEqual(len(review(self.events, day, day, 4)['items']), 1)

    def test_review_no_future_leak(self):
        day = date(2025, 3, 5)
        self.events[-1]['recorded'] = date(2025, 3, 7)
        self.assertEqual(len(review(self.events, day, day)['items']), 1)

    def test_scheduled_handoff(self):
        day = date(2025, 3, 5)
        self.events.append(dict(self.events[-1], id='loan-2', effective=date(2025, 3, 10),
                                until=date(2025, 4, 1)))
        self.assertEqual(len(review(self.events, day, day)['items']), 1)
