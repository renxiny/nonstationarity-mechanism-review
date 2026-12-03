<<<<<<< HEAD
# Coding Manual: What Non-Stationarity Handling Can Support

**Version:** 2.1  
**Freeze date:** 2026-11-30  
**Scope:** the frozen 97-source corpus reproduced in Supplementary A, Table A1; the sole count authority is `corpus_audit/frozen_assignment_v2_1.csv`.  
**Purpose:** define reproducible rules for the Family, Axis 1, Axis 2, Axis 3, Grade and Evidence-layer fields, and for the three non-applicability markers.

## 1. Authority, status and scope

### 1.1 Frozen record and rule-derived candidates

The machine-readable v2.1 assignment in `corpus_audit/frozen_assignment_v2_1.csv` is the sole count authority for the present review. Supplementary Table A1 is synchronised to that file. v2.1 is derived from v2.0 by removing `Malla_2026_StationarityTransformEval` and changing `Chen_2024_SSMDetrend` from L1 to L2; v2.0 remains unchanged. The pre-v2 baseline is preserved in `corpus_audit/archive_v1_pre_v2/`, and `corpus_audit/frozen_assignment_v1.csv` is its derived, read-only snapshot. A coder must distinguish:

- the **frozen v2.1 label** printed in Table A1 and stored in `frozen_assignment_v2_1.csv`; and
- a **rule-derived candidate label** obtained by applying this manual to the available evidence.

The 32 historical crosswalk conflicts, the six boundary rows and the 11 L1 rows have completed documented adjudication. The closed inventory is recorded in `corpus_audit/coding_adjudication_targets.csv`; the row-level decision is in `corpus_audit/adjudication_table.csv`. A candidate that differs from v2.1 is an audit finding, not permission to edit a label outside a new versioned release.

No official cell may be blank or carry an audit-only state. Every final row must use one valid literal from Section 3; `UNDECIDABLE` is never a final label.

### 1.2 Unit of coding

The unit is one bibliographic source, identified by citation key and reference number. A row records the role that the source plays in this review, not the source's venue, prestige or algorithmic label.

Coding the family and coding the evidence layer are separate operations. A source can be an F4 evidence source and still report an L1 measurement. Conversely, a source can describe a mechanism in detail and receive `--` because it does not contribute one of the four empirical evidence layers.

### 1.3 Primary task and primary claim

For each source, identify:

- the **evaluated task** whose metric is reported;
- the **primary claim** made for the non-stationarity-handling treatment; and
- the **comparison** used to support that claim.

If a source evaluates several tasks, code the task to which its central non-stationarity claim applies and record that task in the evidence note. Do not transfer an L1 result from one task to another. For example, an anomaly-detection result cannot be cited as a forecasting-benefit result.

If several removal operators occur in one pipeline, code the operator whose effect is the object of the primary claim. If no single operator can be selected without changing the claim, use the marker rules in Section 11 rather than choosing one by narrative convenience.

## 2. Evidence hierarchy and evidence sufficiency

Use evidence in the following order:

1. full text, including methods, equations, data-flow diagrams, appendices and experiment tables;
2. source-supplied supplement, code or documentation;
3. title, abstract and indexed metadata; and
4. review notes that quote one of the preceding levels.

A coder must record the location of each decisive statement: section, table, figure, equation, appendix or page. A claim about implementation requires implementation evidence. A claim about a result requires a result table or text reporting the value, difference or significance.

The following are not evidence by themselves:

- the name `EMD`, `MEMD`, `ICEEMDAN`, `normalization`, `hypernetwork` or `adaptation`;
- the fact that a predictor is a neural network;
- the fact that a pipeline is described as `end-to-end`;
- a performance table that does not identify the compared treatment;
- another source's characterization of the method; or
- the frozen label itself.

If the available evidence cannot decide a field during a new audit, the coder records the audit-only state `UNDECIDABLE` and refers the row to adjudication under Section 12. `UNDECIDABLE` is not a controlled final literal and must not appear in `frozen_assignment_v2_1.csv`. Missing evidence is not coded as `n/a`, `-` or `--`; those literals have the specific meanings defined below.

## 3. Controlled vocabulary

Only the following literals are valid. Matching is case-sensitive and includes the stated punctuation.

| Field | Permitted literals |
|---|---|
| Family | `F1`; `F2`; `F3`; `F4`; `F5 (out-of-family)`; `F2+F4` |
| Axis 1 | `component-level`; `global-instance`; `local-slice`; `frequency-band`; `none`; `n/a (evidence)`; `n/a (out-of-family)`; `n/a` |
| Axis 2 | `trend-seasonal`; `position-scale`; `spectral-phase`; `none`; `alignment (out-of-family)`; `n/a (evidence)`; `n/a` |
| Axis 3 | `component-recombination`; `affine`; `state-recursion`; `frequency-band-recomposition`; `distribution-parameter`; `identity`; `n/a (evidence)`; `n/a (out-of-family)`; `n/a` |
| Grade | `I`; `II`; `III`; `-` |
| Evidence layer | `L1`; `L2`; `L3`; `L4`; `--` |

Do not substitute `NA`, `N/A`, `na`, an en dash for `-`, an em dash for `--`, or `F4-prime` for `F4`. The historical aliases `F4'` and `F2+F4'` normalise to `F4` and `F2+F4`; they are not additional families.

## 4. Common definitions used by the field rules

**Removal operator.** A declared map that transforms the input by deleting, filtering, subtracting, normalising, decomposing or otherwise separating a named structure from the forecasting representation.

**Restoration map.** A declared map from the processed representation or its forecast back to the original target coordinate. It may be an exact inverse, a learned inverse, a recursive reconstruction, a component sum or a band recomposition.

**Implementation locus.** The place where the removal is executed: a separate preprocessing stage outside the predictor, or an operation inside the learned model whose parameters are optimised with the prediction objective.

**Identity/no-removal coordinate.** A row retained in a mechanism family although its declared contract coordinate is `none / none / identity`: no explicit structure is removed and no restoration change is applied. It is a boundary anchor, not an absent row.

**Evaluated method.** For an F4 source, the method whose mechanism coordinate is being recorded. The coordinate describes that method, not the source's role as an evaluation paper.

**Like-for-like measurement.** Two or more conditions use the same evaluated task, data split, forecast origin, input information set, horizon and metric family, and differ in the non-stationarity-handling treatment under test.

## 5. Family decision rule

Family records the source's role in the review. Apply the following steps in order.

### 5.1 Step F-1: identify the central role

1. If the source's central object is time alignment rather than removal of a target-series structure, assign `F5 (out-of-family)`.
2. If the source's central contribution is evidence, theory, a boundary, an evaluation, a benchmark, leakage analysis, reproducibility analysis or an auxiliary adaptation mechanism whose removal and restoration maps are not a single contract coordinate, assign `F4`.
3. If the source itself instantiates a decomposition, normalisation or learned representation under the contract, assign the corresponding mechanism family using Steps F-2 to F-4.
4. If a method row and an evidence role are both present and independently central, apply Step F-5.

A neural predictor, a hypernetwork, a learned decomposition module or an end-to-end training phrase does not by itself change the family. The deciding fact is whether a coder can identify the removal operator, its implementation locus and its restoration path.

### 5.2 Step F-2: F1, explicit external decomposition

Assign `F1` when all of the following hold:

1. a decomposition operator is explicitly invoked;
2. the operator runs as a separate preprocessing or component-generation stage outside the predictor, or its output is consumed as a fixed representation by a separately described downstream learner;
3. the decomposition is not jointly optimised with the downstream predictor; and
4. the resulting components enter the downstream task.

An algorithm whose output is data-dependent, such as EMD, EEMD, CEEMDAN, ICEEMDAN, VMD or MEMD, still qualifies as external when it is executed before the predictor. The decisive test is stage order and optimisation locus, not the algorithm name or the presence of a neural downstream learner. An EMD, MEMD or ICEEMDAN application with externally generated IMFs or modes consumed by a separately described learner is `F1`; it becomes `F3` only when the decomposition or representation is jointly optimised with prediction or implemented inside the trained architecture.

### 5.3 Step F-3: F2, normalisation and restoration

Assign `F2` when the source's central method:

1. removes or estimates a location, scale, spectral or distributional object; and
2. declares a restoration, denormalisation or compensation path; or
3. is an explicit identity/no-removal anchor in the normalisation/adaptation lineage.

**Mechanical form.** Assign `F2` if and only if condition 3 holds, or conditions 1 and 2 both hold.

A generic hypernetwork that generates predictor parameters is not F2 unless the source identifies an input object that is removed and a corresponding restoration operation. Merely changing model parameters under distribution shift is not an affine-normalisation contract.

### 5.4 Step F-4: F3, learned or architecture-internal decomposition

Assign `F3` when either condition holds:

1. decomposition or representation learning is jointly optimised with the prediction objective; or
2. the removal operator is implemented inside the model architecture and its representation changes with training.

Assign `F1`, not `F3`, when the decomposition is invoked externally and a separate predictor consumes its components. Assign `F2`, not `F3`, when the mechanism is normalisation rather than decomposition. The presence of an adaptive algorithm or a neural downstream learner does not establish F3.

### 5.5 Step F-5: F2+F4

Assign `F2+F4` only when both roles are independently supported:

1. the source instantiates a normalisation mechanism with a coded coordinate; and
2. the source also contributes a distinct evidence, evaluation or auxiliary role that is separately used in the review.

A method result table does not automatically create an F4 role. The two roles must be visible in separate source contributions or in an explicitly dual-purpose study. A coordinate on an F4 row does not create a dual label.

### 5.6 Family decision summary

| Condition | Family |
|---|---|
| Alignment changes correspondence between series and does not remove a target-series structure under the contract | `F5 (out-of-family)` |
| Central contribution is evidence, theory, evaluation, leakage, benchmark, reproducibility or auxiliary adaptation without one contract coordinate | `F4` |
| Explicit decomposition outside the predictor, consumed by a downstream learner | `F1` |
| Normalisation/restoration mechanism, including an explicit identity anchor | `F2` |
| Decomposition or representation learning internal to the model or jointly trained with prediction | `F3` |
| Independent normalisation-method and evidence roles | `F2+F4` |

## 6. Axis 1 decision rule: removal granularity

Axis 1 records the support over which the removal is executed. Apply the steps in this order only after a mechanism coordinate exists.

1. If the row is an explicit identity/no-removal coordinate, assign `none`.
2. If the source transforms the input into explicit frequency bands and treats each band as the removal unit, assign `frequency-band`.
3. If the source separates the input into named components, modes or trend/seasonal parts and the removal or consumption is component-wise, assign `component-level`.
4. If one statistic or map is estimated over the whole coded input instance and applied to every point in that instance, assign `global-instance`.
5. If statistics or maps are estimated separately on local temporal slices or patches inside one input instance, assign `local-slice`.
6. If no removal operator is declared and the row is not the identity anchor, do not invent a granularity; use the applicable marker in Section 11.

**Mechanical distinctions.**

- A finite look-back window is one instance. A statistic computed once over that whole look-back is `global-instance`; repeating it over subwindows within the look-back is `local-slice`.
- EMD, MEMD and ICEEMDAN outputs are `component-level` when they are consumed as modes. Using a frequency-related word in the method description does not make them `frequency-band`.
- `frequency-band` requires an explicit band decomposition such as a Fourier, STFT, wavelet or equivalent spectral transform whose bands are the units of removal or processing.
- If several supports coexist, code the one used by the removal operator selected under Section 1.3. If no single support can be selected, apply the marker rule.

## 7. Axis 2 decision rule: removed content

Axis 2 records the object that the selected removal operator removes or separates. Apply the following order.

1. If the row is an explicit identity/no-removal coordinate, assign `none`.
2. If the operator estimates and removes location, scale, mean, variance, quantile or affine statistics, assign `position-scale`.
3. If the operator explicitly represents and manipulates complex spectral coefficients, amplitude and phase, or phase-bearing frequency content, assign `spectral-phase`.
4. If the operator separates smooth level, trend, seasonality, low-frequency structure or mode bundles that are not an explicit phase-bearing spectral representation, assign `trend-seasonal`.
5. If the source is an F5 alignment row, assign `alignment (out-of-family)`.
6. If no removed content can be identified, use the applicable marker in Section 11.

**Mechanical distinctions.**

- The words `frequency` or `spectral` in a title do not establish `spectral-phase`. The source must expose an explicit frequency-domain object that preserves phase or complex spectral content.
- EMD/MEMD/ICEEMDAN intrinsic mode functions without an explicit phase-bearing spectral transform are coded as `trend-seasonal`, not `spectral-phase`.
- A trend filter and a seasonal decomposition can both be `trend-seasonal`, even if one is smooth and the other is periodic.
- If both a position-scale statistic and a trend component are removed, choose the object whose removal is the object of the primary claim. If neither is primary, do not use majority vote; apply the marker rule.

## 8. Axis 3 decision rule: restoration mapping

Axis 3 records how the source returns the processed representation or prediction to the target coordinate. Apply the following order.

1. If the row is an explicit identity/no-removal coordinate, assign `identity`.
2. If separately predicted components are summed, concatenated or otherwise recombined, assign `component-recombination`.
3. If the restoration is an inverse affine map using stored location and scale state, assign `affine`.
4. If the restoration recursively propagates an observed level, difference, state or previous output, assign `state-recursion`.
5. If separately predicted frequency bands are inverse-transformed, assign `frequency-band-recomposition`.
6. If the restoration is expressed through a distribution parameter, quantile, scale parameter or parameter-to-observation map, assign `distribution-parameter`.
7. If no restoration mapping is declared, use the applicable marker in Section 11.

**Mechanical distinctions.**

- Storing a per-instance mean and standard deviation and applying their inverse is `affine`.
- Reconstructing a level by adding a predicted difference to the last observed value is `state-recursion`.
- Forecasting each IMF separately and summing the forecasts is `component-recombination`, even when the components came from an external EMD operator.
- An identity/no-removal row receives `identity` on Axis 3 and `-` in Grade; the identity coordinate is not an exact inverse grade.

## 9. Grade decision rule

Grade describes the restoration map, not the quality of the source, the evidence layer or the size of a reported improvement. Apply the following order.

1. If the row has no applicable restoration coordinate, assign `-`.
2. If the source reports an exact analytic inverse using stored input state and no estimated trajectory is needed, assign `I`.
3. If restoration is learned, estimated, partial or data-dependent, but is not a full re-prediction of the removed object, assign `II`.
4. If the removed component must be forecast, regenerated, structurally recombined or otherwise re-predicted, assign `III`.

The following cases receive `-` because no restoration grade applies:

- F4 evidence rows marked `n/a (evidence)`;
- F5 alignment rows marked `n/a (out-of-family)`;
- the explicit identity/no-removal coordinate; and
- the dual-role row marked `n/a`.

A coordinate-bearing F4 row is not automatically `-`. If the row records the evaluated method's restoration map, assign `I`, `II` or `III` from that map. Grade is independent of whether the source has an empirical layer; an F4 L1 row can therefore carry a grade when its coordinate is defined.

## 10. Evidence-layer decision rule

Layer records what the source can support, not the source's family, venue or claimed sophistication. Apply the following steps in order.

### 10.1 Step L-1: execute the L1 gate

Assign `L1` only when all five conditions hold. At minimum, the record must identify a baseline or ablation and report at least one metric for the treatment-versus-comparator contrast; a claim, a mechanism diagram or an unpaired performance table is insufficient.

1. **Direct treatment correspondence.** The source reports a measurement for the non-stationarity-handling treatment under test. For a coordinate-bearing mechanism row, this means a declared removal, restoration, correction, leakage-control or identity/no-removal operation. For an F4 evidence source, the measured object may be the source's declared handling package, provided that package is the object of the source's central claim.
2. **Matched task and protocol.** Treated and comparison conditions use the same evaluated task, data split, forecast origin, available information set, horizon, target definition and metric family.
3. **Reported comparator and result.** A baseline, ablation or alternative treatment is identified, and the source reports a value, difference, significance result or effect size for the reported metric.
4. **Attribution is not a task substitution.** The comparison must not change only the backbone, parameter budget or training budget while the handling mechanism is held fixed. If the treatment is itself an architectural package, the comparison must use the corresponding base architecture and the resulting attribution limit must be recorded.
5. **Scope of the claim.** The measured task must be the task for which the L1 code is used. An anomaly-detection result cannot support a forecasting-benefit claim.

For an identity/no-removal row, condition 1 requires an explicit removal-or-restoration versus identity/no-removal contrast. A generic adaptation-on versus adaptation-off comparison is an L3 design comparison, not an L1 removal/restoration contrast.

**Executable test.** The L1 gate passes only when the evidence note can fill all six slots: (i) evaluated task; (ii) treatment condition; (iii) comparator; (iv) metric; (v) reported result; and (vi) source location. A blank in any slot fails the gate. L1 records the existence of a direct measurement, not the direction or significance of its result; positive, null and adverse findings are reported separately and do not change the layer literal.

### 10.2 L1 counterexamples

The following do not satisfy the gate:

- a mechanism diagram or narrative with no measured comparator;
- a comparison with an unrelated external model where the non-stationarity treatment is not the changed factor;
- a change in backbone, parameter count or training budget only;
- a result on interpolation used to claim extrapolation;
- a forecasting result used to claim decision utility;
- a result on anomaly detection used to claim forecasting benefit;
- for [81], a with/without-adaptation comparison that does not declare a removal/restoration operation or an identity-versus-removal contrast; and
- for [66], a leakage-diagnosis discussion without a controlled comparison of a leakage-safe protocol. The source has the comparison, so [66] passes L1; a source that only describes the hazard would not.

### 10.3 L2, L3 and L4

If the L1 gate fails, apply the remaining layers in this order.

- **L2:** the source supplies a mechanism, taxonomy, theory or application-level explanation that informs the review but does not encode an applicability condition or a controlled measurement.
- **L3:** the source's design itself encodes an applicability condition, for example a stationarity-aware selection rule, an adaptation schedule, an identity/no-removal anchor or an architecture chosen for a stated regime.
- **L4:** the source evaluates or documents evaluation, leakage, benchmark fairness, reproducibility, drift methodology or a related measurement protocol.

### 10.4 `--`

Assign `--` when the source contributes only a mechanism, algorithm or application example and does not satisfy L1--L4. A standard model-performance table is not automatically L1. The double hyphen means that the four empirical evidence layers are not applicable; it does not mean that the row is missing or unstudied.

### 10.5 Layer priority and method-row separation

When more than one layer could be argued, use the first applicable item in this order: L1, L4, L3, L2, `--`. This order prevents a design description from displacing a valid controlled measurement and prevents a generic application explanation from displacing an explicit evaluation methodology.

A method row in a narrative comparison table may display `--` while the Table A1 source-level layer is L1. The method row describes the method's evidence role in that table; Table A1 describes the source-level evidence the review may use. Do not copy a `--` from a method-comparison cell into the source's evidence-layer field.

## 11. Marker rules

### 11.1 `n/a (evidence)`

Use `n/a (evidence)` on all three axes together only when both conditions hold:

1. the source has the F4 evidence or auxiliary role; and
2. the evaluated method's restoration map cannot be reduced to one mechanism coordinate.

The marker is an axis marker, not a statement that the source has no evidence. It may coexist with `L1`. A coordinate-bearing F4 row must carry the coordinate and must not use this marker. An F1, F2, F3, F5 or dual-role row must not use `n/a (evidence)` merely because full text is unavailable.

### 11.2 `n/a (out-of-family)`

Use this marker only for F5 alignment rows:

- Family: `F5 (out-of-family)`;
- Axis 1: `n/a (out-of-family)`;
- Axis 2: `alignment (out-of-family)`;
- Axis 3: `n/a (out-of-family)`;
- Grade: `-`; and
- Evidence layer: `--` unless the source independently satisfies a separate evidence-layer rule.

### 11.3 `n/a`

In the frozen corpus, use `n/a` only for `Cai_2023_MemDA` [92], an F2+F4 dual-role row for which no single mechanism coordinate is assigned. Use it on all three axes together and pair it with Grade `-`.

For future adjudications, the same marker may be used only for a dual-role row whose role-specific mechanism mappings cannot be represented by one coordinate. It is never a synonym for missing data, unavailable full text, `not applicable`, `-` or `--`.

### 11.4 Single hyphen and double hyphen

- Grade not applicable: `-` (single hyphen).
- Evidence layer not applicable: `--` (two hyphens).
- These are different fields and must never be interchanged.

## 12. Conflict precedence and frozen-label protocol

### 12.1 Core precedence statement

> When a source contains both a removal operator and an ablation-based measurement, Family follows the implementation locus of the removal operator; Layer follows the most direct controlled measurement of the task being evaluated.

The Family decision and the Layer decision are therefore independent. A source can be F1 because its decomposition is external and L1 because its controlled ablation measures that external operator. A source can be F4 because its contribution is evidence and still be L1 because its controlled comparison measures the evaluated handling package.

### 12.2 Ordered precedence rules

1. **Full-text implementation evidence controls Family and the axes.** Titles, abstracts and algorithm names cannot override an observed data-flow locus.
2. **The evaluated-task measurement controls Layer.** Do not assign a layer from the method's architecture or from a narrative claim of benefit.
3. **Family does not control Layer and Layer does not control Family.** Never change F4 to F2 merely because the source has an L1 result, and never promote a row to L1 merely because it has a coordinate.
4. **Axis 1, Axis 2 and Axis 3 are coded from the selected removal/restoration implementation.** Do not infer axes from a benchmark, a baseline or a performance result.
5. **The historical vocabulary is normalised before comparison.** `F4'` is `F4`; `F2+F4'` is `F2+F4`; these are not substantive family conflicts.
6. **A source with two independent roles may be `F2+F4`.** A source with a coordinate and a measurement table is not automatically dual-role.
7. **A source with multiple operators uses the operator selected under Section 1.3.** If the claim cannot identify one operator, use `n/a (evidence)` only where Section 11.1 permits; otherwise record `UNDECIDABLE` for adjudication.
8. **Evidence sufficiency outranks preferred narrative.** If full text is unavailable and metadata cannot establish the implementation locus, do not infer a new label from the algorithm name. In a new audit, record `UNDECIDABLE`; never use `UNDECIDABLE` as a released v2 label.
9. **No majority vote across examples.** Each row is decided by its own implementation and evaluated task.
10. **The adjudicated v2 file controls counts.** A candidate label does not replace a v2 label without a new version, a row-level decision and a complete recount.
11. **Historical accounts do not outrank the current assignment.** `corpus_audit/corpus_crosswalk.csv` records v1-to-v2 conflict history; it is not a source of current labels.

### 12.3 Frozen exception handling

The v2 adjudication is closed and represented by five values:

- the pre-v2 value (`frozen_v1`) from the archived Table A1 snapshot;
- the blind label and the rule-derived candidate;
- the rule trace and the reason for the decision;
- the final value in `frozen_assignment_v2.csv`; and
- the status `closed`, the freeze date and version `2.0`.

The complete row-level record is `corpus_audit/adjudication_table.csv`. The union of the 32 historical conflict rows, six boundary rows and 11 L1 rows contains 37 unique targets because the sets overlap. All 37 are closed. A later change requires a new version and must not overwrite v1 or v2 in place.



## 13. Worked examples

### 13.0 How to read a worked example

Each example is a miniature coding record, not a replacement for Table A1. The record has five parts:

1. **Evidence facts**: only facts that are visible in the source or in the documented source metadata.
2. **Rule trace**: the numbered rule clauses applied in order.
3. **Rule-derived candidate**: the label implied by those facts under this manual.
4. **Frozen-table status**: the label printed in Table A1.
5. **Disposition**: `v2_agree`, `v2_change`, or `v2_hold`, all followed by `closed`.

A rule-derived candidate is an audit result. The examples below preserve the final v2.0 status values; `v2_change` applies to [38], [50] and [34], while the other examples are v2 holds. The v2.1 changes declared in Section 1.1 are recorded separately and do not rewrite these historical examples. When evidence is incomplete during a future audit, the temporary candidate is `UNDECIDABLE`, not a label guessed from an algorithm name. `UNDECIDABLE` cannot be released as a final label.

### 13.1 Example 1: EMD plus ELM, [40] Yang_2019_EMDELMWind

**Evidence facts.** The visible record describes a hybrid model that uses EMD, stacked auto-encoders and an extreme learning machine (ELM) for wind-speed forecasting. EMD is described as the decomposition step and the remaining model consumes its components. The available evidence is indirect review-level evidence, not a full-text implementation diagram.

**Rule trace.**

- Family: apply F-1. The source instantiates a decomposition-plus-prediction method, so it is not an F4 role. Apply F-2. EMD is explicitly invoked (F-2.1), is a component-generation step outside the separately described predictor (F-2.2), is not described as jointly optimised with the ELM (F-2.3), and its components enter the forecasting task (F-2.4). Candidate Family: `F1`.
- Axis 1: the consumed units are named EMD components or modes; Rule 6.3 gives `component-level`.
- Axis 2: the removed content is a trend/seasonal or mode bundle, not an explicit complex spectral object; Rule 7.4 gives `trend-seasonal`.
- Axis 3: component-level predictions or component representations are returned to the target by component recombination; Rule 8.2 gives `component-recombination`.
- Grade: recombination of predicted components is a re-predicted or structurally recombined restoration, so Rule 9.4 gives `III`.
- Layer: the source is an application record. No controlled removal/restoration contrast is coded in this record, so Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The implementation detail is supported indirectly, so an independent second coder remains a future verification requirement rather than a completed claim.

### 13.2 Example 2: EMD plus ELM, [38] Sulaiman_2022_ResidentialEMD

**Evidence facts.** The indexed abstract states that EMD decomposes the residential-load series into components, that the components are predicted separately, and that the final forecast is obtained by integration. No full text is available for this audit.

**Rule trace.**

- Family: F-1 identifies a decomposition-plus-prediction method. F-2.1 is satisfied by the explicit EMD invocation; F-2.2 is satisfied because the components are consumed by separate prediction and then integrated; there is no evidence of joint optimisation with a learned decomposition (F-2.3); and the components enter the forecasting task (F-2.4). Candidate Family: `F1`.
- Axis 1: components are the prediction units, so Rule 6.3 gives `component-level`.
- Axis 2: the abstract describes load components rather than an explicit phase-bearing spectral representation; Rule 7.4 gives `trend-seasonal`.
- Axis 3: separately predicted components are integrated to obtain the final forecast; Rule 8.2 gives `component-recombination`.
- Grade: the removed components are re-predicted before integration; Rule 9.4 gives `III`.
- Layer: the available source description gives an application record and no demonstrated controlled removal/restoration contrast; Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** Table A1 and `frozen_assignment_v2.csv` print `F1` in Family. Disposition: `v2_change (F3 -> F1); closed`. The abstract directly exposes external EMD, separate component prediction and integration; the missing full text remains a second-human verification limitation, not an undecided final label.

This pair therefore illustrates the coding distinction directly: [40] and [38] both expose external EMD followed by a separately described learner. The ELM name, a stacked auto-encoder, or the phrase `hybrid` does not by itself make the decomposition jointly learned. `F3` requires evidence of joint optimisation or an architecture-internal removal operator; the abstract-level facts support neither.

### 13.3 Example 3: MEMD application, [48] Huang_2022_MEMDPeakLoad

**Evidence facts.** The full-text metadata describes MEMD applied to multivariate peak-load data before a PSO-optimised SVR, with the decomposed information entering the forecasting model. The retained full text supports the external MEMD application and its component-level consumption.

**Rule trace.**

- Family: F-1 identifies an application method, not an evidence-only role. F-2.1 and F-2.2 are satisfied by explicit MEMD before the SVR; F-2.3 is satisfied because no joint optimisation of MEMD with the SVR is described; F-2.4 is satisfied because the decomposed variables enter the forecast. Candidate Family: `F1`.
- Axis 1: MEMD supplies named modes/components; Rule 6.3 gives `component-level`, not `frequency-band`.
- Axis 2: MEMD modes are not an explicit complex phase-bearing transform in the retained record; Rule 7.4 gives `trend-seasonal`.
- Axis 3: the component forecast path recombines component-level information; Rule 8.2 gives `component-recombination`.
- Grade: the components are modelled and recombined rather than restored by an exact analytic inverse; Rule 9.4 gives `III`.
- Layer: the retained record does not isolate a removal/restoration contrast, so Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. This example is a positive control for the F1/MEMD rule: a multivariate decomposition remains F1 when it is an external preprocessing stage, and its modes are not promoted to `frequency-band` merely because the method name contains `multivariate` or `decomposition`.

### 13.4 Example 4: MEMD application, [50] Li_2023_HeatLoadMEMD

**Evidence facts.** The indexed abstract states that MEMD decomposes multi-scale heat-load fluctuations into modal components before forecasting and that the components are reconstructed to improve heat-load prediction. Full text is unavailable.

**Rule trace.**

- Family: F-1 identifies a decomposition method. F-2.1 is satisfied by the explicit MEMD decomposition. The abstract describes decomposition before forecasting and reconstruction, which satisfies the external-stage criterion F-2.2. No joint optimisation or architecture-internal decomposition is reported, so F-2.3 is not evidence for F3. The resulting modes enter the forecast, satisfying F-2.4. Candidate Family: `F1`.
- Axis 1: modal components are the units; Rule 6.3 gives `component-level`.
- Axis 2: the abstract exposes modes rather than complex spectral coefficients; Rule 7.4 gives `trend-seasonal`.
- Axis 3: reconstruction from separately handled components is component recombination under Rule 8.2.
- Grade: reconstructed components are re-predicted or structurally recombined, so Rule 9.4 gives `III`.
- Layer: the available description does not establish a controlled removal/restoration contrast; Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** Table A1 and `frozen_assignment_v2.csv` print `F1` in Family. Disposition: `v2_change (F3 -> F1); closed`. The abstract directly supports decomposition before forecasting and reconstruction; the missing full text remains a second-human verification limitation.

Together, [48] and [50] establish the current MEMD rule rather than a historical exception: both applications are external-decomposition rows on the F1 side of the F1/F3 boundary.


### 13.5 Example 5: hypernetwork adaptation, [75] Duan_2023_HypernetDistShift

**Evidence facts.** The full text describes HTSF as a hypernetwork framework for forecasting under distribution shift. Hyper layers learn a representation of the input distribution and generate the weights of main forecasting layers; the source reports controlled forecasting comparisons between HTSF and the corresponding base forecasters. The source does not define a single input object that is removed and then restored through one of the contract coordinates.

**Rule trace.**

- Family: F-1.2 applies because the central contribution is an auxiliary adaptation mechanism whose removal and restoration maps do not reduce to one contract coordinate. F-3 is not satisfied because the hypernetwork does not necessarily remove a location/scale statistic with a declared inverse. F-4 is not satisfied merely by the presence of a learned representation; F-4 requires an architecture-internal or jointly optimised decomposition of a named target-series structure. Candidate Family: `F4`.
- Axes: Section 11.1 applies. The row is F4 and the evaluated method has no single coordinate. All three axes are `n/a (evidence)`. This is not an `n/a` for missing data and not a blank.
- Grade: Rule 9.1 gives `-`, because no restoration coordinate is applicable.
- Layer: the HTSF-versus-corresponding-base comparisons use the same forecasting task and report forecasting metrics. The treatment under test is the HTSF handling package, and the comparison changes that package rather than substituting a different task. The L1 gate in Section 10.1 is satisfied for the source's forecasting claim. Candidate Layer: `L1`.

**Rule-derived candidate.** `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The alternative `F2 + coordinate` is rejected because the hypernetwork package does not declare a single removed object and restoration map. A hypernetwork label or an output that changes predictor weights is not enough to establish a normalisation removal object and an affine restoration coordinate.

### 13.6 Example 6: identity/no-removal boundary, [81] Kim_2025_TAFAS

**Evidence facts.** TAFAS is a test-time adaptation framework with periodicity-aware scheduling and a gated calibration module. The source reports forecasting errors with and without the adaptation framework. Its contract row is explicitly retained as an identity/no-removal coordinate: no target-series structure is removed, and no corresponding restoration map is declared.

**Rule trace.**

- Family: F-1.3 directs coding of an instantiated mechanism, but the row's declared coordinate is the identity/no-removal anchor. F-3.3 permits that anchor in the normalisation/adaptation lineage. F-4 is not selected because the row supplies a contract anchor, not a decomposition. Candidate Family: `F2`.
- Axis 1: Rule 6.1 gives `none` for the identity/no-removal coordinate.
- Axis 2: Rule 7.1 gives `none`.
- Axis 3: Rule 8.1 gives `identity`.
- Grade: the last paragraph of Section 9 and Rule 9.1 give `-`; identity is not an exact inverse grade.
- Layer: the with/without-TAFAS comparison is an adaptation-on/adaptation-off design comparison. Section 10.1, condition 1, requires a removal/restoration or identity-versus-removal contrast for this boundary row. That contrast is not present. The source instead encodes an applicability condition through test-time adaptation, so Rule 10.3 gives `L3`.

**Rule-derived candidate.** `F2 / none / none / identity / - / L3`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The historical layer conflict is resolved in favour of L3; the identity coordinate does not create an L1 removal contrast. The correct lesson is that `identity` is a substantive coordinate: it must not be replaced by `n/a` or `--`, and an adaptation-effect table must not be mistaken for the L1 gate.

### 13.7 Example 7: L1 versus method-row `--`, [66] Yang_2024_EMDLeakage

**Evidence facts.** The source studies information leakage in EMD-based forecasting. It compares ordinary CEEMDAN and leakage-aware decomposition protocols with a common downstream forecasting model and reports prediction metrics. The paper also contains method-comparison rows that are not source-level evidence-layer assignments.

**Rule trace.**

- Family: F-1.2 applies: the central contribution is leakage analysis and evaluation of decomposition protocols. Candidate Family: `F4`.
- Axes: Section 11.1 applies because the row is F4 and the evaluated handling package does not have a single restoration coordinate. Axis literals are `n/a (evidence)` on all three axes.
- Grade: Rule 9.1 gives `-`.
- Layer: Section 10.1 condition 1 is met by the controlled leakage-safe protocol comparison; condition 2 is met by the common task and downstream model; condition 3 is met by the reported RMSE/MAPE comparisons and baselines; condition 4 is met because the changed factor is the decomposition protocol; and condition 5 limits the claim to the evaluated forecasting task. Candidate Layer: `L1`.

**Rule-derived candidate.** `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The apparent contradiction with a method row showing `--` is resolved by Section 10.5: the method row describes the method's role in a comparison table, whereas the Table A1 row describes the source-level evidence contribution. The source-level L1 does not mean that every EMD application has a benefit; it means that this source supplies a controlled leakage-protocol measurement.

### 13.8 Example 8: task scope, [91] Chen_2024_SSMDetrend

**Evidence facts.** The source proposes a selective state-space model with multi-stage detrending for robust time-series anomaly detection. It reports anomaly-detection experiments against baselines and includes a controlled detrending ablation. The source does not report a forecasting-benefit experiment of the same kind.

**Rule trace.**

- Family: F-1.2 applies because the central contribution is an evidence/evaluation role for detrending under a non-stationarity-handling claim. Candidate Family: `F4`.
- Axes: Section 11.1 applies because the F4 role has no single restoration coordinate. All three axes are `n/a (evidence)`.
- Grade: Rule 9.1 gives `-`.
- Layer: the anomaly-detection comparison satisfies the direct-treatment, matched-task and reported-result conditions of Section 10.1 for that task, so L1 is available **for anomaly detection**. Section 10.1 condition 5 does not permit transferring that result to forecasting. Candidate Layer: `L1 (anomaly-detection scope)`.

**Rule-derived candidate.** `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1`, with the scope annotation `anomaly detection`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The L1 label is restricted to the evaluated anomaly-detection task. If a later synthesis cites this row for forecasting benefit, the correct result is not another L1 label; it is a scope violation and the citation must be rejected.

### 13.9 Example 9: spectral-phase outlier, [34] Ali_2019_ICEEMDANWave

**Evidence facts.** The available metadata and abstract describe ICEEMDAN applied to significant-wave-height data, followed by an ELM model. The visible record identifies IMFs or decomposition components, but does not expose complex spectral coefficients, phase manipulation, or a phase-bearing frequency decomposition.

**Rule trace.**

- Family: F-1 identifies a decomposition-plus-prediction method. F-2.1 is satisfied by the explicit ICEEMDAN decomposition; F-2.2 is satisfied when the components are consumed by the ELM; no joint optimisation is reported; and the components enter the forecasting task. Candidate Family: `F1`.
- Axis 1: the units are ICEEMDAN components, so Rule 6.3 gives `component-level`.
- Axis 2: Rule 7.3 requires an explicit complex or phase-bearing spectral object. None is visible. Rule 7.4 therefore gives `trend-seasonal`. The word `wave` in the application domain is not evidence of a spectral-phase operation.
- Axis 3: the components are combined in the reconstruction path, so Rule 8.2 gives `component-recombination`.
- Grade: component reconstruction is not an exact analytic inverse, so Rule 9.4 gives `III`.
- Layer: the retained description reports an application comparison but does not establish a controlled removal/restoration contrast; Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** Table A1 and `frozen_assignment_v2.csv` print `F1 / component-level / trend-seasonal / component-recombination / III / --`. Disposition: `v2_change (Axis 2 spectral-phase -> trend-seasonal); closed`. The manual does not infer phase from the ICEEMDAN name, the wave application domain, or the fact that IMFs have different frequency content.

## 14. Boundary-case master list

The six boundary cases were closed at v2 on 2026-11-27. This is the operative boundary set; Table A1 and `frozen_assignment_v2.csv` agree with every final coordinate below.

| Ref | Citation key | Final v2 coordinate | Rule applied | Decision |
|---:|---|---|---|---|
| [34] | `Ali_2019_ICEEMDANWave` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | Axis 2: `spectral-phase` requires an explicit complex or phase-bearing spectral object; IMFs alone fail the test (Section 7.3). | Changed Axis 2; closed. |
| [38] | `Sulaiman_2022_ResidentialEMD` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External EMD before separate component prediction and integration (F-2). | Changed Family F3 -> F1; closed. |
| [40] | `Yang_2019_EMDELMWind` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External EMD consumed by a separately described predictor (F-2). | Held; closed. |
| [48] | `Huang_2022_MEMDPeakLoad` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External MEMD before a separately described SVR; no joint optimisation (F-2). | Held; closed. |
| [50] | `Li_2023_HeatLoadMEMD` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External MEMD before forecasting and component reconstruction (F-2). | Changed Family F3 -> F1; closed. |
| [75] | `Duan_2023_HypernetDistShift` | `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1` | Evidence role without one removed object and restoration map (F-1.2, 11.1); matched HTSF-versus-base forecasting comparison (10.1). | Held; closed. |

The closed outcomes are therefore: `[38]` and `[50]` move from F3 to F1; `[40]` and `[48]` remain F1 for the same external-decomposition reason; `[34]` moves from `spectral-phase` to `trend-seasonal`; and `[75]` remains F4 with the evidence-marker triple and L1. The alternative `F2 + coordinate` coding for `[75]` is rejected. No boundary row is pending.

## 15. Adjudication target set

The machine-readable target inventory is `corpus_audit/coding_adjudication_targets.csv`. It contains one row for each unique target and exactly one `adjudication_status` column. All 37 unique targets have status `closed`. The union contains the 32 historical conflict rows, the six boundary rows and the 11 L1 rows; overlap is retained through flags, not duplicate rows.

### 15.1 The 32 conflict rows

The conflict set is exactly:

```text
[19] [22] [27] [81] [63] [29] [67] [82] [68] [69] [66] [87] [97]
[3] [95] [103] [91] [88] [93] [94] [90] [101] [89] [99] [98] [100]
[96] [83] [92] [75] [71] [6]
```

There are 25 Family conflicts and seven Layer conflicts:

- **Family conflicts (25):** `[82]`, `[68]`, `[69]`, `[66]`, `[87]`, `[97]`, `[3]`, `[95]`, `[103]`, `[91]`, `[88]`, `[93]`, `[94]`, `[90]`, `[101]`, `[89]`, `[99]`, `[98]`, `[100]`, `[96]`, `[83]`, `[92]`, `[75]`, `[71]`, `[6]`. All 25 are historical vocabulary normalisations: 23 are `F4' -> F4` and two are `F2+F4' -> F2+F4`. They are not substantive mechanism changes.
- **Layer conflicts (7):** `[19]`, `[22]`, `[27]`, `[81]`, `[63]`, `[29]`, `[67]`. Six have frozen L3 and no historical layer value; one has frozen L1 and no historical layer value. The v2 decision retains the frozen Layer in all seven cases.

The row-level decision for every conflict is recorded in `corpus_audit/adjudication_table.csv`. Historical aliases are normalised before comparison and never create new Family literals.

### 15.2 The six boundary rows

The boundary set is exactly:

```text
[34] Ali_2019_ICEEMDANWave
[38] Sulaiman_2022_ResidentialEMD
[40] Yang_2019_EMDELMWind
[48] Huang_2022_MEMDPeakLoad
[50] Li_2023_HeatLoadMEMD
[75] Duan_2023_HypernetDistShift
```

Their final coordinates and decisions are listed in Section 14. `[75]` is simultaneously a conflict target, a boundary target and an L1 target, but occurs once in the unique target inventory.

### 15.3 The 11 v2.0 L1 adjudication rows

The historical v2.0 L1 audit set is exactly the following 11 rows, in the requested reference order:

| Ref | Citation key | Final Family | Final Layer | L1 scope |
|---:|---|---|---|---|
| [82] | `Zeng_2023_TransformersEffective` | `F4` | `L1` | controlled comparison of the stationarity treatment |
| [68] | `Li_2026_OverStationBus` | `F4` | `L1` | controlled comparison of the stationarity treatment |
| [69] | `Walczewski_2024_StationarSolar` | `F4` | `L1` | controlled comparison of the stationarity treatment |
| [66] | `Yang_2024_EMDLeakage` | `F4` | `L1` | controlled leakage-safe protocol versus comparator |
| [103] | `Li_2026_AffineMapping` | `F4` | `L1` | controlled mapping/restoration comparison |
| [91] | `Chen_2024_SSMDetrend` | `F4` | `L1` | anomaly-detection task only |
| [83] | `Ahmed_2026_NormTSFM` | `F4` | `L1` | controlled normalisation comparison |
| [92] | `Cai_2023_MemDA` | `F2+F4` | `L1` | dual-role source-level comparison |
| [75] | `Duan_2023_HypernetDistShift` | `F4` | `L1` | HTSF versus corresponding base forecaster |
| [6] | `Malla_2026_StationarityTransformEval` | `F4` | `L1` | stationarity-transform evaluation protocol |
| [67] | `Kreuzer_2025_UnpackTrend` | `F3` | `L1` | controlled trend-removal comparison |

Every listed row satisfied the six-slot L1 gate in v2.0. In v2.1, `Malla_2026_StationarityTransformEval` is removed and `Chen_2024_SSMDetrend` is reclassified from L1 to L2, leaving nine retained L1 rows; this historical adjudication inventory remains unchanged as provenance.

### 15.4 Closed-target accounting

```text
Unique targets             37
Conflict targets           32  (25 Family aliases + 7 Layer holds)
Boundary targets            6
L1 targets                 11
Status                    closed for all 37
Field decisions           222  (37 targets x 6 fields)
```

The target CSV is a closure and provenance record, not an independent assignment table. The current labels are read from `frozen_assignment_v2_1.csv`.

## 16. Mechanical validation and frozen invariants

### 16.1 Executable decision checks

A validator applies the following checks without reading narrative prose. Failure of any check blocks release.

```text
family in {F1, F2, F3, F4, F5 (out-of-family), F2+F4}
axis1 in {component-level, global-instance, local-slice, frequency-band,
         none, n/a (evidence), n/a (out-of-family), n/a}
axis2 in {trend-seasonal, position-scale, spectral-phase, none,
         alignment (out-of-family), n/a (evidence), n/a}
axis3 in {component-recombination, affine, state-recursion,
         frequency-band-recomposition, distribution-parameter, identity,
         n/a (evidence), n/a (out-of-family), n/a}
grade in {I, II, III, -}
layer in {L1, L2, L3, L4, --}
```

The three non-applicability forms are mutually exclusive and triple-valued on the axes:

```text
if family == F4 and no single mechanism coordinate exists:
    axis1 == axis2 == axis3 == n/a (evidence)
    grade == -
    evidence_layer may still be L1, L2, L3, L4 or --

if family == F5 (out-of-family):
    axis1 == n/a (out-of-family)
    axis2 == alignment (out-of-family)
    axis3 == n/a (out-of-family)
    grade == -
    evidence_layer == -- unless a separate evidence rule independently applies

if family == F2+F4 and no single role-specific coordinate exists:
    axis1 == axis2 == axis3 == n/a
    grade == -

otherwise:
    no axis may use n/a, n/a (evidence), or n/a (out-of-family)
    grade != - unless no restoration coordinate applies to the evaluated method

if layer == --:
    the source satisfies none of L1, L2, L3 or L4
```

Single-axis marker combinations are invalid. A missing source, unavailable full text or failed search is never converted into a marker. During a new audit it is recorded as the audit-only state `UNDECIDABLE`; `UNDECIDABLE` and `pending_adjudication` are forbidden in every released v2 label.

Family, axes, Grade and Layer are independent fields. A Family change does not mechanically change Layer, and an L1 measurement does not imply a coordinate-bearing mechanism family.

### 16.2 Row and set invariants

The current v2.1 snapshot satisfies:

| Check | Required value |
|---|---:|
| Table A1 rows | 97 |
| `frozen_assignment_v2_1.csv` rows | 97 |
| Unique refs in v2.1 | 97 |
| Unique citation keys in v2.1 | 97 |
| Crosswalk exact alignments retained in v2.1 | 66 |
| Crosswalk conflicts retained in v2.1 | 31 |
| Closed v2.0 target rows | 37 |
| Unique refs in target CSV | 37 |
| Historical v2.0 conflict targets | 32 |
| Boundary targets | 6 |
| Historical v2.0 L1 targets | 11 |
| Adjudication table rows | 222 |
| Final `UNDECIDABLE` labels | 0 |
| Final `pending_adjudication` statuses | 0 |

The census is explicit rather than inferred:

```text
Family: F1=24, F2=23, F3=23, F4=22, F5=3, F2+F4=2

Axis 1: component-level=44, global-instance=15, local-slice=7,
        frequency-band=7, none=1, n/a (evidence)=19,
        n/a (out-of-family)=3, n/a=1

Axis 2: trend-seasonal=44, position-scale=22, spectral-phase=7,
        none=1, alignment (out-of-family)=3, n/a (evidence)=19, n/a=1

Axis 3: component-recombination=44, affine=13, state-recursion=7,
        frequency-band-recomposition=7, distribution-parameter=2,
        identity=1, n/a (evidence)=19, n/a (out-of-family)=3, n/a=1

Grade: I=8, II=7, III=58, -=24
Layer: L1=9, L2=5, L3=10, L4=7, --=66
```

`corpus_audit/frozen_assignment_v2_1.csv` is the sole count authority. Supplementary Table A1, the main-text counts and `corpus_audit/recount_diff.csv` must be generated from or checked against that file. A frozen label cannot be changed by editing a count, and a count cannot be changed by hand.

### 16.3 Cross-file integrity

For release, a validator checks:

1. Every v2.1 row is identified by a unique `(ref, citation_key)` pair.
2. The six frozen fields in Supplementary Table A1 equal `family_v2`, `axis1_v2`, `axis2_v2`, `axis3_v2`, `grade_v2` and `layer_v2` row by row.
3. `frozen_assignment_v1.csv` is mechanically derivable from the archived Table A1 in `corpus_audit/archive_v1_pre_v2/supplementary_A.tex`.
4. The target CSV has 37 unique rows and exactly one `adjudication_status` column, with every value equal to `closed`.
5. `adjudication_table.csv` has exactly six field rows per target and exactly 222 rows in total; each `final_v2` value equals the corresponding v2 field.
6. The historical v2.0 conflict set has 32 refs and the boundary and L1 sets have six and 11 refs respectively; all match Sections 15.1-15.3.
7. No released file contains `UNDECIDABLE` as a final label or `pending_adjudication` as a status.
8. All reported manuscript counts equal a fresh census of the v2.1 CSV.
9. `corpus_audit/corpus_crosswalk.csv` still has SHA-256 `7C4C6B087DD6198D3391AC4B9FCCDC53AEA7A751B4FE9E409F9C203C65BBF79B`.

### 16.4 Protected v1 archive and current artefacts

The pre-v2 files are preserved under `corpus_audit/archive_v1_pre_v2/`. Their SHA-256 values are:

| Archived v1 file | SHA-256 |
|---|---|
| `body.tex` | `3B903311E09D956059B92E4D596F98D20C390EDE10DBB0172BCC57656E067147` |
| `supplementary_A.tex` | `3948ADF2041B18EA368F7B24B3BA25D13F38A26C784E88E50429851CF59ECE9F` |
| `coding_manual.md` | `1BAE28B4C42809EA8A8F57E403E1212EEC2C59B8403D5F85F30431393D6AD80F` |

The current `body.tex` and `supplementary_A.tex` are intentionally synchronised to v2 and must not be compared with the v1 hashes above. The historical crosswalk is not rewritten: its hash is the protected invariant. Current PDF, LaTeX and CSV hashes are recorded at release time in the audit record rather than substituted into the v1 archive table.

## 17. Change control and release limitations

Version 2.1 is frozen on 2026-11-30. The release state is:

- `frozen_assignment_v1.csv`: archived pre-v2 baseline, retained unchanged;
- `frozen_assignment_v2.csv`: archived v2.0 source, retained unchanged;
- `frozen_assignment_v2_1.csv`: current authority, 97 rows;
- `coding_adjudication_targets.csv`: 37 closed targets;
- `adjudication_table.csv`: 222 field decisions; and
- `corpus_audit/corpus_crosswalk.csv`: unchanged historical input.

Any later label change requires a new version, a new source location and rule trace, a row-level adjudication record, synchronisation of Table A1 and the manuscript counts, and a complete recount. It must never overwrite v1, v2.0 or v2.1 in place.

The following are prohibited in an ordinary edit:

- replacing a v2 value with a rule-derived candidate;
- changing a frozen label to make a count or narrative sentence agree;
- converting missing evidence into `n/a`, `-` or `--`;
- treating `F4'` or `F2+F4'` as a new Family;
- editing a count without regenerating it from v2;
- treating the target CSV as an assignment authority; and
- reporting an audit-only state as a final label.

The corpus remains **single-coded**. Round 1 compared the existing blind single-coder record with v1. Round 2 is a deterministic replay of the revised manual against adjudicated v2, not an independent second-human coding study. Its kappa values measure rule-replay consistency only. Independent human inter-coder reliability remains a release limitation and must not be claimed as completed.


## 14. Final integrated corpus (version 2.1-ext-final)

The final manuscript uses one integrated mechanism corpus: the frozen 97-source core, 25 verified Chinese-language extension sources, and four adjacent positioning papers cited but not mechanism-coded. The machine-readable final assignment is `data/frozen_assignment_v2_1_revised.csv`; the display numbers in it are generated from the final BBL via `data/citation_key_number_crosswalk.csv`.

The extension rows use the same controlled vocabulary and mechanism-coordinate rules as the core. Twenty-five extension entries are retained: 19 are F1 component-level / trend-seasonal / component-recombination / Grade III / L2; six are F2 with the coordinates listed below, one of which is L1. The final integrated totals are 122 rows, 99 mechanism coordinates, and evidence layers L1=14, L2=25, L3=10, L4=7, not applicable=66.

| Citation key | Family | Axis 1 | Axis 2 | Axis 3 | Grade | Layer |
|---|---|---|---|---|---|---|
| `ZHEXT01Zhou2025` | F2 | global-instance | position-scale | affine | III | L2 |
| `ZHEXT02Geng2026` | F2 | global-instance | position-scale | affine | III | L2 |
| `ZHEXT03Li2025` | F2 | global-instance | position-scale | affine | III | L2 |
| `ZHEXT07Feng2025` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT08Liu2025` | F2 | global-instance | position-scale | affine | II | L2 |
| `ZHEXT11Chen2024` | F2 | global-instance | position-scale | affine | II | L2 |
| `ZHEXT17Zhen2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT18Wang2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT19Wu2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT22Zhang2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT25Wang2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT28Xu2020` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT29Wang2021` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT30Zhao2020` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT31Wang2019` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT32Zhang2019` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT34Cao2018` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT36Xu2018` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT37Wang2018` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT38Kang2018` | F2 | global-instance | trend-seasonal | state-recursion | I | L1 |
| `ZHEXT41Zhang2017` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT42Wang2016` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT46Li2015` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT48Su2016` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT50Zhang2015` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |

Reference numbers are display values regenerated from the final BBL. The stable primary identifier remains the citation key.
=======
# Coding Manual: What Non-Stationarity Handling Can Support

**Version:** 2.1  
**Freeze date:** 2026-11-30  
**Scope:** the frozen 97-source corpus reproduced in Supplementary A, Table A1; the sole count authority is `corpus_audit/frozen_assignment_v2_1.csv`.  
**Purpose:** define reproducible rules for the Family, Axis 1, Axis 2, Axis 3, Grade and Evidence-layer fields, and for the three non-applicability markers.

## 1. Authority, status and scope

### 1.1 Frozen record and rule-derived candidates

The machine-readable v2.1 assignment in `corpus_audit/frozen_assignment_v2_1.csv` is the sole count authority for the present review. Supplementary Table A1 is synchronised to that file. v2.1 is derived from v2.0 by removing `Malla_2026_StationarityTransformEval` and changing `Chen_2024_SSMDetrend` from L1 to L2; v2.0 remains unchanged. The pre-v2 baseline is preserved in `corpus_audit/archive_v1_pre_v2/`, and `corpus_audit/frozen_assignment_v1.csv` is its derived, read-only snapshot. A coder must distinguish:

- the **frozen v2.1 label** printed in Table A1 and stored in `frozen_assignment_v2_1.csv`; and
- a **rule-derived candidate label** obtained by applying this manual to the available evidence.

The 32 historical crosswalk conflicts, the six boundary rows and the 11 L1 rows have completed documented adjudication. The closed inventory is recorded in `corpus_audit/coding_adjudication_targets.csv`; the row-level decision is in `corpus_audit/adjudication_table.csv`. A candidate that differs from v2.1 is an audit finding, not permission to edit a label outside a new versioned release.

No official cell may be blank or carry an audit-only state. Every final row must use one valid literal from Section 3; `UNDECIDABLE` is never a final label.

### 1.2 Unit of coding

The unit is one bibliographic source, identified by citation key and reference number. A row records the role that the source plays in this review, not the source's venue, prestige or algorithmic label.

Coding the family and coding the evidence layer are separate operations. A source can be an F4 evidence source and still report an L1 measurement. Conversely, a source can describe a mechanism in detail and receive `--` because it does not contribute one of the four empirical evidence layers.

### 1.3 Primary task and primary claim

For each source, identify:

- the **evaluated task** whose metric is reported;
- the **primary claim** made for the non-stationarity-handling treatment; and
- the **comparison** used to support that claim.

If a source evaluates several tasks, code the task to which its central non-stationarity claim applies and record that task in the evidence note. Do not transfer an L1 result from one task to another. For example, an anomaly-detection result cannot be cited as a forecasting-benefit result.

If several removal operators occur in one pipeline, code the operator whose effect is the object of the primary claim. If no single operator can be selected without changing the claim, use the marker rules in Section 11 rather than choosing one by narrative convenience.

## 2. Evidence hierarchy and evidence sufficiency

Use evidence in the following order:

1. full text, including methods, equations, data-flow diagrams, appendices and experiment tables;
2. source-supplied supplement, code or documentation;
3. title, abstract and indexed metadata; and
4. review notes that quote one of the preceding levels.

A coder must record the location of each decisive statement: section, table, figure, equation, appendix or page. A claim about implementation requires implementation evidence. A claim about a result requires a result table or text reporting the value, difference or significance.

The following are not evidence by themselves:

- the name `EMD`, `MEMD`, `ICEEMDAN`, `normalization`, `hypernetwork` or `adaptation`;
- the fact that a predictor is a neural network;
- the fact that a pipeline is described as `end-to-end`;
- a performance table that does not identify the compared treatment;
- another source's characterization of the method; or
- the frozen label itself.

If the available evidence cannot decide a field during a new audit, the coder records the audit-only state `UNDECIDABLE` and refers the row to adjudication under Section 12. `UNDECIDABLE` is not a controlled final literal and must not appear in `frozen_assignment_v2_1.csv`. Missing evidence is not coded as `n/a`, `-` or `--`; those literals have the specific meanings defined below.

## 3. Controlled vocabulary

Only the following literals are valid. Matching is case-sensitive and includes the stated punctuation.

| Field | Permitted literals |
|---|---|
| Family | `F1`; `F2`; `F3`; `F4`; `F5 (out-of-family)`; `F2+F4` |
| Axis 1 | `component-level`; `global-instance`; `local-slice`; `frequency-band`; `none`; `n/a (evidence)`; `n/a (out-of-family)`; `n/a` |
| Axis 2 | `trend-seasonal`; `position-scale`; `spectral-phase`; `none`; `alignment (out-of-family)`; `n/a (evidence)`; `n/a` |
| Axis 3 | `component-recombination`; `affine`; `state-recursion`; `frequency-band-recomposition`; `distribution-parameter`; `identity`; `n/a (evidence)`; `n/a (out-of-family)`; `n/a` |
| Grade | `I`; `II`; `III`; `-` |
| Evidence layer | `L1`; `L2`; `L3`; `L4`; `--` |

Do not substitute `NA`, `N/A`, `na`, an en dash for `-`, an em dash for `--`, or `F4-prime` for `F4`. The historical aliases `F4'` and `F2+F4'` normalise to `F4` and `F2+F4`; they are not additional families.

## 4. Common definitions used by the field rules

**Removal operator.** A declared map that transforms the input by deleting, filtering, subtracting, normalising, decomposing or otherwise separating a named structure from the forecasting representation.

**Restoration map.** A declared map from the processed representation or its forecast back to the original target coordinate. It may be an exact inverse, a learned inverse, a recursive reconstruction, a component sum or a band recomposition.

**Implementation locus.** The place where the removal is executed: a separate preprocessing stage outside the predictor, or an operation inside the learned model whose parameters are optimised with the prediction objective.

**Identity/no-removal coordinate.** A row retained in a mechanism family although its declared contract coordinate is `none / none / identity`: no explicit structure is removed and no restoration change is applied. It is a boundary anchor, not an absent row.

**Evaluated method.** For an F4 source, the method whose mechanism coordinate is being recorded. The coordinate describes that method, not the source's role as an evaluation paper.

**Like-for-like measurement.** Two or more conditions use the same evaluated task, data split, forecast origin, input information set, horizon and metric family, and differ in the non-stationarity-handling treatment under test.

## 5. Family decision rule

Family records the source's role in the review. Apply the following steps in order.

### 5.1 Step F-1: identify the central role

1. If the source's central object is time alignment rather than removal of a target-series structure, assign `F5 (out-of-family)`.
2. If the source's central contribution is evidence, theory, a boundary, an evaluation, a benchmark, leakage analysis, reproducibility analysis or an auxiliary adaptation mechanism whose removal and restoration maps are not a single contract coordinate, assign `F4`.
3. If the source itself instantiates a decomposition, normalisation or learned representation under the contract, assign the corresponding mechanism family using Steps F-2 to F-4.
4. If a method row and an evidence role are both present and independently central, apply Step F-5.

A neural predictor, a hypernetwork, a learned decomposition module or an end-to-end training phrase does not by itself change the family. The deciding fact is whether a coder can identify the removal operator, its implementation locus and its restoration path.

### 5.2 Step F-2: F1, explicit external decomposition

Assign `F1` when all of the following hold:

1. a decomposition operator is explicitly invoked;
2. the operator runs as a separate preprocessing or component-generation stage outside the predictor, or its output is consumed as a fixed representation by a separately described downstream learner;
3. the decomposition is not jointly optimised with the downstream predictor; and
4. the resulting components enter the downstream task.

An algorithm whose output is data-dependent, such as EMD, EEMD, CEEMDAN, ICEEMDAN, VMD or MEMD, still qualifies as external when it is executed before the predictor. The decisive test is stage order and optimisation locus, not the algorithm name or the presence of a neural downstream learner. An EMD, MEMD or ICEEMDAN application with externally generated IMFs or modes consumed by a separately described learner is `F1`; it becomes `F3` only when the decomposition or representation is jointly optimised with prediction or implemented inside the trained architecture.

### 5.3 Step F-3: F2, normalisation and restoration

Assign `F2` when the source's central method:

1. removes or estimates a location, scale, spectral or distributional object; and
2. declares a restoration, denormalisation or compensation path; or
3. is an explicit identity/no-removal anchor in the normalisation/adaptation lineage.

**Mechanical form.** Assign `F2` if and only if condition 3 holds, or conditions 1 and 2 both hold.

A generic hypernetwork that generates predictor parameters is not F2 unless the source identifies an input object that is removed and a corresponding restoration operation. Merely changing model parameters under distribution shift is not an affine-normalisation contract.

### 5.4 Step F-4: F3, learned or architecture-internal decomposition

Assign `F3` when either condition holds:

1. decomposition or representation learning is jointly optimised with the prediction objective; or
2. the removal operator is implemented inside the model architecture and its representation changes with training.

Assign `F1`, not `F3`, when the decomposition is invoked externally and a separate predictor consumes its components. Assign `F2`, not `F3`, when the mechanism is normalisation rather than decomposition. The presence of an adaptive algorithm or a neural downstream learner does not establish F3.

### 5.5 Step F-5: F2+F4

Assign `F2+F4` only when both roles are independently supported:

1. the source instantiates a normalisation mechanism with a coded coordinate; and
2. the source also contributes a distinct evidence, evaluation or auxiliary role that is separately used in the review.

A method result table does not automatically create an F4 role. The two roles must be visible in separate source contributions or in an explicitly dual-purpose study. A coordinate on an F4 row does not create a dual label.

### 5.6 Family decision summary

| Condition | Family |
|---|---|
| Alignment changes correspondence between series and does not remove a target-series structure under the contract | `F5 (out-of-family)` |
| Central contribution is evidence, theory, evaluation, leakage, benchmark, reproducibility or auxiliary adaptation without one contract coordinate | `F4` |
| Explicit decomposition outside the predictor, consumed by a downstream learner | `F1` |
| Normalisation/restoration mechanism, including an explicit identity anchor | `F2` |
| Decomposition or representation learning internal to the model or jointly trained with prediction | `F3` |
| Independent normalisation-method and evidence roles | `F2+F4` |

## 6. Axis 1 decision rule: removal granularity

Axis 1 records the support over which the removal is executed. Apply the steps in this order only after a mechanism coordinate exists.

1. If the row is an explicit identity/no-removal coordinate, assign `none`.
2. If the source transforms the input into explicit frequency bands and treats each band as the removal unit, assign `frequency-band`.
3. If the source separates the input into named components, modes or trend/seasonal parts and the removal or consumption is component-wise, assign `component-level`.
4. If one statistic or map is estimated over the whole coded input instance and applied to every point in that instance, assign `global-instance`.
5. If statistics or maps are estimated separately on local temporal slices or patches inside one input instance, assign `local-slice`.
6. If no removal operator is declared and the row is not the identity anchor, do not invent a granularity; use the applicable marker in Section 11.

**Mechanical distinctions.**

- A finite look-back window is one instance. A statistic computed once over that whole look-back is `global-instance`; repeating it over subwindows within the look-back is `local-slice`.
- EMD, MEMD and ICEEMDAN outputs are `component-level` when they are consumed as modes. Using a frequency-related word in the method description does not make them `frequency-band`.
- `frequency-band` requires an explicit band decomposition such as a Fourier, STFT, wavelet or equivalent spectral transform whose bands are the units of removal or processing.
- If several supports coexist, code the one used by the removal operator selected under Section 1.3. If no single support can be selected, apply the marker rule.

## 7. Axis 2 decision rule: removed content

Axis 2 records the object that the selected removal operator removes or separates. Apply the following order.

1. If the row is an explicit identity/no-removal coordinate, assign `none`.
2. If the operator estimates and removes location, scale, mean, variance, quantile or affine statistics, assign `position-scale`.
3. If the operator explicitly represents and manipulates complex spectral coefficients, amplitude and phase, or phase-bearing frequency content, assign `spectral-phase`.
4. If the operator separates smooth level, trend, seasonality, low-frequency structure or mode bundles that are not an explicit phase-bearing spectral representation, assign `trend-seasonal`.
5. If the source is an F5 alignment row, assign `alignment (out-of-family)`.
6. If no removed content can be identified, use the applicable marker in Section 11.

**Mechanical distinctions.**

- The words `frequency` or `spectral` in a title do not establish `spectral-phase`. The source must expose an explicit frequency-domain object that preserves phase or complex spectral content.
- EMD/MEMD/ICEEMDAN intrinsic mode functions without an explicit phase-bearing spectral transform are coded as `trend-seasonal`, not `spectral-phase`.
- A trend filter and a seasonal decomposition can both be `trend-seasonal`, even if one is smooth and the other is periodic.
- If both a position-scale statistic and a trend component are removed, choose the object whose removal is the object of the primary claim. If neither is primary, do not use majority vote; apply the marker rule.

## 8. Axis 3 decision rule: restoration mapping

Axis 3 records how the source returns the processed representation or prediction to the target coordinate. Apply the following order.

1. If the row is an explicit identity/no-removal coordinate, assign `identity`.
2. If separately predicted components are summed, concatenated or otherwise recombined, assign `component-recombination`.
3. If the restoration is an inverse affine map using stored location and scale state, assign `affine`.
4. If the restoration recursively propagates an observed level, difference, state or previous output, assign `state-recursion`.
5. If separately predicted frequency bands are inverse-transformed, assign `frequency-band-recomposition`.
6. If the restoration is expressed through a distribution parameter, quantile, scale parameter or parameter-to-observation map, assign `distribution-parameter`.
7. If no restoration mapping is declared, use the applicable marker in Section 11.

**Mechanical distinctions.**

- Storing a per-instance mean and standard deviation and applying their inverse is `affine`.
- Reconstructing a level by adding a predicted difference to the last observed value is `state-recursion`.
- Forecasting each IMF separately and summing the forecasts is `component-recombination`, even when the components came from an external EMD operator.
- An identity/no-removal row receives `identity` on Axis 3 and `-` in Grade; the identity coordinate is not an exact inverse grade.

## 9. Grade decision rule

Grade describes the restoration map, not the quality of the source, the evidence layer or the size of a reported improvement. Apply the following order.

1. If the row has no applicable restoration coordinate, assign `-`.
2. If the source reports an exact analytic inverse using stored input state and no estimated trajectory is needed, assign `I`.
3. If restoration is learned, estimated, partial or data-dependent, but is not a full re-prediction of the removed object, assign `II`.
4. If the removed component must be forecast, regenerated, structurally recombined or otherwise re-predicted, assign `III`.

The following cases receive `-` because no restoration grade applies:

- F4 evidence rows marked `n/a (evidence)`;
- F5 alignment rows marked `n/a (out-of-family)`;
- the explicit identity/no-removal coordinate; and
- the dual-role row marked `n/a`.

A coordinate-bearing F4 row is not automatically `-`. If the row records the evaluated method's restoration map, assign `I`, `II` or `III` from that map. Grade is independent of whether the source has an empirical layer; an F4 L1 row can therefore carry a grade when its coordinate is defined.

## 10. Evidence-layer decision rule

Layer records what the source can support, not the source's family, venue or claimed sophistication. Apply the following steps in order.

### 10.1 Step L-1: execute the L1 gate

Assign `L1` only when all five conditions hold. At minimum, the record must identify a baseline or ablation and report at least one metric for the treatment-versus-comparator contrast; a claim, a mechanism diagram or an unpaired performance table is insufficient.

1. **Direct treatment correspondence.** The source reports a measurement for the non-stationarity-handling treatment under test. For a coordinate-bearing mechanism row, this means a declared removal, restoration, correction, leakage-control or identity/no-removal operation. For an F4 evidence source, the measured object may be the source's declared handling package, provided that package is the object of the source's central claim.
2. **Matched task and protocol.** Treated and comparison conditions use the same evaluated task, data split, forecast origin, available information set, horizon, target definition and metric family.
3. **Reported comparator and result.** A baseline, ablation or alternative treatment is identified, and the source reports a value, difference, significance result or effect size for the reported metric.
4. **Attribution is not a task substitution.** The comparison must not change only the backbone, parameter budget or training budget while the handling mechanism is held fixed. If the treatment is itself an architectural package, the comparison must use the corresponding base architecture and the resulting attribution limit must be recorded.
5. **Scope of the claim.** The measured task must be the task for which the L1 code is used. An anomaly-detection result cannot support a forecasting-benefit claim.

For an identity/no-removal row, condition 1 requires an explicit removal-or-restoration versus identity/no-removal contrast. A generic adaptation-on versus adaptation-off comparison is an L3 design comparison, not an L1 removal/restoration contrast.

**Executable test.** The L1 gate passes only when the evidence note can fill all six slots: (i) evaluated task; (ii) treatment condition; (iii) comparator; (iv) metric; (v) reported result; and (vi) source location. A blank in any slot fails the gate. L1 records the existence of a direct measurement, not the direction or significance of its result; positive, null and adverse findings are reported separately and do not change the layer literal.

### 10.2 L1 counterexamples

The following do not satisfy the gate:

- a mechanism diagram or narrative with no measured comparator;
- a comparison with an unrelated external model where the non-stationarity treatment is not the changed factor;
- a change in backbone, parameter count or training budget only;
- a result on interpolation used to claim extrapolation;
- a forecasting result used to claim decision utility;
- a result on anomaly detection used to claim forecasting benefit;
- for [81], a with/without-adaptation comparison that does not declare a removal/restoration operation or an identity-versus-removal contrast; and
- for [66], a leakage-diagnosis discussion without a controlled comparison of a leakage-safe protocol. The source has the comparison, so [66] passes L1; a source that only describes the hazard would not.

### 10.3 L2, L3 and L4

If the L1 gate fails, apply the remaining layers in this order.

- **L2:** the source supplies a mechanism, taxonomy, theory or application-level explanation that informs the review but does not encode an applicability condition or a controlled measurement.
- **L3:** the source's design itself encodes an applicability condition, for example a stationarity-aware selection rule, an adaptation schedule, an identity/no-removal anchor or an architecture chosen for a stated regime.
- **L4:** the source evaluates or documents evaluation, leakage, benchmark fairness, reproducibility, drift methodology or a related measurement protocol.

### 10.4 `--`

Assign `--` when the source contributes only a mechanism, algorithm or application example and does not satisfy L1--L4. A standard model-performance table is not automatically L1. The double hyphen means that the four empirical evidence layers are not applicable; it does not mean that the row is missing or unstudied.

### 10.5 Layer priority and method-row separation

When more than one layer could be argued, use the first applicable item in this order: L1, L4, L3, L2, `--`. This order prevents a design description from displacing a valid controlled measurement and prevents a generic application explanation from displacing an explicit evaluation methodology.

A method row in a narrative comparison table may display `--` while the Table A1 source-level layer is L1. The method row describes the method's evidence role in that table; Table A1 describes the source-level evidence the review may use. Do not copy a `--` from a method-comparison cell into the source's evidence-layer field.

## 11. Marker rules

### 11.1 `n/a (evidence)`

Use `n/a (evidence)` on all three axes together only when both conditions hold:

1. the source has the F4 evidence or auxiliary role; and
2. the evaluated method's restoration map cannot be reduced to one mechanism coordinate.

The marker is an axis marker, not a statement that the source has no evidence. It may coexist with `L1`. A coordinate-bearing F4 row must carry the coordinate and must not use this marker. An F1, F2, F3, F5 or dual-role row must not use `n/a (evidence)` merely because full text is unavailable.

### 11.2 `n/a (out-of-family)`

Use this marker only for F5 alignment rows:

- Family: `F5 (out-of-family)`;
- Axis 1: `n/a (out-of-family)`;
- Axis 2: `alignment (out-of-family)`;
- Axis 3: `n/a (out-of-family)`;
- Grade: `-`; and
- Evidence layer: `--` unless the source independently satisfies a separate evidence-layer rule.

### 11.3 `n/a`

In the frozen corpus, use `n/a` only for `Cai_2023_MemDA` [92], an F2+F4 dual-role row for which no single mechanism coordinate is assigned. Use it on all three axes together and pair it with Grade `-`.

For future adjudications, the same marker may be used only for a dual-role row whose role-specific mechanism mappings cannot be represented by one coordinate. It is never a synonym for missing data, unavailable full text, `not applicable`, `-` or `--`.

### 11.4 Single hyphen and double hyphen

- Grade not applicable: `-` (single hyphen).
- Evidence layer not applicable: `--` (two hyphens).
- These are different fields and must never be interchanged.

## 12. Conflict precedence and frozen-label protocol

### 12.1 Core precedence statement

> When a source contains both a removal operator and an ablation-based measurement, Family follows the implementation locus of the removal operator; Layer follows the most direct controlled measurement of the task being evaluated.

The Family decision and the Layer decision are therefore independent. A source can be F1 because its decomposition is external and L1 because its controlled ablation measures that external operator. A source can be F4 because its contribution is evidence and still be L1 because its controlled comparison measures the evaluated handling package.

### 12.2 Ordered precedence rules

1. **Full-text implementation evidence controls Family and the axes.** Titles, abstracts and algorithm names cannot override an observed data-flow locus.
2. **The evaluated-task measurement controls Layer.** Do not assign a layer from the method's architecture or from a narrative claim of benefit.
3. **Family does not control Layer and Layer does not control Family.** Never change F4 to F2 merely because the source has an L1 result, and never promote a row to L1 merely because it has a coordinate.
4. **Axis 1, Axis 2 and Axis 3 are coded from the selected removal/restoration implementation.** Do not infer axes from a benchmark, a baseline or a performance result.
5. **The historical vocabulary is normalised before comparison.** `F4'` is `F4`; `F2+F4'` is `F2+F4`; these are not substantive family conflicts.
6. **A source with two independent roles may be `F2+F4`.** A source with a coordinate and a measurement table is not automatically dual-role.
7. **A source with multiple operators uses the operator selected under Section 1.3.** If the claim cannot identify one operator, use `n/a (evidence)` only where Section 11.1 permits; otherwise record `UNDECIDABLE` for adjudication.
8. **Evidence sufficiency outranks preferred narrative.** If full text is unavailable and metadata cannot establish the implementation locus, do not infer a new label from the algorithm name. In a new audit, record `UNDECIDABLE`; never use `UNDECIDABLE` as a released v2 label.
9. **No majority vote across examples.** Each row is decided by its own implementation and evaluated task.
10. **The adjudicated v2 file controls counts.** A candidate label does not replace a v2 label without a new version, a row-level decision and a complete recount.
11. **Historical accounts do not outrank the current assignment.** `corpus_audit/corpus_crosswalk.csv` records v1-to-v2 conflict history; it is not a source of current labels.

### 12.3 Frozen exception handling

The v2 adjudication is closed and represented by five values:

- the pre-v2 value (`frozen_v1`) from the archived Table A1 snapshot;
- the blind label and the rule-derived candidate;
- the rule trace and the reason for the decision;
- the final value in `frozen_assignment_v2.csv`; and
- the status `closed`, the freeze date and version `2.0`.

The complete row-level record is `corpus_audit/adjudication_table.csv`. The union of the 32 historical conflict rows, six boundary rows and 11 L1 rows contains 37 unique targets because the sets overlap. All 37 are closed. A later change requires a new version and must not overwrite v1 or v2 in place.



## 13. Worked examples

### 13.0 How to read a worked example

Each example is a miniature coding record, not a replacement for Table A1. The record has five parts:

1. **Evidence facts**: only facts that are visible in the source or in the documented source metadata.
2. **Rule trace**: the numbered rule clauses applied in order.
3. **Rule-derived candidate**: the label implied by those facts under this manual.
4. **Frozen-table status**: the label printed in Table A1.
5. **Disposition**: `v2_agree`, `v2_change`, or `v2_hold`, all followed by `closed`.

A rule-derived candidate is an audit result. The examples below preserve the final v2.0 status values; `v2_change` applies to [38], [50] and [34], while the other examples are v2 holds. The v2.1 changes declared in Section 1.1 are recorded separately and do not rewrite these historical examples. When evidence is incomplete during a future audit, the temporary candidate is `UNDECIDABLE`, not a label guessed from an algorithm name. `UNDECIDABLE` cannot be released as a final label.

### 13.1 Example 1: EMD plus ELM, [40] Yang_2019_EMDELMWind

**Evidence facts.** The visible record describes a hybrid model that uses EMD, stacked auto-encoders and an extreme learning machine (ELM) for wind-speed forecasting. EMD is described as the decomposition step and the remaining model consumes its components. The available evidence is indirect review-level evidence, not a full-text implementation diagram.

**Rule trace.**

- Family: apply F-1. The source instantiates a decomposition-plus-prediction method, so it is not an F4 role. Apply F-2. EMD is explicitly invoked (F-2.1), is a component-generation step outside the separately described predictor (F-2.2), is not described as jointly optimised with the ELM (F-2.3), and its components enter the forecasting task (F-2.4). Candidate Family: `F1`.
- Axis 1: the consumed units are named EMD components or modes; Rule 6.3 gives `component-level`.
- Axis 2: the removed content is a trend/seasonal or mode bundle, not an explicit complex spectral object; Rule 7.4 gives `trend-seasonal`.
- Axis 3: component-level predictions or component representations are returned to the target by component recombination; Rule 8.2 gives `component-recombination`.
- Grade: recombination of predicted components is a re-predicted or structurally recombined restoration, so Rule 9.4 gives `III`.
- Layer: the source is an application record. No controlled removal/restoration contrast is coded in this record, so Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The implementation detail is supported indirectly, so an independent second coder remains a future verification requirement rather than a completed claim.

### 13.2 Example 2: EMD plus ELM, [38] Sulaiman_2022_ResidentialEMD

**Evidence facts.** The indexed abstract states that EMD decomposes the residential-load series into components, that the components are predicted separately, and that the final forecast is obtained by integration. No full text is available for this audit.

**Rule trace.**

- Family: F-1 identifies a decomposition-plus-prediction method. F-2.1 is satisfied by the explicit EMD invocation; F-2.2 is satisfied because the components are consumed by separate prediction and then integrated; there is no evidence of joint optimisation with a learned decomposition (F-2.3); and the components enter the forecasting task (F-2.4). Candidate Family: `F1`.
- Axis 1: components are the prediction units, so Rule 6.3 gives `component-level`.
- Axis 2: the abstract describes load components rather than an explicit phase-bearing spectral representation; Rule 7.4 gives `trend-seasonal`.
- Axis 3: separately predicted components are integrated to obtain the final forecast; Rule 8.2 gives `component-recombination`.
- Grade: the removed components are re-predicted before integration; Rule 9.4 gives `III`.
- Layer: the available source description gives an application record and no demonstrated controlled removal/restoration contrast; Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** Table A1 and `frozen_assignment_v2.csv` print `F1` in Family. Disposition: `v2_change (F3 -> F1); closed`. The abstract directly exposes external EMD, separate component prediction and integration; the missing full text remains a second-human verification limitation, not an undecided final label.

This pair therefore illustrates the coding distinction directly: [40] and [38] both expose external EMD followed by a separately described learner. The ELM name, a stacked auto-encoder, or the phrase `hybrid` does not by itself make the decomposition jointly learned. `F3` requires evidence of joint optimisation or an architecture-internal removal operator; the abstract-level facts support neither.

### 13.3 Example 3: MEMD application, [48] Huang_2022_MEMDPeakLoad

**Evidence facts.** The full-text metadata describes MEMD applied to multivariate peak-load data before a PSO-optimised SVR, with the decomposed information entering the forecasting model. The retained full text supports the external MEMD application and its component-level consumption.

**Rule trace.**

- Family: F-1 identifies an application method, not an evidence-only role. F-2.1 and F-2.2 are satisfied by explicit MEMD before the SVR; F-2.3 is satisfied because no joint optimisation of MEMD with the SVR is described; F-2.4 is satisfied because the decomposed variables enter the forecast. Candidate Family: `F1`.
- Axis 1: MEMD supplies named modes/components; Rule 6.3 gives `component-level`, not `frequency-band`.
- Axis 2: MEMD modes are not an explicit complex phase-bearing transform in the retained record; Rule 7.4 gives `trend-seasonal`.
- Axis 3: the component forecast path recombines component-level information; Rule 8.2 gives `component-recombination`.
- Grade: the components are modelled and recombined rather than restored by an exact analytic inverse; Rule 9.4 gives `III`.
- Layer: the retained record does not isolate a removal/restoration contrast, so Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. This example is a positive control for the F1/MEMD rule: a multivariate decomposition remains F1 when it is an external preprocessing stage, and its modes are not promoted to `frequency-band` merely because the method name contains `multivariate` or `decomposition`.

### 13.4 Example 4: MEMD application, [50] Li_2023_HeatLoadMEMD

**Evidence facts.** The indexed abstract states that MEMD decomposes multi-scale heat-load fluctuations into modal components before forecasting and that the components are reconstructed to improve heat-load prediction. Full text is unavailable.

**Rule trace.**

- Family: F-1 identifies a decomposition method. F-2.1 is satisfied by the explicit MEMD decomposition. The abstract describes decomposition before forecasting and reconstruction, which satisfies the external-stage criterion F-2.2. No joint optimisation or architecture-internal decomposition is reported, so F-2.3 is not evidence for F3. The resulting modes enter the forecast, satisfying F-2.4. Candidate Family: `F1`.
- Axis 1: modal components are the units; Rule 6.3 gives `component-level`.
- Axis 2: the abstract exposes modes rather than complex spectral coefficients; Rule 7.4 gives `trend-seasonal`.
- Axis 3: reconstruction from separately handled components is component recombination under Rule 8.2.
- Grade: reconstructed components are re-predicted or structurally recombined, so Rule 9.4 gives `III`.
- Layer: the available description does not establish a controlled removal/restoration contrast; Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** Table A1 and `frozen_assignment_v2.csv` print `F1` in Family. Disposition: `v2_change (F3 -> F1); closed`. The abstract directly supports decomposition before forecasting and reconstruction; the missing full text remains a second-human verification limitation.

Together, [48] and [50] establish the current MEMD rule rather than a historical exception: both applications are external-decomposition rows on the F1 side of the F1/F3 boundary.


### 13.5 Example 5: hypernetwork adaptation, [75] Duan_2023_HypernetDistShift

**Evidence facts.** The full text describes HTSF as a hypernetwork framework for forecasting under distribution shift. Hyper layers learn a representation of the input distribution and generate the weights of main forecasting layers; the source reports controlled forecasting comparisons between HTSF and the corresponding base forecasters. The source does not define a single input object that is removed and then restored through one of the contract coordinates.

**Rule trace.**

- Family: F-1.2 applies because the central contribution is an auxiliary adaptation mechanism whose removal and restoration maps do not reduce to one contract coordinate. F-3 is not satisfied because the hypernetwork does not necessarily remove a location/scale statistic with a declared inverse. F-4 is not satisfied merely by the presence of a learned representation; F-4 requires an architecture-internal or jointly optimised decomposition of a named target-series structure. Candidate Family: `F4`.
- Axes: Section 11.1 applies. The row is F4 and the evaluated method has no single coordinate. All three axes are `n/a (evidence)`. This is not an `n/a` for missing data and not a blank.
- Grade: Rule 9.1 gives `-`, because no restoration coordinate is applicable.
- Layer: the HTSF-versus-corresponding-base comparisons use the same forecasting task and report forecasting metrics. The treatment under test is the HTSF handling package, and the comparison changes that package rather than substituting a different task. The L1 gate in Section 10.1 is satisfied for the source's forecasting claim. Candidate Layer: `L1`.

**Rule-derived candidate.** `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The alternative `F2 + coordinate` is rejected because the hypernetwork package does not declare a single removed object and restoration map. A hypernetwork label or an output that changes predictor weights is not enough to establish a normalisation removal object and an affine restoration coordinate.

### 13.6 Example 6: identity/no-removal boundary, [81] Kim_2025_TAFAS

**Evidence facts.** TAFAS is a test-time adaptation framework with periodicity-aware scheduling and a gated calibration module. The source reports forecasting errors with and without the adaptation framework. Its contract row is explicitly retained as an identity/no-removal coordinate: no target-series structure is removed, and no corresponding restoration map is declared.

**Rule trace.**

- Family: F-1.3 directs coding of an instantiated mechanism, but the row's declared coordinate is the identity/no-removal anchor. F-3.3 permits that anchor in the normalisation/adaptation lineage. F-4 is not selected because the row supplies a contract anchor, not a decomposition. Candidate Family: `F2`.
- Axis 1: Rule 6.1 gives `none` for the identity/no-removal coordinate.
- Axis 2: Rule 7.1 gives `none`.
- Axis 3: Rule 8.1 gives `identity`.
- Grade: the last paragraph of Section 9 and Rule 9.1 give `-`; identity is not an exact inverse grade.
- Layer: the with/without-TAFAS comparison is an adaptation-on/adaptation-off design comparison. Section 10.1, condition 1, requires a removal/restoration or identity-versus-removal contrast for this boundary row. That contrast is not present. The source instead encodes an applicability condition through test-time adaptation, so Rule 10.3 gives `L3`.

**Rule-derived candidate.** `F2 / none / none / identity / - / L3`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The historical layer conflict is resolved in favour of L3; the identity coordinate does not create an L1 removal contrast. The correct lesson is that `identity` is a substantive coordinate: it must not be replaced by `n/a` or `--`, and an adaptation-effect table must not be mistaken for the L1 gate.

### 13.7 Example 7: L1 versus method-row `--`, [66] Yang_2024_EMDLeakage

**Evidence facts.** The source studies information leakage in EMD-based forecasting. It compares ordinary CEEMDAN and leakage-aware decomposition protocols with a common downstream forecasting model and reports prediction metrics. The paper also contains method-comparison rows that are not source-level evidence-layer assignments.

**Rule trace.**

- Family: F-1.2 applies: the central contribution is leakage analysis and evaluation of decomposition protocols. Candidate Family: `F4`.
- Axes: Section 11.1 applies because the row is F4 and the evaluated handling package does not have a single restoration coordinate. Axis literals are `n/a (evidence)` on all three axes.
- Grade: Rule 9.1 gives `-`.
- Layer: Section 10.1 condition 1 is met by the controlled leakage-safe protocol comparison; condition 2 is met by the common task and downstream model; condition 3 is met by the reported RMSE/MAPE comparisons and baselines; condition 4 is met because the changed factor is the decomposition protocol; and condition 5 limits the claim to the evaluated forecasting task. Candidate Layer: `L1`.

**Rule-derived candidate.** `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The apparent contradiction with a method row showing `--` is resolved by Section 10.5: the method row describes the method's role in a comparison table, whereas the Table A1 row describes the source-level evidence contribution. The source-level L1 does not mean that every EMD application has a benefit; it means that this source supplies a controlled leakage-protocol measurement.

### 13.8 Example 8: task scope, [91] Chen_2024_SSMDetrend

**Evidence facts.** The source proposes a selective state-space model with multi-stage detrending for robust time-series anomaly detection. It reports anomaly-detection experiments against baselines and includes a controlled detrending ablation. The source does not report a forecasting-benefit experiment of the same kind.

**Rule trace.**

- Family: F-1.2 applies because the central contribution is an evidence/evaluation role for detrending under a non-stationarity-handling claim. Candidate Family: `F4`.
- Axes: Section 11.1 applies because the F4 role has no single restoration coordinate. All three axes are `n/a (evidence)`.
- Grade: Rule 9.1 gives `-`.
- Layer: the anomaly-detection comparison satisfies the direct-treatment, matched-task and reported-result conditions of Section 10.1 for that task, so L1 is available **for anomaly detection**. Section 10.1 condition 5 does not permit transferring that result to forecasting. Candidate Layer: `L1 (anomaly-detection scope)`.

**Rule-derived candidate.** `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1`, with the scope annotation `anomaly detection`.

**Final v2 status.** The candidate agrees with Table A1 and `frozen_assignment_v2.csv`. Disposition: `v2_hold; closed`. The L1 label is restricted to the evaluated anomaly-detection task. If a later synthesis cites this row for forecasting benefit, the correct result is not another L1 label; it is a scope violation and the citation must be rejected.

### 13.9 Example 9: spectral-phase outlier, [34] Ali_2019_ICEEMDANWave

**Evidence facts.** The available metadata and abstract describe ICEEMDAN applied to significant-wave-height data, followed by an ELM model. The visible record identifies IMFs or decomposition components, but does not expose complex spectral coefficients, phase manipulation, or a phase-bearing frequency decomposition.

**Rule trace.**

- Family: F-1 identifies a decomposition-plus-prediction method. F-2.1 is satisfied by the explicit ICEEMDAN decomposition; F-2.2 is satisfied when the components are consumed by the ELM; no joint optimisation is reported; and the components enter the forecasting task. Candidate Family: `F1`.
- Axis 1: the units are ICEEMDAN components, so Rule 6.3 gives `component-level`.
- Axis 2: Rule 7.3 requires an explicit complex or phase-bearing spectral object. None is visible. Rule 7.4 therefore gives `trend-seasonal`. The word `wave` in the application domain is not evidence of a spectral-phase operation.
- Axis 3: the components are combined in the reconstruction path, so Rule 8.2 gives `component-recombination`.
- Grade: component reconstruction is not an exact analytic inverse, so Rule 9.4 gives `III`.
- Layer: the retained description reports an application comparison but does not establish a controlled removal/restoration contrast; Rule 10.4 gives `--`.

**Rule-derived candidate.** `F1 / component-level / trend-seasonal / component-recombination / III / --`.

**Final v2 status.** Table A1 and `frozen_assignment_v2.csv` print `F1 / component-level / trend-seasonal / component-recombination / III / --`. Disposition: `v2_change (Axis 2 spectral-phase -> trend-seasonal); closed`. The manual does not infer phase from the ICEEMDAN name, the wave application domain, or the fact that IMFs have different frequency content.

## 14. Boundary-case master list

The six boundary cases were closed at v2 on 2026-11-27. This is the operative boundary set; Table A1 and `frozen_assignment_v2.csv` agree with every final coordinate below.

| Ref | Citation key | Final v2 coordinate | Rule applied | Decision |
|---:|---|---|---|---|
| [34] | `Ali_2019_ICEEMDANWave` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | Axis 2: `spectral-phase` requires an explicit complex or phase-bearing spectral object; IMFs alone fail the test (Section 7.3). | Changed Axis 2; closed. |
| [38] | `Sulaiman_2022_ResidentialEMD` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External EMD before separate component prediction and integration (F-2). | Changed Family F3 -> F1; closed. |
| [40] | `Yang_2019_EMDELMWind` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External EMD consumed by a separately described predictor (F-2). | Held; closed. |
| [48] | `Huang_2022_MEMDPeakLoad` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External MEMD before a separately described SVR; no joint optimisation (F-2). | Held; closed. |
| [50] | `Li_2023_HeatLoadMEMD` | `F1 / component-level / trend-seasonal / component-recombination / III / --` | External MEMD before forecasting and component reconstruction (F-2). | Changed Family F3 -> F1; closed. |
| [75] | `Duan_2023_HypernetDistShift` | `F4 / n/a (evidence) / n/a (evidence) / n/a (evidence) / - / L1` | Evidence role without one removed object and restoration map (F-1.2, 11.1); matched HTSF-versus-base forecasting comparison (10.1). | Held; closed. |

The closed outcomes are therefore: `[38]` and `[50]` move from F3 to F1; `[40]` and `[48]` remain F1 for the same external-decomposition reason; `[34]` moves from `spectral-phase` to `trend-seasonal`; and `[75]` remains F4 with the evidence-marker triple and L1. The alternative `F2 + coordinate` coding for `[75]` is rejected. No boundary row is pending.

## 15. Adjudication target set

The machine-readable target inventory is `corpus_audit/coding_adjudication_targets.csv`. It contains one row for each unique target and exactly one `adjudication_status` column. All 37 unique targets have status `closed`. The union contains the 32 historical conflict rows, the six boundary rows and the 11 L1 rows; overlap is retained through flags, not duplicate rows.

### 15.1 The 32 conflict rows

The conflict set is exactly:

```text
[19] [22] [27] [81] [63] [29] [67] [82] [68] [69] [66] [87] [97]
[3] [95] [103] [91] [88] [93] [94] [90] [101] [89] [99] [98] [100]
[96] [83] [92] [75] [71] [6]
```

There are 25 Family conflicts and seven Layer conflicts:

- **Family conflicts (25):** `[82]`, `[68]`, `[69]`, `[66]`, `[87]`, `[97]`, `[3]`, `[95]`, `[103]`, `[91]`, `[88]`, `[93]`, `[94]`, `[90]`, `[101]`, `[89]`, `[99]`, `[98]`, `[100]`, `[96]`, `[83]`, `[92]`, `[75]`, `[71]`, `[6]`. All 25 are historical vocabulary normalisations: 23 are `F4' -> F4` and two are `F2+F4' -> F2+F4`. They are not substantive mechanism changes.
- **Layer conflicts (7):** `[19]`, `[22]`, `[27]`, `[81]`, `[63]`, `[29]`, `[67]`. Six have frozen L3 and no historical layer value; one has frozen L1 and no historical layer value. The v2 decision retains the frozen Layer in all seven cases.

The row-level decision for every conflict is recorded in `corpus_audit/adjudication_table.csv`. Historical aliases are normalised before comparison and never create new Family literals.

### 15.2 The six boundary rows

The boundary set is exactly:

```text
[34] Ali_2019_ICEEMDANWave
[38] Sulaiman_2022_ResidentialEMD
[40] Yang_2019_EMDELMWind
[48] Huang_2022_MEMDPeakLoad
[50] Li_2023_HeatLoadMEMD
[75] Duan_2023_HypernetDistShift
```

Their final coordinates and decisions are listed in Section 14. `[75]` is simultaneously a conflict target, a boundary target and an L1 target, but occurs once in the unique target inventory.

### 15.3 The 11 v2.0 L1 adjudication rows

The historical v2.0 L1 audit set is exactly the following 11 rows, in the requested reference order:

| Ref | Citation key | Final Family | Final Layer | L1 scope |
|---:|---|---|---|---|
| [82] | `Zeng_2023_TransformersEffective` | `F4` | `L1` | controlled comparison of the stationarity treatment |
| [68] | `Li_2026_OverStationBus` | `F4` | `L1` | controlled comparison of the stationarity treatment |
| [69] | `Walczewski_2024_StationarSolar` | `F4` | `L1` | controlled comparison of the stationarity treatment |
| [66] | `Yang_2024_EMDLeakage` | `F4` | `L1` | controlled leakage-safe protocol versus comparator |
| [103] | `Li_2026_AffineMapping` | `F4` | `L1` | controlled mapping/restoration comparison |
| [91] | `Chen_2024_SSMDetrend` | `F4` | `L1` | anomaly-detection task only |
| [83] | `Ahmed_2026_NormTSFM` | `F4` | `L1` | controlled normalisation comparison |
| [92] | `Cai_2023_MemDA` | `F2+F4` | `L1` | dual-role source-level comparison |
| [75] | `Duan_2023_HypernetDistShift` | `F4` | `L1` | HTSF versus corresponding base forecaster |
| [6] | `Malla_2026_StationarityTransformEval` | `F4` | `L1` | stationarity-transform evaluation protocol |
| [67] | `Kreuzer_2025_UnpackTrend` | `F3` | `L1` | controlled trend-removal comparison |

Every listed row satisfied the six-slot L1 gate in v2.0. In v2.1, `Malla_2026_StationarityTransformEval` is removed and `Chen_2024_SSMDetrend` is reclassified from L1 to L2, leaving nine retained L1 rows; this historical adjudication inventory remains unchanged as provenance.

### 15.4 Closed-target accounting

```text
Unique targets             37
Conflict targets           32  (25 Family aliases + 7 Layer holds)
Boundary targets            6
L1 targets                 11
Status                    closed for all 37
Field decisions           222  (37 targets x 6 fields)
```

The target CSV is a closure and provenance record, not an independent assignment table. The current labels are read from `frozen_assignment_v2_1.csv`.

## 16. Mechanical validation and frozen invariants

### 16.1 Executable decision checks

A validator applies the following checks without reading narrative prose. Failure of any check blocks release.

```text
family in {F1, F2, F3, F4, F5 (out-of-family), F2+F4}
axis1 in {component-level, global-instance, local-slice, frequency-band,
         none, n/a (evidence), n/a (out-of-family), n/a}
axis2 in {trend-seasonal, position-scale, spectral-phase, none,
         alignment (out-of-family), n/a (evidence), n/a}
axis3 in {component-recombination, affine, state-recursion,
         frequency-band-recomposition, distribution-parameter, identity,
         n/a (evidence), n/a (out-of-family), n/a}
grade in {I, II, III, -}
layer in {L1, L2, L3, L4, --}
```

The three non-applicability forms are mutually exclusive and triple-valued on the axes:

```text
if family == F4 and no single mechanism coordinate exists:
    axis1 == axis2 == axis3 == n/a (evidence)
    grade == -
    evidence_layer may still be L1, L2, L3, L4 or --

if family == F5 (out-of-family):
    axis1 == n/a (out-of-family)
    axis2 == alignment (out-of-family)
    axis3 == n/a (out-of-family)
    grade == -
    evidence_layer == -- unless a separate evidence rule independently applies

if family == F2+F4 and no single role-specific coordinate exists:
    axis1 == axis2 == axis3 == n/a
    grade == -

otherwise:
    no axis may use n/a, n/a (evidence), or n/a (out-of-family)
    grade != - unless no restoration coordinate applies to the evaluated method

if layer == --:
    the source satisfies none of L1, L2, L3 or L4
```

Single-axis marker combinations are invalid. A missing source, unavailable full text or failed search is never converted into a marker. During a new audit it is recorded as the audit-only state `UNDECIDABLE`; `UNDECIDABLE` and `pending_adjudication` are forbidden in every released v2 label.

Family, axes, Grade and Layer are independent fields. A Family change does not mechanically change Layer, and an L1 measurement does not imply a coordinate-bearing mechanism family.

### 16.2 Row and set invariants

The current v2.1 snapshot satisfies:

| Check | Required value |
|---|---:|
| Table A1 rows | 97 |
| `frozen_assignment_v2_1.csv` rows | 97 |
| Unique refs in v2.1 | 97 |
| Unique citation keys in v2.1 | 97 |
| Crosswalk exact alignments retained in v2.1 | 66 |
| Crosswalk conflicts retained in v2.1 | 31 |
| Closed v2.0 target rows | 37 |
| Unique refs in target CSV | 37 |
| Historical v2.0 conflict targets | 32 |
| Boundary targets | 6 |
| Historical v2.0 L1 targets | 11 |
| Adjudication table rows | 222 |
| Final `UNDECIDABLE` labels | 0 |
| Final `pending_adjudication` statuses | 0 |

The census is explicit rather than inferred:

```text
Family: F1=24, F2=23, F3=23, F4=22, F5=3, F2+F4=2

Axis 1: component-level=44, global-instance=15, local-slice=7,
        frequency-band=7, none=1, n/a (evidence)=19,
        n/a (out-of-family)=3, n/a=1

Axis 2: trend-seasonal=44, position-scale=22, spectral-phase=7,
        none=1, alignment (out-of-family)=3, n/a (evidence)=19, n/a=1

Axis 3: component-recombination=44, affine=13, state-recursion=7,
        frequency-band-recomposition=7, distribution-parameter=2,
        identity=1, n/a (evidence)=19, n/a (out-of-family)=3, n/a=1

Grade: I=8, II=7, III=58, -=24
Layer: L1=9, L2=5, L3=10, L4=7, --=66
```

`corpus_audit/frozen_assignment_v2_1.csv` is the sole count authority. Supplementary Table A1, the main-text counts and `corpus_audit/recount_diff.csv` must be generated from or checked against that file. A frozen label cannot be changed by editing a count, and a count cannot be changed by hand.

### 16.3 Cross-file integrity

For release, a validator checks:

1. Every v2.1 row is identified by a unique `(ref, citation_key)` pair.
2. The six frozen fields in Supplementary Table A1 equal `family_v2`, `axis1_v2`, `axis2_v2`, `axis3_v2`, `grade_v2` and `layer_v2` row by row.
3. `frozen_assignment_v1.csv` is mechanically derivable from the archived Table A1 in `corpus_audit/archive_v1_pre_v2/supplementary_A.tex`.
4. The target CSV has 37 unique rows and exactly one `adjudication_status` column, with every value equal to `closed`.
5. `adjudication_table.csv` has exactly six field rows per target and exactly 222 rows in total; each `final_v2` value equals the corresponding v2 field.
6. The historical v2.0 conflict set has 32 refs and the boundary and L1 sets have six and 11 refs respectively; all match Sections 15.1-15.3.
7. No released file contains `UNDECIDABLE` as a final label or `pending_adjudication` as a status.
8. All reported manuscript counts equal a fresh census of the v2.1 CSV.
9. `corpus_audit/corpus_crosswalk.csv` still has SHA-256 `7C4C6B087DD6198D3391AC4B9FCCDC53AEA7A751B4FE9E409F9C203C65BBF79B`.

### 16.4 Protected v1 archive and current artefacts

The pre-v2 files are preserved under `corpus_audit/archive_v1_pre_v2/`. Their SHA-256 values are:

| Archived v1 file | SHA-256 |
|---|---|
| `body.tex` | `3B903311E09D956059B92E4D596F98D20C390EDE10DBB0172BCC57656E067147` |
| `supplementary_A.tex` | `3948ADF2041B18EA368F7B24B3BA25D13F38A26C784E88E50429851CF59ECE9F` |
| `coding_manual.md` | `1BAE28B4C42809EA8A8F57E403E1212EEC2C59B8403D5F85F30431393D6AD80F` |

The current `body.tex` and `supplementary_A.tex` are intentionally synchronised to v2 and must not be compared with the v1 hashes above. The historical crosswalk is not rewritten: its hash is the protected invariant. Current PDF, LaTeX and CSV hashes are recorded at release time in the audit record rather than substituted into the v1 archive table.

## 17. Change control and release limitations

Version 2.1 is frozen on 2026-11-30. The release state is:

- `frozen_assignment_v1.csv`: archived pre-v2 baseline, retained unchanged;
- `frozen_assignment_v2.csv`: archived v2.0 source, retained unchanged;
- `frozen_assignment_v2_1.csv`: current authority, 97 rows;
- `coding_adjudication_targets.csv`: 37 closed targets;
- `adjudication_table.csv`: 222 field decisions; and
- `corpus_audit/corpus_crosswalk.csv`: unchanged historical input.

Any later label change requires a new version, a new source location and rule trace, a row-level adjudication record, synchronisation of Table A1 and the manuscript counts, and a complete recount. It must never overwrite v1, v2.0 or v2.1 in place.

The following are prohibited in an ordinary edit:

- replacing a v2 value with a rule-derived candidate;
- changing a frozen label to make a count or narrative sentence agree;
- converting missing evidence into `n/a`, `-` or `--`;
- treating `F4'` or `F2+F4'` as a new Family;
- editing a count without regenerating it from v2;
- treating the target CSV as an assignment authority; and
- reporting an audit-only state as a final label.

The corpus remains **single-coded**. Round 1 compared the existing blind single-coder record with v1. Round 2 is a deterministic replay of the revised manual against adjudicated v2, not an independent second-human coding study. Its kappa values measure rule-replay consistency only. Independent human inter-coder reliability remains a release limitation and must not be claimed as completed.


## 14. Final integrated corpus (version 2.1-ext-final)

The final manuscript uses one integrated mechanism corpus: the frozen 97-source core, 25 verified Chinese-language extension sources, and four adjacent positioning papers cited but not mechanism-coded. The machine-readable final assignment is `data/frozen_assignment_v2_1_revised.csv`; the display numbers in it are generated from the final BBL via `data/citation_key_number_crosswalk.csv`.

The extension rows use the same controlled vocabulary and mechanism-coordinate rules as the core. Twenty-five extension entries are retained: 19 are F1 component-level / trend-seasonal / component-recombination / Grade III / L2; six are F2 with the coordinates listed below, one of which is L1. The final integrated totals are 122 rows, 99 mechanism coordinates, and evidence layers L1=14, L2=25, L3=10, L4=7, not applicable=66.

| Citation key | Family | Axis 1 | Axis 2 | Axis 3 | Grade | Layer |
|---|---|---|---|---|---|---|
| `ZHEXT01Zhou2025` | F2 | global-instance | position-scale | affine | III | L2 |
| `ZHEXT02Geng2026` | F2 | global-instance | position-scale | affine | III | L2 |
| `ZHEXT03Li2025` | F2 | global-instance | position-scale | affine | III | L2 |
| `ZHEXT07Feng2025` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT08Liu2025` | F2 | global-instance | position-scale | affine | II | L2 |
| `ZHEXT11Chen2024` | F2 | global-instance | position-scale | affine | II | L2 |
| `ZHEXT17Zhen2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT18Wang2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT19Wu2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT22Zhang2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT25Wang2022` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT28Xu2020` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT29Wang2021` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT30Zhao2020` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT31Wang2019` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT32Zhang2019` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT34Cao2018` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT36Xu2018` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT37Wang2018` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT38Kang2018` | F2 | global-instance | trend-seasonal | state-recursion | I | L1 |
| `ZHEXT41Zhang2017` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT42Wang2016` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT46Li2015` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |
| `ZHEXT48Su2016` | F1 | component-level | trend-seasonal | component-recombination | III | L1 |
| `ZHEXT50Zhang2015` | F1 | component-level | trend-seasonal | component-recombination | III | L2 |

Reference numbers are display values regenerated from the final BBL. The stable primary identifier remains the citation key.
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5
