"""Compare paired task outcomes from reference and quantized model runs."""
import argparse
import json
from math import comb
from pathlib import Path


def compare(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty list of paired outcomes.")
    counts = {"both_correct": 0, "reference_only": 0, "quantized_only": 0, "both_wrong": 0}
    seen = set()
    for row in rows:
        case, reference, quantized = row["id"], row["reference"], row["quantized"]
        if not isinstance(case, str) or not case.strip() or case in seen:
            raise ValueError("Case IDs must be unique nonblank strings.")
        if type(reference) is not bool or type(quantized) is not bool:
            raise ValueError("The two outcomes must be booleans.")
        seen.add(case)
        outcome = {
            (True, True): "both_correct",
            (True, False): "reference_only",
            (False, True): "quantized_only",
            (False, False): "both_wrong",
        }[reference, quantized]
        counts[outcome] += 1

    losses, gains = counts["reference_only"], counts["quantized_only"]
    discordant = losses + gains
    tail = sum(comb(discordant, k) for k in range(min(losses, gains) + 1))
    return {
        "cases": len(rows),
        **counts,
        "reference_accuracy": (counts["both_correct"] + losses) / len(rows),
        "quantized_accuracy": (counts["both_correct"] + gains) / len(rows),
        "accuracy_delta": (gains - losses) / len(rows),
        "exact_mcnemar_p": min(1.0, (2 * tail) / (2 ** discordant)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outcomes", type=Path)
    args = parser.parse_args()
    try:
        rows = json.loads(args.outcomes.read_text(encoding="utf-8"))
        result = compare(rows)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
