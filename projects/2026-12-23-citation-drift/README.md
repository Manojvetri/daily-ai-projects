# Citation Drift

Check whether a saved RAG quotation still resolves after its source document changes. The CLI searches exact text and optionally uses adjacent prefix and suffix text to disambiguate repeated quotations.

Requires Python 3.11+ with no dependencies. Offsets are zero-based Unicode character indexes in the loaded text, with an exclusive end.

```sh
python -m unittest -v
python citation_drift.py demo.txt "Retry after five seconds."
python citation_drift.py demo.txt "Retry after five seconds." --prefix "Queue B: "
```

Four tests passed. The synthetic document yielded two matches without context and one with the Queue B prefix. The tool checks quotation presence. Semantic support for an answer requires separate review.

[W3C Text Quote Selector](https://www.w3.org/TR/annotation-model/#text-quote-selector) informed the exact quote and optional adjacent context fields.
