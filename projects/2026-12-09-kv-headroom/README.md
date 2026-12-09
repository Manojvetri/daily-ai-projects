# KV Headroom

Estimate whether an additional request fits a local LLM server's KV-cache budget. The planner accounts for active reservations, the new prompt, and reserved output tokens. It works as a preflight tool for dense decoder-only models with a uniform cache layout.

## Run

Requires Python 3.11 or newer and uses the standard library.

```sh
python -m unittest -v
python headroom.py --layers 32 --kv-heads 8 --head-dim 128 --cache-mib 512 --active 1024 --prompt 2048 --output 1024
```

`--active` can be repeated. Use each active sequence's cached tokens plus its remaining output reservation. Supply the budget reserved for cache after accounting for model weights and other runtime allocations.

## Calculation and scope

Bytes per token are two (key and value) times layers, KV heads, head dimension, and bytes per element. Use the number of KV heads rather than query heads for grouped-query attention. The planner can reject a request before decoding if its full output reservation would exceed the budget.

This is analytical sizing. It does not run a model or measure VRAM. Allocator overhead, block rounding, sliding windows, prefix sharing and quantization metadata are outside the estimate. The bundled demo uses synthetic model dimensions.

## Sources

- [Hugging Face cache strategies](https://huggingface.co/docs/transformers/main/en/kv_cache) informed the distinction between dense cache allocations and alternative strategies.
- [Hugging Face LLM optimization guide](https://huggingface.co/docs/transformers/main/en/llm_tutorial_optimization) informed the separation of model memory and generation-time cache.

## Verified demo

All four tests passed. The CLI admitted exactly 4,096 reserved tokens in a 512 MiB cache at 128 KiB per token. Increasing the output by one token was rejected, with a 131,072-byte shortfall.
