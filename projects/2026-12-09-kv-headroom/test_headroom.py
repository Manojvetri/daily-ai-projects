import unittest

from headroom import MIB, plan


class HeadroomTests(unittest.TestCase):
    def test_exact_fit(self):
        result = plan(32, 8, 128, 2, 512 * MIB, [1024], 2048, 1024)
        self.assertEqual(result["bytes_per_token"], 131072)
        self.assertEqual(result["headroom_bytes"], 0)
        self.assertTrue(result["admitted"])
        self.assertEqual(result["max_new_tokens"], 1024)

    def test_one_token_over_budget(self):
        result = plan(32, 8, 128, 2, 512 * MIB, [1024], 2048, 1025)
        self.assertFalse(result["admitted"])
        self.assertEqual(result["headroom_bytes"], -131072)

    def test_kv_heads_determine_cache_size(self):
        gqa = plan(32, 8, 128, 2, 512 * MIB, [], 1, 0)
        mha = plan(32, 32, 128, 2, 512 * MIB, [], 1, 0)
        self.assertEqual(mha["bytes_per_token"], 4 * gqa["bytes_per_token"])

    def test_invalid_geometry_and_active_tokens(self):
        with self.assertRaises(ValueError):
            plan(0, 8, 128, 2, 512 * MIB, [], 1, 0)
        with self.assertRaises(ValueError):
            plan(32, 8, 128, 2, 512 * MIB, [-1], 1, 0)


if __name__ == "__main__":
    unittest.main()
