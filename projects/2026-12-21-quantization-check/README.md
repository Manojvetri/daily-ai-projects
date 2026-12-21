# Quantization Check

Compare a reference model and a quantized variant on the same scored tasks. The Python CLI reports accuracy and paired changes so individual regressions stay visible even when aggregate accuracy moves little.

Requires Python 3.11+ with no dependencies.

```sh
python -m unittest -v
python quantization_check.py demo.json
```

Supply a JSON list of unique case IDs with Boolean `reference` and `quantized` correctness fields. Use the same prompts, scoring rules and generation settings for both runs. The exact two-sided McNemar test uses the binomial tail of the discordant cases. Its inference assumes independent pairs, and a large p-value does not establish equivalence.

## Verified demo

All four tests passed. On ten synthetic paired outcomes, accuracy went from 80% to 60%, with three regressions and one gain. The exact p-value was 0.625. The CLI consumes recorded outcomes and performs no model inference.

## Research

- [llama.cpp quantization quality tooling](https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md) motivated comparing a quantized build to a reference. This project uses task correctness as the input measure.
- [statsmodels McNemar documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html) informed the exact binomial test for paired outcomes.
