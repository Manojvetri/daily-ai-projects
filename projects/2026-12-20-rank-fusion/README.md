# Rank Fusion

Combine rankings from multiple RAG retrievers using reciprocal rank fusion (RRF). Each result reports its source ranks and their individual contributions, which makes blended ranking decisions inspectable.

Requires Python 3.11+ and uses the standard library.

```sh
python -m unittest -v
python rank_fusion.py demo.json
```

Provide a JSON object with retriever names as keys and document IDs in rank order as values. Each retriever contributes 1 / (rank constant + rank) per document. Set the cutoff with `--window` and the rank constant with `--constant`. Duplicate IDs keep their first occurrence within each ranking. Equal fused scores sort by document ID.

## Verified demo

All four tests passed. The synthetic example ranked billing-retry first because it appeared second in both input lists. Its fused score was approximately 0.03226, while the two first-place documents each scored about 0.01639. This fixture checks ranking mechanics. It does not measure relevance on a labeled corpus or run a model.

## Research

- [Cormack et al., Reciprocal Rank Fusion](https://research.google/pubs/reciprocal-rank-fusion-outperforms-condorcet-and-individual-rank-learning-methods/) informed the rank-based fusion rule.
- [Elasticsearch RRF documentation](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion) informed the configurable rank constant and per-list window.
