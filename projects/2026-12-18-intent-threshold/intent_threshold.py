"""Evaluate confidence thresholds for a chatbot intent classifier."""
import argparse
from itertools import groupby
import json
from pathlib import Path


def evaluate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty JSON array of predictions.")
    for row in rows:
        confidence = row["confidence"]
        if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1.")
        for field in ("expected", "predicted"):
            if not isinstance(row[field], str) or not row[field].strip():
                raise ValueError("Intent labels must be nonempty strings.")

    ranked = sorted(rows, key=lambda row: row["confidence"], reverse=True)
    accepted = correct = 0
    results = []
    for threshold, group in groupby(ranked, key=lambda row: row["confidence"]):
        for row in group:
            accepted += 1
            correct += row["expected"] == row["predicted"]
        results.append({
            "threshold": threshold,
            "accepted": accepted,
            "abstained": len(rows) - accepted,
            "coverage": accepted / len(rows),
            "accepted_accuracy": correct / accepted,
        })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    try:
        rows = json.loads(args.predictions.read_text(encoding="utf-8"))
        results = evaluate(rows)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
