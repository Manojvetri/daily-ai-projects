"""Compare the role and content sent to a chatbot in two request histories."""
import argparse
import difflib
import json
from pathlib import Path


def messages(history):
    if not isinstance(history, list) or any(
        not isinstance(row, dict) or set(row) != {"role", "content"}
        or not isinstance(row["role"], str) or not row["role"].strip()
        or not isinstance(row["content"], str)
        for row in history
    ):
        raise ValueError("Expected a list of messages with role and content strings.")
    return [(row["role"], row["content"]) for row in history]


def compare(baseline, candidate):
    matcher = difflib.SequenceMatcher(None, messages(baseline), messages(candidate), autojunk=False)
    changes = [
        {"operation": operation, "baseline_span": [i, j], "candidate_span": [k, l],
         "baseline_roles": [row["role"] for row in baseline[i:j]],
         "candidate_roles": [row["role"] for row in candidate[k:l]]}
        for operation, i, j, k, l in matcher.get_opcodes() if operation != "equal"
    ]
    return {"identical": not changes, "changes": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--fail-on-change", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.fixture.read_text(encoding="utf-8"))
        report = compare(data["baseline"], data["candidate"])
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(args.fail_on_change and not report["identical"])


if __name__ == "__main__":
    raise SystemExit(main())
