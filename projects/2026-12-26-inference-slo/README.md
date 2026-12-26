# Inference SLO

Audit recorded LLM requests against a time-to-first-token target. The report shows whether misses came from slow successes or from errors and splits results at 512 prompt tokens.

Requires Python 3.11+ and the standard library.

```sh
python -m unittest -v
python inference_slo.py demo.json --target-ms 500
```

Input is a JSON list with integer prompt token counts, status of ok or error, and integer time to first token in milliseconds for successful requests. Errors can use null latency. A good request succeeds at or below the target. The good fraction uses every recorded request as its denominator.

Four tests passed. In the synthetic trace, two of four requests met the 500 ms target. The longer-prompt cohort contained one slow response and one error. This tool analyzes completed traces.

- [Google SRE Workbook](https://sre.google/workbook/implementing-slos/) informed measuring good events out of total events.
- [vLLM metrics](https://docs.vllm.ai/en/latest/design/metrics/) informed the time-to-first-token measurement.
