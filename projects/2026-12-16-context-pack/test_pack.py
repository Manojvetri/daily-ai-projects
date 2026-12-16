import unittest

from pack import pack


class PackTests(unittest.TestCase):
    def test_two_short_passages_beat_top_scored_passage(self):
        items = [
            {"id": "long", "tokens": 8, "value": 10},
            {"id": "short-a", "tokens": 5, "value": 7},
            {"id": "short-b", "tokens": 5, "value": 7},
        ]
        self.assertEqual(pack(items, 10), {
            "ids": ("short-a", "short-b"), "tokens": 10, "value": 14,
        })

    def test_same_passage_cannot_be_reused(self):
        self.assertEqual(pack([{"id": "a", "tokens": 2, "value": 3}], 10)["tokens"], 2)

    def test_tie_prefers_fewer_tokens(self):
        items = [{"id": "a", "tokens": 4, "value": 3}, {"id": "b", "tokens": 2, "value": 3}]
        self.assertEqual(pack(items, 4)["ids"], ("b",))

    def test_duplicate_ids_fail(self):
        item = {"id": "a", "tokens": 1, "value": 1}
        with self.assertRaises(ValueError):
            pack([item, item], 2)
