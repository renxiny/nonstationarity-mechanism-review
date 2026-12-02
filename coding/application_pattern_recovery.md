# Application-pattern recovery note

## Decision

The frozen 98-row assignment in `ASOC_reframe/supplementary_A.tex` remains authoritative. No complete, trustworthy 98-row `application-pattern` variable was found in the repository, so this note does not reconstruct one by inference and Supplementary A does not acquire an application-pattern column.

The active manuscript therefore uses the five application patterns only as descriptive mechanisms of consumption. The historical evidence and its conflicts are retained in `corpus_audit/legacy_application_patterns.csv`.

## Search performed on 2026-11-25

Repository roots searched:

- `ASOC/`
- `ASOC_reframe/`
- `corpus_audit/`
- `data/`
- `deliverable/`
- `draft/`
- `manuscript/`
- `references/`
- `result/`
- `scripts/`

Text formats searched: `.csv`, `.tsv`, `.json`, `.md`, `.tex`, `.txt`, `.mjs`, and `.py`. The search used the case-insensitive expressions `application[-_ ]?pattern`, `P1--P5`, and `P1–P5`. It returned 250 matching lines across 93 files before this note was created.

An inventory of the repository found no `.xlsx`, `.xls`, or `.ods` file. The only archive found was `elsarticle.zip`, which is a LaTeX class archive and not a corpus-coding source.

## Assignment-file inventory

The following assignment files each contain 98 rows and the same seven columns: `key`, `family`, `axis1_granularity`, `axis2_removed_content`, `axis3_restoration`, `reversibility_grade`, and `evidence_layer`.

- `references/all_families_assignment.csv`
- `deliverable/all_families_assignment.csv`
- `data/r21_fix7_pre/references_all_families_assignment.csv`
- `data/verify_pkg_20261118/all_families_assignment.csv`
- `data/verify_pkg_final/all_families_assignment.csv`

None contains an application-pattern field. The first two files are byte-identical; the last two are byte-identical to each other. Their family and evidence-layer values also have the 32 conflicts already recorded in `corpus_audit/corpus_crosswalk.csv`.

## Historical sources found

| Source | Location | What it contains | Why it is not a 98-row authority |
|---|---|---|---|
| Historical manuscript body | `data/r21fix8_pre/manuscript_body.tex`, approximately lines 239--275 | Narrative for P1--P5 and a family-1 table | The table combines representative entries and a consolidated row; it does not assign every corpus entry |
| Historical chapter draft | `draft/ch03_decomposition.md`, approximately lines 29--59 | Representative P1--P5 table and an expanded family-1 table | Same consolidated row and conflicting representative labels |
| Historical PDF text | `data/r21fix8/main_text.txt`, approximately lines 1083--1177 | Extracted Section 3.2 and Table 4 text | Read-only PDF text; the table contains the same unexpanded consolidated entry |
| Historical table generator/prose | `scripts/s4_ch03c.mjs`, approximately lines 10--28 | Source text used to assemble the historical table | Preserves the conflict rather than resolving it |
| Earlier manuscript copies | `ASOC/fuzhu/body_gapA.tex`, `body_H.tex`, `body_preC.tex`, and related backups | Repeated historical descriptions of the five patterns | Copies do not add member-level values |
| Conflict register | `corpus_audit/legacy_application_patterns.csv` | 25 source-level evidence rows and four known member-level conflicts | It records evidence and conflicts, not a complete recovered variable |

## Known member-level conflicts

The following entries have incompatible historical descriptions:

- `Guo_2022_CEEMDANTCN`: P2 in one representative table, P2/P3 in an expanded or grouped row, and participation in the consolidated P1--P5 row.
- `Fang_2020_EEMDAgri`: P3 in expanded and script material, but participation in the consolidated P1--P5 row.
- `Ali_2020_CEEMDANRain`: P2/P3 in a grouped row, P3 in an expanded table, and participation in the consolidated P1--P5 row.
- `Li_2023_ParkingICEEMDAN`: P1 in one representative table, but participation in the consolidated P1--P5 row.

The consolidated row contains nine entries: `Bykahin_2019_ARIMAANNEMD`, `Yang_2019_EMDELMWind`, `Li_2023_ParkingICEEMDAN`, `Jin_2020_EMDGRUAgri`, `Liu_2019_EMDCement`, `Sulaiman_2022_ResidentialEMD`, `Fang_2020_EEMDAgri`, `Abdollahi_2020_CrudeOilDecomp`, and `Ding_2026_CarbonSelfDecomp`. The label P1--P5 does not identify which pattern belongs to each member. Split values must not be guessed from the algorithms or application domains.

## What a future recovery must do

Recovery requires a new full-text coding pass, not arithmetic over the historical tables. The minimum fields would be:

- `citation_key` and frozen `ref_no`;
- `application_pattern` using one controlled vocabulary;
- `secondary_pattern` where a paper truly implements more than one pattern;
- `evidence_quote_or_locator` identifying the method or experiment description;
- `coder`, `coding_date`, `decision`, and `adjudication_status`;
- `confidence` and a free-text note for ambiguous pipelines.

The coding vocabulary must distinguish at least: decompose--forecast--recompose; feature extraction through decomposed channels; structural prior in a hybrid statistical--learned model; multivariate decomposition with channel interaction; and domain-specific decomposition surrogate. Multi-label assignment must be explicit rather than expressed as a slash without member-level evidence.

## Current manuscript rule

Until such a coding pass is completed:

1. `supplementary_A.tex` remains the frozen eight-column table.
2. Application patterns remain descriptive; no prevalence count such as "x of 98 papers use P2" is permitted.
3. Historical representative labels may be cited only with their conflicts and provenance.
4. No missing pattern may be inferred from a method name, application domain, or algorithmic family.