# Static validation

All 79 active records passed the structural and evidence-consistency checks below. Checks read the serialized JSON, CSV, qrels, evidence ledger and partition files. Diagnostic records passed structural checks and remain ineligible for primary retrieval. Candidate.1 input files matched their recorded hashes.

| Check | Result |
|---|---|
| Original review reconciliation | 80 unique input IDs, one case adjudication each, 79 active and one archived verbatim |
| Master catalog and CSV | All columns compared, every nested value parsed, original-case links and historical-30 flags preserved |
| Qrels | Exactly 68 primary cases, one binary judgment per distinct canonical source ID, no supporting or diagnostic records |
| Evidence | 370 source-ledger rows, 283 fact-to-source links. Every direct span and provenance record resolves against the pinned Git bytes |
| Reference and facts | All answers nonempty. All retained facts have identified direct witnesses. Case-level reference assessment and correction decisions use the supplied semantic review and targeted rereading |
| Source roles | Direct, supporting and examined-insufficient sets disjoint. Groups and minimum covers reconstructed from the fact witnesses |
| Partitions | Generation is a subset of retrieval. No generation member appears on the clinical queue. Diagnostic IDs have no primary qrels |
| Population and exposure | Age bounds ordered and within 0–120 months. All cases carry cohort, original benchmark status, pending QLoRA status and pending user approval |
| Wording and family overlap | Zero exact normalized duplicates. 1 similar word pairs flagged. Related information needs are listed in exposure_and_overlap_report.md |
| Clinical claims | 35 active holds, zero qualified sign-offs |
| Replacement trace | Full original probiotic record archived. CAND_022 assessed and deferred without allocating a new ID |

## Fact reconciliation

Candidate.1 had 211 required facts. Removed or retired 5, added 8, leaving 214. Among stable fact IDs, 14 changed wording or exact evidence. Clinical-flag-only changes are logged separately through the old and revised fact objects.

- Removed or retired — EVAL_003_F02, V2_NEW_012_F01, V2_NEW_012_F02, V2_NEW_012_F03, V2_NEW_052_F02.
- Introduced — V2_NEW_007_F05, V2_NEW_007_F06, V2_NEW_017_F04, V2_NEW_018_F03, V2_NEW_021_F07, V2_NEW_028_F04, V2_NEW_038_F02, V2_NEW_053_F03.
- Revised wording or witnesses on retained IDs — EVAL_003_F01, EVAL_004_F03, EVAL_007_F02, EVAL_018_F01, EVAL_018_F02, EVAL_030_F03, V2_NEW_018_F01, V2_NEW_021_F06, V2_NEW_028_F03, V2_NEW_031_F01, V2_NEW_032_F01, V2_NEW_032_F02, V2_NEW_040_F02, V2_NEW_052_F01.

| Antigravity case verdict | Cases | Original required facts | Original clinical-flagged facts |
|---|---:|---:|---:|
| RETAIN | 34 | 80 | 0 |
| QUALIFIED_REVIEW_REQUIRED | 14 | 38 | 32 |
| RETAIN_WITH_CORRECTION | 12 | 34 | 0 |
| AUTHORITATIVE_SOURCE_CHECKED | 19 | 56 | 56 |
| REPLACE | 1 | 3 | 0 |

Section E of the review mixes textual support, omitted topics, case-level professional holds and public evidence. Its provisional 114/111 arithmetic cannot be reproduced as a disjoint fact classification. The table above uses membership in Section B and the original fact flags. The corrected catalog contains 102 facts in cases with clinical holds and 112 in other cases. Flagging every fact in a held case conservatively quarantines the reference as a unit. It does not imply that each constituent claim is erroneous. EVAL_004_F03 changed a rate assertion to an amount assertion. EVAL_007_F02 already had three narrower citations. V2_NEW_028's old examples were textually supported; the proposed addition was a case-level scope judgment.

## Limits

Passing these checks establishes internal consistency and exact quotation. Exhaustive relevance, medical validity, model behavior and absence of semantic leakage require other evidence. Source-specific clinical issues, including competing values that resolve to valid IDs, remain visible in clinical_review_pending.json. No retrieval, generation or judging was run.
