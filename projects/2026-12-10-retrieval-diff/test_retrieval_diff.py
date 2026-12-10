import unittest

from retrieval_diff import compare, score


class RetrievalDiffTests(unittest.TestCase):
    def test_duplicates_do_not_occupy_ranks(self):
        self.assertEqual(score(["x", "x", "a"], {"a"}, 2), (1, 0.5))

    def test_cutoff(self):
        self.assertEqual(score(["x", "a"], {"a"}, 1), (0, 0))

    def test_mismatched_queries(self):
        with self.assertRaises(ValueError):
            compare({"q": ["a"]}, {}, {"q": ["a"]}, 2)

    def test_aggregate_tie_can_hide_a_regression(self):
        report = compare(
            {"a": ["1"], "b": ["2"]},
            {"a": ["1"], "b": []},
            {"a": [], "b": ["2"]}, 2,
        )
        self.assertEqual(report["averages"]["baseline"], report["averages"]["candidate"])
        self.assertEqual(report["regressions"], ["a"])
