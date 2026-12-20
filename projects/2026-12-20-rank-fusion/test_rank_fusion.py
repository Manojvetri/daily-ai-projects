import unittest

from rank_fusion import fuse


class FusionTests(unittest.TestCase):
    def test_shared_second_result_ranks_first(self):
        result = fuse({"lexical": ["a", "shared"], "semantic": ["b", "shared"]})
        self.assertEqual(result[0]["id"], "shared")
        self.assertAlmostEqual(result[0]["score"], 2 / 62)
        self.assertEqual(result[0]["ranks"], {"lexical": 2, "semantic": 2})

    def test_duplicates_do_not_add_score_or_occupy_ranks(self):
        rows = fuse({"lexical": ["a", "a", "b"]}, window=2)
        self.assertEqual(rows[0]["score"], 1 / 61)
        self.assertEqual(rows[1]["ranks"], {"lexical": 2})

    def test_window_and_stable_ties(self):
        rows = fuse({"semantic": ["b", "z"], "lexical": ["a", "y"]}, window=1)
        self.assertEqual([row["id"] for row in rows], ["a", "b"])

    def test_empty_rankings_and_invalid_parameters(self):
        self.assertEqual(fuse({"lexical": []}), [])
        with self.assertRaises(ValueError):
            fuse({"lexical": []}, constant=0)
        with self.assertRaises(ValueError):
            fuse({"lexical": "doc"})
