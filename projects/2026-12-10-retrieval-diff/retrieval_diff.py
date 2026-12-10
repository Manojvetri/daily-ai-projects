"""Compare two ranked retrieval runs on identical relevance labels."""
import argparse
import json
from pathlib import Path


def score(ranking, relevant, k):
    unique = list(dict.fromkeys(ranking))[:k]
    hits = [rank for rank, doc in enumerate(unique, 1) if doc in relevant]
    return len(hits) / len(relevant), 1 / hits[0] if hits else 0.0


def compare(labels, baseline, candidate, k):
    if k < 1 or not labels or any(not docs for docs in labels.values()):
        raise ValueError("Provide positive k and at least one relevant document per query.")
    if set(labels) != set(baseline) or set(labels) != set(candidate):
        raise ValueError("Labels and both runs must contain the same query IDs.")
    rows = []
    for query, relevant in sorted(labels.items()):
        before = score(baseline[query], set(relevant), k)
        after = score(candidate[query], set(relevant), k)
        rows.append({
            "query": query,
            "baseline": dict(zip(("recall", "reciprocal_rank"), before)),
            "candidate": dict(zip(("recall", "reciprocal_rank"), after)),
        })
    averages = {
        run: {metric: sum(row[run][metric] for row in rows) / len(rows)
              for metric in ("recall", "reciprocal_rank")}
        for run in ("baseline", "candidate")
    }
    return {
        "k": k, "averages": averages, "queries": rows,
        "regressions": [row["query"] for row in rows if any(
            row["candidate"][metric] < row["baseline"][metric]
            for metric in ("recall", "reciprocal_rank"))],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--k", type=int, default=2)
    parser.add_argument("--fail-on-regression", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.fixture.read_text(encoding="utf-8"))
        result = compare(data["labels"], data["baseline"], data["candidate"], args.k)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(args.fail_on_regression and bool(result["regressions"]))


if __name__ == "__main__":
    raise SystemExit(main())
