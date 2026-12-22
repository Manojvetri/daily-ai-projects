# Passage Dedup

Trim repeated text from a ranked set of RAG passages while keeping a record of which source IDs were removed. It uses Jaccard similarity of consecutive word shingles and checks each passage against passages already retained.

Requires Python 3.11+ with no third-party dependencies.

```sh
python -m unittest -v
python passage_dedup.py demo.json
```

Pass a JSON list of objects with unique IDs and text, ordered by retrieval priority. The CLI keeps the earliest passage when candidates meet the threshold. When a later passage matches multiple retained sources, its alias points to the highest-similarity source. Ties prefer the earlier source. Use `--threshold` or `--width` to vary the comparison.

## Verified demo

All four tests passed. The synthetic demo retained two of four passages and recorded aliases for an exact copy and a near duplicate. Their similarities were 1.0 and 0.9. The heuristic measures lexical overlap. Small differences can change meaning, even at high similarity. Use it with corpora where this trade-off is acceptable.

[Stanford Introduction to Information Retrieval, chapter 19](https://nlp.stanford.edu/IR-book/pdf/irbookprint.pdf#page=463) informed the shingling and Jaccard comparison.
