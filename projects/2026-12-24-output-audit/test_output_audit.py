import unittest

from output_audit import audit, classify


class OutputAuditTests(unittest.TestCase):
    def test_valid_reply(self):
        self.assertEqual(classify('{"intent":"queue","reply":"Please wait."}'), "accepted")

    def test_nonstandard_json_and_duplicates(self):
        for raw in ('{"x":NaN}', '{"intent":"queue","intent":"other"}'):
            with self.subTest(raw=raw):
                self.assertEqual(classify(raw), "invalid_json")

    def test_contract_failures(self):
        for raw in ('[]', '{"intent":"queue","reply":"  "}',
                    '{"intent":"wrong","reply":"Hello"}',
                    '{"intent":"queue","reply":"Hello","extra":true}'):
            with self.subTest(raw=raw):
                self.assertEqual(classify(raw), "invalid_contract")

    def test_empty_audit(self):
        self.assertEqual(audit([]), {"total": 0, "counts": {
            "accepted": 0, "invalid_json": 0, "invalid_contract": 0,
        }, "results": []})
