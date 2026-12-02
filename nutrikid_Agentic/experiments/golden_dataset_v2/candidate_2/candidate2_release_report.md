# Golden Dataset V2 · 2.0-candidate.2

**Proposed for user inspection and freezing: 68 technical retrieval cases.** The separate generation candidate contains 44 cases. No experimental use has been approved. The retrieval set covers all six categories; the generation set currently has no pediatric-condition case. Clearing that gap requires an acceptable reference and documented review.

| Release accounting | Count |
|---|---:|
| Candidate.1 authorship | 80 |
| Active corrected catalog | 79 |
| Materially corrected among active cases | 42 |
| Materially unchanged among active cases | 37 |
| Retired / replacements constructed | 1 / 0 |
| Active diagnostics outside primary retrieval | 11 |
| Primary retrieval with generation on hold | 24 |
| Active clinical review queue | 35 |
| Independently documented public checks among the 19 reported | 19 |
| Additional conflict checks | 4 |
| Qualified sign-offs / final user approvals | 0 / 0 |

“Corrected” counts changes to wording, reference, claim text or spans, source judgments, question type, annotation complexity, cohort or split-family metadata. Every record receives separate release fields. A new release field or changed hold flag alone does not count as a content correction. The catalog contains 35 historical and 44 newly authored cases, retrieval 29 and 39, generation 15 and 29. All new authorship predates this correction release.

## Review reconciliation

| Antigravity case verdict | Cases | Original required facts | Original clinical-flagged facts |
|---|---:|---:|---:|
| RETAIN | 34 | 80 | 0 |
| QUALIFIED_REVIEW_REQUIRED | 14 | 38 | 32 |
| RETAIN_WITH_CORRECTION | 12 | 34 | 0 |
| AUTHORITATIVE_SOURCE_CHECKED | 19 | 56 | 56 |
| REPLACE | 1 | 3 | 0 |

The executive totals match all 80 Section B IDs exactly once. Section C covers the original 30 holds: 19 reported public checks and 11 remaining qualified reviews. Section B adds the three previously missed holds (EVAL_018, V2_NEW_032, V2_NEW_040); the probiotic retirement is separate. Section H includes changes for cases marked RETAIN, notably EVAL_007 and the question-type changes on V2_NEW_052/054. The source-issue section calls them eight defects but combines multiple cases per row. Its judgments were applied at the case/source level. Section F's 65 depends on clinical ratification; 79 after retirement would be 77 even if only the two conflicting numerical cases were isolated. Neither is an observed eligibility count. Its original 65-case category and type counts match that conditional selection, before reclassification. Its claimed three remaining numerical items would be two after all four listed reclassifications (six minus four). Section E's unfinished fact arithmetic was replaced with serialized record counts. V2_NEW_056's optional borderline mention does not override its actual RETAIN disposition.

Across 80 case-level recommendations, reconciliation decisions were {"accepted": 58, "modified": 18, "rejected": 4}. Specific recommendations are recorded separately ({"rejected": 23, "accepted": 34, "modified": 25}); field-diff rows must not be counted as independent votes. The attached review, candidate.1 hashes and the unchanged Git objects are identified in the manifest.

## Subset composition


| Category | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| Age-Specific Feeding | 20 | 18 | 10 |
| Allergies & Intolerances | 7 | 6 | 2 |
| Food Safety & Suitability | 13 | 11 | 9 |
| General Nutrition & Nutrients | 20 | 19 | 19 |
| Growth, Development & Reference Data | 9 | 6 | 4 |
| Pediatric Conditions | 10 | 8 | 0 |


| Question type | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| age_dependent | 12 | 10 | 1 |
| comparison_distinction | 8 | 8 | 6 |
| condition_dependent | 8 | 6 | 0 |
| direct_factual | 20 | 19 | 16 |
| explanatory | 19 | 16 | 14 |
| multi_source_synthesis | 7 | 7 | 6 |
| numerical_reference_table | 5 | 2 | 1 |


| Annotation complexity | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| easy | 20 | 17 | 15 |
| hard | 17 | 15 | 11 |
| moderate | 42 | 36 | 18 |


| Exposure | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| historical_regression | 35 | 29 | 15 |
| new_development_exposed | 13 | 12 | 9 |
| new_holdout_candidate | 31 | 27 | 20 |


| Relevant source count | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| 1 | 46 | 40 | 25 |
| 2 | 19 | 15 | 10 |
| 3 | 5 | 4 | 4 |
| 4 | 3 | 3 | 1 |
| 5 | 2 | 2 | 2 |
| 6 | 2 | 2 | 1 |
| 8 | 1 | 1 | 1 |
| 11 | 1 | 1 | 0 |


| Minimum source cover | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| 1 | 62 | 53 | 33 |
| 2 | 14 | 13 | 10 |
| 3 | 2 | 1 | 0 |
| 4 | 1 | 1 | 1 |

The relevant-source table counts direct canonical records per question. Minimum source cover counts the smallest combination covering every required fact. Hard annotation complexity requires more than one source even with an optimal cover. Moderate requires one source plus a comparison, number-table lookup, age/condition distinction or at least three independently scorable facts. The other single-source cases are easy. Empirical retrieval difficulty is unmeasured.

| Evidence | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| Required gold facts | 214 | 187 | 112 |
| Distinct directly relevant source IDs | 139 | 122 | 84 |
| Facts in clinically held cases | 102 | 75 | 0 |
| Original 30-case benchmark members | 22 | 20 | 9 |

## Decisions affecting interpretation

- Accepted corrections include fiber absorption wording, the fourth latch sign, protein-food witnesses, the extra amylase-rich flour witness, narrowed water evidence and the previously unrecorded breast-milk antibody pair. One of the two latch sources supports only the open mouth.
- V2_NEW_015 belongs with historical EVAL_030 for exposure. Colostrum-specific passages are supporting context for the general milk question. RAG_BF_10 and RAG_FULL_6 are both direct for the protective-factor component of EVAL_030.
- The hidden-hunger definition answers its question. Unattributed IQ and mortality figures stay out of the reference. Timing alone answers V2_NEW_027. EVAL_027 distinguishes digestive and immune mechanisms. Neither requires individualized treatment advice. V2_NEW_028 includes whey protein names and withholds clinically sensitive avoidance guidance. V2_NEW_033 asks for measurements only.
- The two storage passages give an interval and omit temperature. The revised diagnostic question makes this omission visible. The external room-temperature qualification stays in the verification register.
- Keep separately assessable hazards, preparation actions, electrolyte concentrations and developmental signs. Merge only genuinely linked propositions, such as the endpoints of one named interval. Historical custom fact recall counts the supplied items. Official RAGAS Context Recall can form its own claims from the reference.
- Retire V2_NEW_012 and preserve it verbatim. The CAND_022 source pair lacks a clear drink-versus-ingredient boundary and the information need was previously exposed. No replacement was authored.
- Standard Recall@5/10 and historical MAP@5 retain the full canonical gold denominator. MRR@5/10 uses the first relevant rank. EVAL_028 retains eleven distinct relevant IDs and a 5/11 Recall@5 ceiling. Equivalence remains available for diagnostics. No metric code changed.

## Clinical and scope decisions

All 19 originally reported public checks have independent public comparators. Agreement across those 19 is {"aligned": 10, "partial": 7, "discrepancy": 1, "approximate": 1}. Some use more precisely identifiable sources than the review's broad citation. The register describes the checked passage, population, evidence, exact source and limits for each. It also contains four additional checks of contested cases. No public document signs off an individual reference for this release. All 30 original professional-review requirements remain pending, alongside the three false negatives and two source-safety cautions (V2_NEW_028 and V2_NEW_031). Technical retrieval includes a case pending clinical review when its scoped source judgments are defensible.

### Diagnostics outside primary retrieval

- EVAL_002 — Pediatric age band for the general macronutrient shares is unestablished.
- EVAL_014 — Readiness physiology and the 4–6 month age cue risk conflicting interpretations of when feeding should begin.
- EVAL_018 — The sole source presents rice as the best first cereal without a comparative basis.
- EVAL_033 — The corpus allows a one-week recovery interval. The public counselling card specifies two weeks for children over six months.
- EVAL_045 — The indexed 1–3-year energy value is 1110 kcal/day. ICMR–NIN 2020 brief note, Table 1a, gives 1070. The 4–6 and 7–9 rows align. The origin of 1110 remains unresolved.
- EVAL_046 — The age-stratified protein table conflicts with the live 36.7 g/day generalization in RAG_INF_FULL_16.
- V2_NEW_029 — ESPGHAN 2024, Table 1 (doi:10.1002/jpn3.12280) addresses coeliac risk, not general readiness to start solids. Four completed months and WHO’s six-month start need explicit scope adjudication.
- V2_NEW_032 — The sole source asserts a 2% per-hour risk and reduced metabolic rate without adequate attribution.
- V2_NEW_038 — The two preparation records omit temperature; unconditional use of the time limit can mislead.
- V2_NEW_040 — The oxidation passage also attributes suppression of hunger to MSG. A returned full passage would contain this disputed claim.
- V2_NEW_043 — Unspecified growth chart makes appropriate curve direction ambiguous across indicators.

### Other clinical holds

- EVAL_010 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- EVAL_011 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- EVAL_012 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- EVAL_013 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- EVAL_015 — The hot-spice exclusion and exact texture in the reference are not established here.
- EVAL_028 — Confirm advice for children with diagnosed anemia.
- EVAL_029 — Better acceptance is not independently confirmed here. Qualified review for this clinical formulation.
- EVAL_030 — This passage does not establish all immune and digestibility claims.
- EVAL_031 — Prematurity-specific nutrition assumptions require sign-off.
- EVAL_035 — Disease-specific support cannot establish a blanket recommendation for viral fevers.
- EVAL_037 — Individual avoidance guidance requires review.
- EVAL_038 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- EVAL_039 — Cutting lengthwise alone is incomplete. A safety-sensitive reference should await qualified review.
- EVAL_048 — 2.5 inches equals 6.35 cm. Corpus uses 6.5 cm; this is an approximate estimate.
- V2_NEW_017 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- V2_NEW_018 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- V2_NEW_023 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- V2_NEW_027 — General timing patterns only; clinical confirmation required.
- V2_NEW_028 — Include the named whey proteins. Exclude ghee from the examples pending verification of residual protein and avoid prescriptive avoidance advice.
- V2_NEW_030 — Association is not a diagnostic test.
- V2_NEW_031 — The definition is answerable. The only source also gives unattributed IQ-loss and mortality figures. Review full-context safety before generation.
- V2_NEW_033 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- V2_NEW_044 — Public evidence supports the scoped claim; the previously required professional review has no documented sign-off.
- V2_NEW_055 — Verify infant introduction guidance; do not infer individual allergy risk.

## Before freezing

1. Inspect the retrieval manifest and its exact qrels, including the diagnostics boundary, case-specific equivalence and related exposure families. Approve or revise that subset independently of generation.
2. Accept or revise the generation boundary and category gap. Obtain qualified review for any held references proposed for promotion. Keep the frozen corpus fixed when resolving discrepant references.
3. Supply the 400 training examples for an answer- and family-level overlap check before held-out fine-tuned-generation claims. The missing examples do not block primary retrieval freezing.
4. Record user approval against the manifest checksum. No retrieval, Qwen, RAGAS or hallucination runs were performed.

## Release files

- [annotation_correction_ledger.csv](annotation_correction_ledger.csv)
- [candidate2_release_report.md](candidate2_release_report.md)
- [clinical_review_pending.json](clinical_review_pending.json)
- [dataset_manifest.json](dataset_manifest.json)
- [dataset_validation_report.md](dataset_validation_report.md)
- [evidence_equivalence_groups.json](evidence_equivalence_groups.json)
- [excluded_and_retired_cases.json](excluded_and_retired_cases.json)
- [exposure_and_overlap_report.md](exposure_and_overlap_report.md)
- [generation_benchmark_candidate.json](generation_benchmark_candidate.json)
- [golden_dataset_v2_candidate2.csv](golden_dataset_v2_candidate2.csv)
- [golden_dataset_v2_candidate2.json](golden_dataset_v2_candidate2.json)
- [guideline_verification_register.csv](guideline_verification_register.csv)
- [retrieval_benchmark_candidate.json](retrieval_benchmark_candidate.json)
- [retrieval_qrels.json](retrieval_qrels.json)
- [source_annotation_ledger.jsonl](source_annotation_ledger.jsonl)
