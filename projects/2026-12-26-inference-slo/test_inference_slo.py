import unittest

from inference_slo import audit


class AuditTests(unittest.TestCase):
    def test_target_is_inclusive(self):
        row = {"prompt_tokens": 511, "ttft_ms": 500, "status": "ok"}
        self.assertEqual(audit([row], 500)["good_fraction"], 1)

    def test_boundary_and_slow_request(self):
        row = {"prompt_tokens": 512, "ttft_ms": 501, "status": "ok"}
        self.assertEqual(audit([row], 500)["cohorts"]["long"]["slow"], 1)

    def test_errors_count_without_latency(self):
        row = {"prompt_tokens": 12, "ttft_ms": None, "status": "error"}
        self.assertEqual(audit([row], 500)["cohorts"]["short"]["error"], 1)
        self.assertEqual(audit([row], 500)["good_fraction"], 0)

    def test_missing_success_latency_is_invalid(self):
        row = {"prompt_tokens": 12, "ttft_ms": None, "status": "ok"}
        with self.assertRaises(ValueError):
            audit([row], 500)
