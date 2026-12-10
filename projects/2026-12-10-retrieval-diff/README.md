# Retrieval Diff

Compare two RAG retrievers and flag individual queries that lose evidence, even when average scores stay flat. The optional exit code makes this usable as a pre-merge check.

Requires Python 3.11+ with no third-party dependencies.

```sh
python -m unittest -v
python retrieval_diff.py demo.json --k 2
python retrieval_diff.py demo.json --k 2 --fail-on-regression
```

The fixture is one JSON object containing three maps keyed by matching query IDs. Each label list contains relevant document IDs. The baseline and candidate lists contain document IDs in rank order. Duplicate results are removed before truncation. An empty ranking scores zero. Recall is the relevant fraction found within the cutoff. Reciprocal rank is the inverse rank of the first relevant result within that cutoff. The report includes both run averages and any queries where either metric dropped. The gate returns 1 for a regression and 2 for invalid input.

The synthetic demo measures ranking quality only. It does not run an LLM or measure answer accuracy.

[NIST trec_eval](https://github.com/usnistgov/trec_eval) informed the separation of relevance judgments from retrieval runs and the choice of recall and reciprocal rank. This project applies a cutoff to both measures and compares changes per query.

## Verified demo

All four tests passed. Both synthetic runs had recall@2 of 1.0 and mean reciprocal rank@2 of 0.75. The gate returned exit code 1 because billing's reciprocal rank fell from 1.0 to 0.5.
