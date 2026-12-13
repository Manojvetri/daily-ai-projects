# Corpus Sync

A dependency-free Python CLI for keeping a SQLite lexical retrieval corpus current. Changed documents replace old text, deleted documents disappear from search, and retrying the same snapshot makes zero changes. Searches return document IDs and text suitable for a downstream RAG step.

Requires Python 3.11 or newer with SQLite FTS5 enabled. Use a fresh database file for the demo. Supply a complete JSON object of document IDs and text for each sync. IDs omitted from that object are removed from the index.

```sh
python -m unittest -v
python corpus_sync.py demo.db sync before.json
python corpus_sync.py demo.db search ten
python corpus_sync.py demo.db sync after.json
python corpus_sync.py demo.db search ten
python corpus_sync.py demo.db search minute
python corpus_sync.py demo.db sync after.json
```

The CLI applies changes in one write transaction and uses SQLite ranking. It scans document bodies to compare snapshots, so it's intended for small collections. The fictional demo runs real SQLite queries and does not call a model.

- [SQLite FTS5](https://sqlite.org/fts5.html) informed the virtual table, MATCH queries, and rank order.
- [SQLite transactions](https://sqlite.org/lang_transaction.html) explains the immediate write transaction used for snapshot replacement.

## Verified results

All four tests passed. The demo indexed two synthetic documents, then updated one and removed one. A search for the stale term returned zero results, the replacement term found the revised document, and a repeat sync changed zero documents.
