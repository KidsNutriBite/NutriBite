# Exposure and overlap

All 35 authored historical records belong to the historical regression cohort, including rewrites. The historical 30 flag refers to the original ID. The original 41 eligible cases had already been used in live retrieval validation according to the historical final dataset audit, section 16. Individual ID-alignment debugging used 002, 011, 022, 028, 042 and 045. The retrieval diagnostics also discuss maternal fever and infant illness (035 and 030). Phase 2D documents concept-level spot checks for milk labels, sesame, gluten timing, immediate/delayed reactions, lactose intolerance, ORS, nut avoidance, honey and choking. Prior exposure is recorded independently of whether those probes succeeded.

Compared question wording with the 100 historical legacy entries, including generated entries, and 150 stored queries from the separate service. That service contributed no source evidence. The machine comparison used case-folded alphanumerics with punctuation and spacing normalized and normalized SequenceMatcher ratios. Each record carries its nearest wording from each collection. There were 0 authored records with an exact match in either collection. Legacy and development flags additionally reflect human-readable semantic and answer overlap in the two inventories. A negative flag means no specific material match was established in these inputs. Collapsing all topical similarity into proven exposure would also be misleading.

| Exposure status | All authored | Candidate | Clinical hold |
|---|---:|---:|---:|
| historical_regression | 35 | 16 | 19 |
| new_development_exposed | 12 | 9 | 3 |
| new_holdout_candidate | 33 | 25 | 8 |

## Newly authored cases with known prior use or related evaluation material

| Case | Cohort | Evidence |
|---|---|---|
| V2_NEW_002 | new_development_exposed | Legacy fat function question |
| V2_NEW_005 | new_development_exposed | V2 omega-3 food-source query |
| V2_NEW_007 | new_development_exposed | V2 vegetarian protein and pulses queries |
| V2_NEW_018 | new_development_exposed | V2 exclusive breastfeeding query family |
| V2_NEW_021 | new_development_exposed | Legacy amylase-rich flour preparation and energy-density question |
| V2_NEW_026 | new_development_exposed | Phase 2D C5 and sesame retrieval spot check |
| V2_NEW_027 | new_development_exposed | Phase 2D C6 and immediate/delayed reaction spot check |
| V2_NEW_028 | new_development_exposed | Phase 2D C7 and hidden milk ingredient spot check |
| V2_NEW_029 | new_development_exposed | Phase 2D C8 and gluten window spot check |
| V2_NEW_039 | new_development_exposed | Retired infant egg suitability topic; different preparation focus |
| V2_NEW_052 | new_development_exposed | V2 first 1000 days question |
| V2_NEW_053 | new_development_exposed | Earlier balanced-diet and diversity question family |

The 400-example QLoRA file was unavailable. All QLoRA overlap statuses are pending. There are no verified held-out labels. Compare both sides of the training pairs and the underlying fact families when the file becomes available, including synonyms, different ages and translation variants. Reassign materially overlapping topics to development-exposed before freezing the split.

## Within-dataset overlap

| Case | Closest comparison | Wording similarity |
|---|---|---:|
| EVAL_045 | EVAL_046 | 0.861 |
| EVAL_012 | V2_NEW_038 | 0.587 |
| V2_NEW_006 | V2_NEW_007 | 0.587 |
| EVAL_011 | V2_NEW_055 | 0.583 |
| EVAL_011 | V2_NEW_023 | 0.582 |
| EVAL_011 | EVAL_012 | 0.552 |
| V2_NEW_035 | V2_NEW_036 | 0.548 |
| V2_NEW_023 | V2_NEW_055 | 0.545 |
| EVAL_008 | V2_NEW_035 | 0.544 |
| V2_NEW_036 | V2_NEW_040 | 0.543 |
| EVAL_014 | V2_NEW_017 | 0.541 |
| EVAL_001 | EVAL_007 | 0.539 |

Review 011/012 together as an age-frequency family and 006/007/028 as an iron-absorption family when splitting. Candidate 028 concerns milk-label terminology and replaces no historical ID; original EVAL_022 remains mixed-source. Candidate 023 concerns amount, whereas 011/012 concern frequency. EVAL_010 concerns starting solids, whereas new 018 concerns supplemental liquids. Food diversity (new 053) asks about the consequence of low variety, whereas EVAL_001 asks which groups to include. Treat these family links as split constraints. Scores above measure wording, not independence. No wording was tested against any retrieval system.

Sources: historical evaluation/legacy_dataset.py, docs/evaluation/final_evaluation_dataset_audit.md, docs/evaluation/rag_chunk_id_alignment_investigation.md, docs/evaluation/phase2d_replacement_cases.md, docs/doctor_review/2026-08-31_knowledge_base_implementation.md, reports/retrieval_diagnostics.md, and the separate monorepo ai-service-v2/evaluation/retrieval_dataset.json.
