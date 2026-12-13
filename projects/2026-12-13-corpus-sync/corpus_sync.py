"""Synchronize a document snapshot and search the current SQLite index."""
import argparse
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def initialize(db):
    db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS corpus USING fts5(id UNINDEXED, body)")


def sync(db, documents):
    if not isinstance(documents, dict) or any(
        not key.strip() or not isinstance(body, str) or not body.strip()
        for key, body in documents.items()
    ):
        raise ValueError("Expected a JSON object of nonblank IDs and text strings.")
    with db:
        db.execute("BEGIN IMMEDIATE")
        current = dict(db.execute("SELECT id, body FROM corpus"))
        removed = current.keys() - documents.keys()
        changed = {key: body for key, body in documents.items() if current.get(key) != body}
        db.executemany("DELETE FROM corpus WHERE id = ?", [(key,) for key in removed | changed.keys()])
        db.executemany("INSERT INTO corpus(id, body) VALUES (?, ?)", changed.items())
    return {"updated": len(changed), "removed": len(removed), "total": len(documents)}


def search(db, query, limit=5):
    if limit < 1:
        raise ValueError("Limit must be positive.")
    terms = re.findall(r"[^\W_]+", query)
    if not terms:
        return []
    expression = " OR ".join(f'"{term}"' for term in terms)
    return [
        {"id": key, "body": body}
        for key, body in db.execute(
            "SELECT id, body FROM corpus WHERE corpus MATCH ? ORDER BY rank, id LIMIT ?",
            (expression, limit),
        )
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("sync").add_argument("snapshot", type=Path)
    actions.add_parser("search").add_argument("query")
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(args.database)) as db:
            initialize(db)
            result = (sync(db, json.loads(args.snapshot.read_text(encoding="utf-8")))
                      if args.action == "sync" else search(db, args.query))
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
