import unittest

from quantization_check import compare


class PairedTests(unittest.TestCase):
    def test_exact_discordant_tail(self):
        rows = [{"id": str(i), "reference": True, "quantized": False} for i in range(4)]
        result = compare(rows)
        self.assertEqual(result["reference_only"], 4)
        self.assertEqual(result["accuracy_delta"], -1)
        self.assertEqual(result["exact_mcnemar_p"], 0.125)

    def test_no_discordant_pairs(self):
        self.assertEqual(compare([{"id": "x", "reference": False, "quantized": False}])
                         ["exact_mcnemar_p"], 1)

    def test_same_accuracy_can_hide_different_errors(self):
        rows = [{"id": "a", "reference": True, "quantized": False},
                {"id": "b", "reference": False, "quantized": True}]
        result = compare(rows)
        self.assertEqual(result["accuracy_delta"], 0)
        self.assertEqual((result["reference_only"], result["quantized_only"]), (1, 1))

    def test_duplicate_ids_and_nonboolean_values_are_rejected(self):
        row = {"id": "a", "reference": True, "quantized": True}
        for rows in ([row, row], [{**row, "quantized": 1}]):
            with self.assertRaises(ValueError):
                compare(rows)
