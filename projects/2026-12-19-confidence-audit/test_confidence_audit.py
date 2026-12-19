import unittest

from confidence_audit import audit


class CalibrationTests(unittest.TestCase):
    def test_endpoints(self):
        report = audit([{"confidence": 0, "correct": False},
                        {"confidence": 1, "correct": True}], 2)
        self.assertEqual(report["ece"], 0)
        self.assertEqual(report["brier_correctness"], 0)
        self.assertEqual([row["count"] for row in report["nonempty_bins"]], [1, 1])

    def test_brier_can_be_nonzero_when_ece_is_zero(self):
        report = audit([{"confidence": 0.5, "correct": True},
                        {"confidence": 0.5, "correct": False}], 2)
        self.assertEqual(report["ece"], 0)
        self.assertEqual(report["brier_correctness"], 0.25)

    def test_weighting_and_boundary(self):
        report = audit([{"confidence": 0.5, "correct": False},
                        {"confidence": 0, "correct": False},
                        {"confidence": 0, "correct": False}], 2)
        self.assertAlmostEqual(report["ece"], 1 / 6)
        self.assertEqual(report["nonempty_bins"][1]["lower"], 0.5)

    def test_invalid_values(self):
        for row in [{"confidence": float("nan"), "correct": False},
                    {"confidence": 0.8, "correct": 1}]:
            with self.assertRaises(ValueError):
                audit([row])
        with self.assertRaises(ValueError):
            audit([])
