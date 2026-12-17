import unittest

from batch_replay import replay


class BatchTests(unittest.TestCase):
    def test_full_batch_dispatches_before_deadline(self):
        result = replay([0, 2, 4, 6], 4, 20, 10, 2)
        self.assertEqual(result["batches"], [{"dispatch_ms": 6, "finish_ms": 24, "size": 4}])
        self.assertEqual(result["latency_ms"], [24, 22, 20, 18])

    def test_sparse_arrivals_dispatch_at_deadline(self):
        result = replay([0, 20], 4, 5, 10, 2)
        self.assertEqual([batch["dispatch_ms"] for batch in result["batches"]], [5, 25])

    def test_busy_worker_dispatches_queued_batch_on_release(self):
        result = replay([0, 0, 1, 2], 2, 10, 10, 2)
        self.assertEqual([batch["dispatch_ms"] for batch in result["batches"]], [0, 14])

    def test_serial_baseline_and_invalid_trace(self):
        self.assertEqual(replay([0, 2, 4, 6], 1, 0, 10, 2)["p95_latency_ms"], 42)
        with self.assertRaises(ValueError):
            replay([2, 1], 4, 5, 10, 2)
