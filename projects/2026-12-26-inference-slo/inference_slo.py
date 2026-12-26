"""Attribute inference latency misses to prompt-size cohorts."""
import argparse
import json
from collections import Counter
from pathlib import Path


def audit(rows, target_ms):
    if type(target_ms) is not int or target_ms < 1:
        raise ValueError("Latency target must be a positive integer.")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of requests.")
    cohorts = {name: Counter() for name in ("short", "long")}
    for row in rows:
        tokens, elapsed, status = (row[key] for key in ("prompt_tokens", "ttft_ms", "status"))
        if type(tokens) is not int or tokens < 0 or status not in ("ok", "error"):
            raise ValueError("Invalid token count or status.")
        if status == "ok" and (type(elapsed) is not int or elapsed < 0):
            raise ValueError("Successful requests need a nonnegative integer TTFT.")
        outcome = "error" if status == "error" else ("slow" if elapsed > target_ms else "good")
        cohorts["short" if tokens < 512 else "long"][outcome] += 1
    overall = sum(cohorts.values(), Counter())
    return {
        "good_fraction": overall["good"] / len(rows),
        "cohorts": {
            name: {key: counts[key] for key in ("good", "slow", "error")}
            for name, counts in cohorts.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--target-ms", type=int, default=500)
    args = parser.parse_args()
    try:
        report = audit(json.loads(args.trace.read_text(encoding="utf-8")), args.target_ms)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
