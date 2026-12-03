# Cohen's kappa report

**Version:** 2.0  
**Freeze date:** 2026-11-27  
**Machine-readable record:** `corpus_audit/kappa_report.csv`

## Scope and interpretation

The reliability audit covers the 37 unique adjudication targets and six fields, for 222 field-level judgments. Cohen's kappa is nominal and unweighted. `UNDECIDABLE` is retained as a controlled observational label in Round 1 rather than silently dropped.

This report does **not** claim that an independent second human coder completed the corpus. The corpus remains single-coded. Round 1 compares the existing blind coding record with the pre-v2 Table A1 snapshot. Round 2 is a deterministic replay of the revised manual against adjudicated v2. Consequently, Round 2 measures rule-trace reproducibility, not independent inter-coder reliability. Independent human coding remains a release limitation and a future requirement.

## Round 1: pre-v2 baseline

| Field | n | p_o | p_e | kappa | kappa >= 0.6 |
|---|---:|---:|---:|---:|:---:|
| Family | 37 | 0.756757 | 0.407597 | 0.589396 | No |
| Axis 1 | 37 | 0.729730 | 0.369613 | 0.571263 | No |
| Axis 2 | 37 | 0.756757 | 0.370343 | 0.613689 | Yes |
| Axis 3 | 37 | 0.648649 | 0.342586 | 0.465556 | No |
| Grade | 37 | 0.648649 | 0.398101 | 0.416262 | No |
| Layer | 37 | 0.405405 | 0.212564 | 0.244898 | No |
| Overall (pooled) | 222 | 0.657658 | 0.112044 | 0.614460 | Yes |

The low field-level values identified concrete ambiguity in Family, Axis 1, Axis 3, Grade and Layer. The pooled value is not used to excuse those failures: every required field is reported separately.

## Manual revision before replay

The revised manual makes the following previously implicit decisions explicit:

1. **Family versus Layer.** When a source contains both a removal operator and a controlled ablation, Family follows the implementation locus of the selected removal operator; Layer follows the most direct controlled measurement on the evaluated task. One field never changes merely to agree with the other.
2. **External EMD/MEMD/ICEEMDAN applications.** A decomposition executed before a separately described learner, with components consumed by that learner, is `F1` unless joint optimisation or an architecture-internal trainable decomposition is documented. Algorithm names and a neural downstream learner do not establish `F3`.
3. **Axis 2.** `spectral-phase` requires an explicit complex or phase-bearing spectral object. IMFs, modes and wave-domain application data without such an object are `trend-seasonal`.
4. **Identity/no-removal rows.** These rows use `none / none / identity`, Grade `-`; they do not receive the evidence marker triple or a grade.
5. **Grade and Layer separation.** Grade describes the restoration map. Layer describes the evidence that the evaluated task can support. An F4 row can be L1, and an identity row can be L3.
6. **L1 gate.** L1 passes only when all six slots are filled: evaluated task, treatment condition, comparator, metric, reported result and source location. Task substitution is prohibited; in particular, an anomaly-detection result cannot support forecasting benefit.
7. **Markers.** `n/a (evidence)`, `n/a (out-of-family)` and `n/a` are mutually exclusive, controlled literals with distinct family and coordinate conditions. `UNDECIDABLE` is an audit state and may never be released as a final assignment.
8. **Historical aliases.** `F4'` and `F2+F4'` normalise to `F4` and `F2+F4` before conflict assessment.

## Round 2: deterministic rule replay

| Field | n | p_o | p_e | kappa | kappa >= 0.6 |
|---|---:|---:|---:|---:|:---:|
| Family | 37 | 1.000000 | 0.425858 | 1.000000 | Yes |
| Axis 1 | 37 | 1.000000 | 0.346969 | 1.000000 | Yes |
| Axis 2 | 37 | 1.000000 | 0.358656 | 1.000000 | Yes |
| Axis 3 | 37 | 1.000000 | 0.358656 | 1.000000 | Yes |
| Grade | 37 | 1.000000 | 0.425858 | 1.000000 | Yes |
| Layer | 37 | 1.000000 | 0.227173 | 1.000000 | Yes |
| Overall (pooled) | 222 | 1.000000 | 0.108392 | 1.000000 | Yes |

All required fields clear the 0.6 threshold. The perfect replay value must be read with the scope statement above: the replay and the adjudicated record are both produced from the same revised rule set, so this is a consistency check rather than evidence that two independent human coders would reach the same labels.

## Release conclusion

<<<<<<< HEAD
The v2 record is mechanically consistent with the revised manual. Public release should state that independent human inter-coder kappa is still pending. A future release must freeze a genuinely independent second-coder file before making an inter-coder reliability claim.
=======
The v2 record is mechanically consistent with the revised manual. Public release should state that independent human inter-coder kappa is still pending. A future release must freeze a genuinely independent second-coder file before making an inter-coder reliability claim.
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5
