"""Estimate dense decoder KV-cache headroom before accepting a request."""
import argparse
import json
from decimal import Decimal, InvalidOperation

MIB = 1024 ** 2


def plan(layers, kv_heads, head_dim, element_bytes, budget_bytes, active, prompt, output):
    if min(layers, kv_heads, head_dim, element_bytes) <= 0:
        raise ValueError("Model dimensions and element size must be positive.")
    if min(budget_bytes, prompt, output, *active) < 0:
        raise ValueError("Budget and token counts must be nonnegative.")
    per_token = 2 * layers * kv_heads * head_dim * element_bytes
    admitted_bytes = (sum(active) + prompt + output) * per_token
    remaining = budget_bytes - admitted_bytes
    return {
        "bytes_per_token": per_token,
        "projected_cache_bytes": admitted_bytes,
        "admitted": remaining >= 0,
        "headroom_bytes": remaining,
        "max_new_tokens": max(0, budget_bytes // per_token - sum(active) - prompt),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("layers", "kv-heads", "head-dim", "prompt", "output"):
        parser.add_argument("--" + arg, type=int, required=True)
    parser.add_argument("--element-bytes", type=int, default=2)
    parser.add_argument("--cache-mib", type=Decimal, required=True)
    parser.add_argument("--active", type=int, action="append", default=[])
    args = parser.parse_args()
    try:
        if not args.cache_mib.is_finite() or args.cache_mib < 0:
            raise ValueError("Cache budget must be finite and nonnegative.")
        result = plan(
            args.layers, args.kv_heads, args.head_dim, args.element_bytes,
            int(args.cache_mib * MIB), args.active, args.prompt, args.output,
        )
    except (ValueError, InvalidOperation) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
