# NutriBite technical retrieval benchmark freeze

2.0-retrieval-frozen.1 was frozen on 2026-12-02 (Asia/Calcutta). User-approved for deterministic comparative technical retrieval evaluation only.

## Integrity and scope

All 14 candidate.2 sibling files matched the approved manifest. Its SHA-256 is 18973d42164142ee31f6374bf6ec2bbe526041a125cf8af12175578373dcfcf2. Each of the 68 unique records matched the master JSON and CSV, including exact question text and every nested annotation. The qrels contain 135 positive binary judgments across 122 distinct canonical source IDs. All resolve against the pinned corpus. No discrepancies were found.

The 79-case catalog partitions into 68 primary and 11 diagnostic-only cases. The retired probiotic case V2_NEW_012 is absent. The 44 generation candidates are a subset of the 68. Their generation approval and freeze remain pending. 24 retrieval cases remain on the clinical review queue. QLoRA overlap is pending for all 68. Newly worded holdout candidates have no verified unseen status.

Case-level approval, eligibility and recommendation fields are preserved verbatim from candidate.2 for traceability. This release-level approval governs technical retrieval only. Generation remains pending approval and clinical references have no qualified sign-off.

## Historical inputs

Git revision a56c4197ceb192eddb8bbc37e2cd0611c34103c2. The verified FAISS header contains 781 entries at 384 dimensions. The metadata maps all 781 child records to 558 parents and 558 canonical source records.

| Historical path | SHA-256 |
|---|---|
| data/rag/rag_data.json | 63ea61232a2d940eb2365cbc9e3112869b5f64ce167dda40fe5b0e1d9bd0c92b |
| data/rag/metadata.pkl | 6bfab2f46e0e92955efd9344d68c425225d33370fda1c3e321c86b7a4d5cda28 |
| data/rag/faiss.index | 4bcf25811550c2ee2adb5beebe8ac0f446f3576cf93d710d388ed846cf028186 |
| data/rag/dataset_hash.txt | 7d51e4b3728850fcb04de91102ab3b97cbb149f708fc676f345350283cb601d2 |
| docs/evaluation/phase2c_gold_annotations.json | fdc322856f229f7c6fde9e3f3fcc11e7cf9e718346223446227ac59678d30ac9 |

## Evaluation protocol

- Dense BGE + FAISS
- BM25 lexical retrieval
- Hybrid retrieval without reranking
- Hybrid retrieval with cross-encoder reranking

Use candidate depth 30 for all four configurations and disable semantic caching. Resolve each ranked child to its frozen canonical source ID, retaining the first occurrence. Take one final top-10 canonical ranking and derive top-5 from its prefix. Record any short ranking.

Compute Recall@5, Recall@10, MRR@5, MRR@10 and MAP@5. Recall and historical AP@5 both divide by the full number of relevant canonical sources. Average per-query AP@5 for MAP@5. Preserve the per-fact equivalence groups for optional diagnostic analysis.

## Composition

| Category | Cases |
|---|---:|
| Age-Specific Feeding | 18 |
| Allergies & Intolerances | 6 |
| Food Safety & Suitability | 11 |
| General Nutrition & Nutrients | 19 |
| Growth, Development & Reference Data | 6 |
| Pediatric Conditions | 8 |

| Question type | Cases |
|---|---:|
| age_dependent | 10 |
| comparison_distinction | 8 |
| condition_dependent | 6 |
| direct_factual | 19 |
| explanatory | 16 |
| multi_source_synthesis | 7 |
| numerical_reference_table | 2 |

| Annotation complexity | Cases |
|---|---:|
| easy | 17 |
| hard | 15 |
| moderate | 36 |

| Exposure status | Cases |
|---|---:|
| historical_regression | 29 |
| new_development_exposed | 12 |
| new_holdout_candidate | 27 |

| Relevant source count | Cases |
|---|---:|
| 1 | 40 |
| 2 | 15 |
| 3 | 4 |
| 4 | 3 |
| 5 | 2 |
| 6 | 2 |
| 8 | 1 |
| 11 | 1 |

## Artifact verification

| Frozen data artifact | SHA-256 |
|---|---|
| retrieval_benchmark_frozen.json | a3f328ff7d451e56fc62dd1009e58e027c87d1f18fd08dfa734bd4c70a3cdc6d |
| retrieval_qrels_frozen.json | 6d5a3119aa060c23cc2ecaaf8bd456b993f3efa3f5c3eaba435985238598ff99 |
| retrieval_benchmark_frozen.csv | a575dc2b2e5c8dbbf3921e11eebc743b0f5da06a1fdefc40abf4f3c150a645cc |

The freeze manifest records the ordered case IDs, diagnostic exclusions, clinical holds, input hashes and checksums for all four sibling files. Verify the manifest against the SHA-256 delivered with the release. All five files are marked read-only. A revision requires a new directory.

The benchmark is ready for comparative retrieval evaluator implementation. No evaluation was run.
