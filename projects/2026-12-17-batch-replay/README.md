# Batch Replay

Replay a request-arrival trace to compare inference batching policies without a GPU. A single worker serves requests FIFO and starts when a batch is full or its oldest request reaches the configured batching delay. Requests can wait longer when the worker is busy.

Requires Python 3.11+ and uses only the standard library. The trace is a nonempty JSON array of sorted arrival times in integer milliseconds.

```sh
python -m unittest -v
python batch_replay.py demo.json --capacity 1 --wait-ms 0
python batch_replay.py demo.json --capacity 4 --wait-ms 6
```

The simulated service time is 10 ms per batch plus 2 ms per request by default. Latency runs from arrival through batch completion. P95 uses the nearest-rank rule. The fixed service model does not exercise live inference or model token-level scheduling.

## Verified demo

Four tests passed. On the four-request synthetic trace, batching cut simulated makespan from 48 ms to 24 ms and P95 latency from 42 ms to 24 ms. The first request's latency rose from 12 ms to 24 ms.

## Research

- [NVIDIA Triton dynamic batching](https://github.com/triton-inference-server/server/blob/main/docs/user_guide/batcher.md) informed the maximum queue-delay rule.
- [vLLM scheduler configuration](https://docs.vllm.ai/en/latest/api/vllm/config/scheduler/) provides context for token-level scheduling outside this simulator's scope.
