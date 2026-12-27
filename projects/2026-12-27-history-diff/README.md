# History Diff

Compare saved chatbot request histories to catch dropped system messages or changed turns before running a model comparison. The report includes roles and zero-based, half-open message spans. Message content stays out of the report. Supply normalized message lists containing only role and content strings.

Requires Python 3.11+ with no dependencies.

```sh
python -m unittest -v
python history_diff.py demo.json
python history_diff.py demo.json --fail-on-change
```

Four tests passed. In the synthetic demo, the CLI detected one deleted system message and the optional gate returned exit code 1. It compares recorded inputs exactly. The demo uses synthetic text and performs no inference.

- [Ollama chat API](https://docs.ollama.com/api/chat) informed the message history format.
- [Python difflib documentation](https://docs.python.org/3/library/difflib.html) informed the sequence comparison and change spans.
