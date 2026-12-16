# Context Pack

Select whole retrieved passages for a RAG prompt under a token budget. An exact 0/1 knapsack calculation maximizes the sum of supplied relevance values. Ties favor the lower token count, then the first optimum encountered in input order. Output IDs retain input order.

Requires Python 3.11+ with no dependencies.

```sh
python -m unittest -v
python pack.py demo.json --budget 10
```

Input is a list of unique passage IDs, positive integer token costs and nonnegative integer relevance values. Count costs with the deployment tokenizer and reserve space for prompt scaffolding and output separately. The implementation is intended for modest candidate sets and budgets up to 32,768 tokens. It optimizes additive scores and does not measure answer quality or run a model.

## Verified demo

Four tests passed. The synthetic CLI demo selected two passages totaling 10 tokens and 14 relevance points. The single highest-scored passage had 10 relevance points at a cost of 8 tokens.

## Research

- [Google OR-Tools knapsack guide](https://developers.google.com/optimization/pack/knapsack) informed the capacity and value formulation.
- [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) motivated choosing context deliberately. The project measures packing only.
