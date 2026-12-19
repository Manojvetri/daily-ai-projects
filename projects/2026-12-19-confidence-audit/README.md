# Confidence Audit

Check whether a classifier's reported confidence matches how often its selected answer is correct. The CLI reports reliability bins, expected calibration error (ECE), and the binary Brier loss for the event that the selected answer is correct.

Requires Python 3.11+ and uses only the standard library.

```sh
python -m unittest -v
python confidence_audit.py demo.json --bins 5
```

Supply a JSON array with a numeric confidence between zero and one and a Boolean correctness flag per recorded prediction. Equal-width bins are left-inclusive and right-exclusive, with 1 included in the last bin. ECE weights absolute bin gaps by sample count. Brier correctness loss averages squared errors between confidence and the observed correctness flag.

## Verified demo

All four tests passed. On four synthetic predictions, the 0.9 confidence group was correct half the time. The overall ECE was 0.20 and the Brier correctness loss was 0.33. Results depend on the sample and, for ECE, bin resolution. This audit operates on recorded predictions.

## Research

- [Guo et al., On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html) informed the confidence-to-accuracy comparison and ECE.
- [scikit-learn probability calibration guide](https://scikit-learn.org/stable/modules/calibration.html) informed the reliability-bin report and distinction between calibration and Brier loss.
