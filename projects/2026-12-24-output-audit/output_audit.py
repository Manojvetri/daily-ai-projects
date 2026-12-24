"""Audit recorded chatbot replies against a fixed routing contract."""
import argparse
from collections import Counter
import json
from pathlib import Path


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key.")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def classify(raw):
    try:
        record = json.loads(raw, object_pairs_hook=strict_object, parse_constant=reject_constant)
    except ValueError:
        return "invalid_json"
    if not isinstance(record, dict) or set(record) != {"intent", "reply"}:
        return "invalid_contract"
    if record["intent"] not in ("billing", "queue", "other"):
        return "invalid_contract"
    if not isinstance(record["reply"], str) or not record["reply"].strip():
        return "invalid_contract"
    return "accepted"


def audit(outputs):
    if not isinstance(outputs, list) or any(not isinstance(row, str) for row in outputs):
        raise ValueError("Expected a JSON list of raw output strings.")
    results = [classify(raw) for raw in outputs]
    counts = Counter(results)
    return {
        "total": len(results),
        "counts": {key: counts[key] for key in ("accepted", "invalid_json", "invalid_contract")},
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outputs", type=Path)
    args = parser.parse_args()
    try:
        report = audit(json.loads(args.outputs.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
