import unittest

from intent_threshold import evaluate


class ThresholdTests(unittest.TestCase):
    def test_confidence_ties_are_admitted_together(self):
        rows = [
            {"expected": "billing", "predicted": "billing", "confidence": 0.8},
            {"expected": "billing", "predicted": "queue", "confidence": 0.8},
        ]
        self.assertEqual(evaluate(rows), [{
            "threshold": 0.8, "accepted": 2, "abstained": 0,
            "coverage": 1, "accepted_accuracy": 0.5,
        }])

    def test_high_confidence_can_trade_coverage_for_accuracy(self):
        rows = [
            {"expected": "a", "predicted": "b", "confidence": 0.4},
            {"expected": "a", "predicted": "a", "confidence": 0.9},
        ]
        report = evaluate(rows)
        self.assertEqual(report[0]["coverage"], 0.5)
        self.assertEqual(report[0]["accepted_accuracy"], 1)
        self.assertEqual(report[-1]["accepted_accuracy"], 0.5)

    def test_invalid_confidence(self):
        with self.assertRaises(ValueError):
            evaluate([{"expected": "a", "predicted": "a", "confidence": float("nan")}])

    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            evaluate([])
