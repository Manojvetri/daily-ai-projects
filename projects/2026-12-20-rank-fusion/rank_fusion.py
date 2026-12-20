"""Fuse ranked retrieval lists and explain every score contribution."""
import argparse
import json
import math
from pathlib import Path


def fuse(rankings, constant=60, window=50):
    if type(constant) is not int or constant < 1 or type(window) is not int or window < 1:
        raise ValueError("Rank constant and window must be positive integers.")
    if not isinstance(rankings, dict) or not rankings:
        raise ValueError("Expected an object mapping retriever names to ranked document lists.")

    by_document = {}
    for retriever, ranking in sorted(rankings.items()):
        if not isinstance(ranking, list) or any(
            not isinstance(doc, str) or not doc.strip() for doc in ranking
        ):
            raise ValueError("Rankings must be lists of nonblank document IDs.")
        unique = list(dict.fromkeys(ranking))
        for rank, doc in enumerate(unique[:window], 1):
            by_document.setdefault(doc, {})[retriever] = rank

    rows = []
    for doc, ranks in by_document.items():
        terms = {name: 1 / (constant + rank) for name, rank in ranks.items()}
        rows.append({
            "id": doc, "score": math.fsum(terms.values()),
            "ranks": ranks, "contributions": terms,
        })
    return sorted(rows, key=lambda row: (-row["score"], row["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rankings", type=Path)
    parser.add_argument("--constant", type=int, default=60)
    parser.add_argument("--window", type=int, default=50)
    args = parser.parse_args()
    try:
        rankings = json.loads(args.rankings.read_text(encoding="utf-8"))
        result = fuse(rankings, args.constant, args.window)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
