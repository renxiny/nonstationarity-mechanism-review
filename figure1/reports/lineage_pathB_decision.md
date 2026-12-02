# Citation-lineage sensitivity decision

## Pre-declared rule

Path A is valid only if all four requested variants can be evaluated on the same frozen OpenAlex snapshot and every variant retains a lower-tail result below 0.0001. If the snapshot data required for a variant cannot be reused, the analysis falls back to path B and the manuscript reports descriptive counts only.

## Decision

**Path B.** The frozen `data/r21` pools contain citing-work lists for the seven original anchors only. There is no frozen 2026-11-19 citing-work list for RevIN or DLinear, so S1 and S2 cannot be evaluated without mixing a later live OpenAlex graph with the frozen snapshot. The live graph was not substituted.

DLinear already has a bibliography entry (`Zeng_2023_TransformersEffective`); no new reference entry was needed for this audit.

## Diagnostic use only

`lineage_sensitivity_diagnostic.csv` records that S0, S3 and S4 are mechanically reproducible from the frozen pools. S1 and S2 are marked `not_evaluable`. These diagnostic values are not inserted into the manuscript or Supplementary A because path B restricts the paper to descriptive citation-lineage counts. The diagnostic file therefore does not create a manuscript-level statistical claim.

## Manuscript consequence

- Remove the revision-stage RevIN/DLinear sensitivity promise.
- Remove the stratified null expectation, K and p-value from §2.3 and the Figure 1 caption.
- Rebuild Figure 1 without embedded null and p-value text.
- Keep the universe, pool sizes, overlap count and Computer Science proportions unchanged.
