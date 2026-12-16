"""Select whole passages under a caller-supplied context budget."""
import argparse
import json
from pathlib import Path


def pack(passages, budget):
    if type(budget) is not int or not 0 <= budget <= 32768:
        raise ValueError("Budget must be an integer between 0 and 32768.")
    seen = set()
    plans = [(0, ())] * (budget + 1)
    for passage in passages:
        name, cost, value = (passage[key] for key in ("id", "tokens", "value"))
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Passage IDs must be unique nonblank strings.")
        seen.add(name)
        if type(cost) is not int or cost < 1 or type(value) is not int or value < 0:
            raise ValueError("Token costs must be positive and values nonnegative integers.")
        for capacity in range(budget, cost - 1, -1):
            previous_value, previous_ids = plans[capacity - cost]
            if previous_value + value > plans[capacity][0]:
                plans[capacity] = (previous_value + value, previous_ids + (name,))
    best_value = plans[budget][0]
    used = next(capacity for capacity, plan in enumerate(plans) if plan[0] == best_value)
    return {"ids": plans[used][1], "tokens": used, "value": best_value}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--budget", type=int, required=True)
    args = parser.parse_args()
    try:
        passages = json.loads(args.fixture.read_text(encoding="utf-8"))
        if not isinstance(passages, list):
            raise ValueError("The fixture must be a JSON list.")
        result = pack(passages, args.budget)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
