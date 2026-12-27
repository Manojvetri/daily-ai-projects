import unittest

from history_diff import compare


class HistoryTests(unittest.TestCase):
    def test_identical(self):
        self.assertTrue(compare([], [])["identical"])

    def test_missing_message(self):
        system = {"role": "system", "content": "Use the supplied documents."}
        user = {"role": "user", "content": "What is the policy?"}
        change, = compare([system, user], [user])["changes"]
        self.assertEqual(change["operation"], "delete")
        self.assertEqual(change["baseline_roles"], ["system"])

    def test_changed_content_is_not_echoed(self):
        before = [{"role": "user", "content": "First question"}]
        after = [{"role": "user", "content": "Second question"}]
        report = compare(before, after)
        self.assertEqual(report["changes"][0]["operation"], "replace")
        self.assertNotIn("First question", repr(report))

    def test_invalid_history(self):
        with self.assertRaises(ValueError):
            compare([{"role": "user"}], [])
