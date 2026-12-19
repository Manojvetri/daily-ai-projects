"""Audit top-label confidence using reliability bins and correctness Brier loss."""
import argparse
import json
import math
from pathlib import Path


def audit(rows, bins=10):
    if type(bins) is not int or not 1 <= bins <= 1000:
        raise ValueError("Bin count must be between 1 and 1000.")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty JSON list.")
    groups = [[] for _ in range(bins)]
    squared_errors = []
    for row in rows:
        confidence, correct = row["confidence"], row["correct"]
        if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
            raise ValueError("Confidence must be a number between zero and one.")
        if type(correct) is not bool:
            raise ValueError("The correct field must be a boolean.")
        groups[min(int(confidence * bins), bins - 1)].append((confidence, correct))
        squared_errors.append((confidence - correct) ** 2)

    reliability = []
    for index, group in enumerate(groups):
        if group:
            size = len(group)
            reliability.append({
                "lower": index / bins, "upper": (index + 1) / bins,
                "count": size,
                "confidence": math.fsum(score for score, _ in group) / size,
                "accuracy": sum(correct for _, correct in group) / size,
            })
    return {
        "predictions": len(rows),
        "ece": math.fsum(
            row["count"] * abs(row["confidence"] - row["accuracy"])
            for row in reliability
        ) / len(rows),
        "brier_correctness": math.fsum(squared_errors) / len(rows),
        "nonempty_bins": reliability,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--bins", type=int, default=10)
    args = parser.parse_args()
    try:
        rows = json.loads(args.predictions.read_text(encoding="utf-8"))
        report = audit(rows, args.bins)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
