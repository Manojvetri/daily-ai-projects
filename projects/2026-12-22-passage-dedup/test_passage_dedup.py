import unittest

from passage_dedup import deduplicate


class PassageTests(unittest.TestCase):
    def test_case_and_punctuation_normalize(self):
        result = deduplicate([{"id": "a", "text": "Retry the request."},
                              {"id": "b", "text": "RETRY the request!"}])
        self.assertEqual(result["duplicates"], [
            {"removed": "b", "retained": "a", "similarity": 1.0},
        ])

    def test_near_match_and_distinct_passage(self):
        result = deduplicate([
            {"id": "a", "text": "retry after five seconds"},
            {"id": "b", "text": "retry after five seconds please"},
            {"id": "c", "text": "invoices arrive every month"},
        ], threshold=0.65)
        self.assertEqual([row["id"] for row in result["retained"]], ["a", "c"])
        self.assertAlmostEqual(result["duplicates"][0]["similarity"], 2 / 3)

    def test_short_passages(self):
        result = deduplicate([{"id": "a", "text": "backoff"},
                              {"id": "b", "text": "BACKOFF"}])
        self.assertEqual(len(result["duplicates"]), 1)

    def test_invalid_inputs(self):
        row = {"id": "a", "text": "retry"}
        for entries in ([row, row], [{"id": "a", "text": "!!!"}]):
            with self.assertRaises(ValueError):
                deduplicate(entries)
        with self.assertRaises(ValueError):
            deduplicate([], threshold=0)
