# Intent Threshold

A dependency-free Python CLI for choosing when a chatbot intent classifier should abstain. It reads saved predictions and reports coverage and accuracy among accepted decisions at every distinct confidence threshold.

Requires Python 3.11 or newer.

```sh
python -m unittest -v
python intent_threshold.py demo.json
```

Provide a JSON array of predictions with expected and predicted intent labels and numeric confidence between zero and one. Each row in the report accepts predictions with confidence greater than or equal to that row's threshold. Tied scores enter together.

## Verified demo

Four tests passed. On six synthetic predictions, a threshold of 0.80 accepted four and all four were correct. Accepting all six gave four correct. These numbers describe the fixture. For deployment, choose a threshold on validation data and measure it on a separate held-out set. This CLI evaluates recorded predictions without running a classifier.

[Selective Classification for Deep Neural Networks](https://papers.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html) motivated reporting the empirical trade-off between coverage and accuracy.
