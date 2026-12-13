import sqlite3
import unittest
from contextlib import closing

from corpus_sync import initialize, search, sync


class CorpusTests(unittest.TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))
        initialize(self.db)

    def test_revision_removes_stale_terms(self):
        sync(self.db, {"queue": "Retry after ten seconds."})
        sync(self.db, {"queue": "Back off for a minute."})
        self.assertEqual(search(self.db, "ten"), [])
        self.assertEqual(search(self.db, "minute")[0]["id"], "queue")

    def test_removal_and_retry(self):
        sync(self.db, {"a": "billing policy", "b": "queue policy"})
        self.assertEqual(sync(self.db, {"b": "queue policy"}), {
            "updated": 0, "removed": 1, "total": 1,
        })
        self.assertEqual(sync(self.db, {"b": "queue policy"})["removed"], 0)
        self.assertEqual(search(self.db, "billing"), [])

    def test_invalid_snapshot_preserves_previous_data(self):
        sync(self.db, {"queue": "backoff"})
        with self.assertRaises(ValueError):
            sync(self.db, {"queue": None})
        self.assertEqual(search(self.db, "backoff")[0]["id"], "queue")

    def test_punctuation_is_literal_input(self):
        sync(self.db, {"queue": "backoff"})
        self.assertEqual(search(self.db, '() - "'), [])
        self.assertEqual(search(self.db, 'backoff"')[0]["id"], "queue")
