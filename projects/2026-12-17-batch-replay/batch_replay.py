"""Replay request arrivals through a single-worker inference batcher."""
import argparse
from bisect import bisect_right
import json
from math import ceil
from pathlib import Path


def replay(arrivals, capacity, wait_ms, fixed_ms, per_request_ms):
    if (type(capacity) is not int or capacity < 1
            or any(type(v) is not int or v < 0 for v in (wait_ms, fixed_ms, per_request_ms))):
        raise ValueError("Expected a positive capacity and nonnegative integer timings.")
    if not isinstance(arrivals, list) or not arrivals or any(
        type(v) is not int or v < 0 for v in arrivals
    ) or arrivals != sorted(arrivals):
        raise ValueError("Expected a nonempty sorted list of nonnegative integer arrivals.")

    available = 0
    index = 0
    batches = []
    latencies = []
    while index < len(arrivals):
        first = arrivals[index]
        full_index = index + capacity - 1
        deadline = first + wait_ms
        ready = min(deadline, arrivals[full_index]) if full_index < len(arrivals) else deadline
        dispatch = max(ready, available)
        stop = bisect_right(arrivals, dispatch, index, min(index + capacity, len(arrivals)))
        size = stop - index
        available = dispatch + fixed_ms + size * per_request_ms
        batches.append({"dispatch_ms": dispatch, "finish_ms": available, "size": size})
        latencies.extend(available - arrival for arrival in arrivals[index:stop])
        index = stop

    return {
        "batches": batches,
        "latency_ms": latencies,
        "p95_latency_ms": sorted(latencies)[ceil(0.95 * len(latencies)) - 1],
        "makespan_ms": available - arrivals[0],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--capacity", type=int, default=4)
    parser.add_argument("--wait-ms", type=int, default=6)
    parser.add_argument("--fixed-ms", type=int, default=10)
    parser.add_argument("--per-request-ms", type=int, default=2)
    args = parser.parse_args()
    try:
        arrivals = json.loads(args.trace.read_text(encoding="utf-8"))
        result = replay(arrivals, args.capacity, args.wait_ms, args.fixed_ms, args.per_request_ms)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
