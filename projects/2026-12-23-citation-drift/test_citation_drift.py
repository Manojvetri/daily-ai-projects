import unittest

from citation_drift import locate


class CitationTests(unittest.TestCase):
    def test_shifted_quote(self):
        self.assertEqual(locate("New: Retry.", "Retry.")["matches"], [{"start": 5, "end": 11}])

    def test_ambiguous_and_disambiguated(self):
        self.assertEqual(locate("A Retry. B Retry.", "Retry.")["status"], "ambiguous")
        self.assertEqual(locate("A Retry. B Retry.", "Retry.", prefix="B ")["status"], "resolved")

    def test_missing(self):
        self.assertEqual(locate("Wait.", "Retry.")["status"], "missing")

    def test_overlapping(self):
        self.assertEqual(len(locate("aaa", "aa")["matches"]), 2)
