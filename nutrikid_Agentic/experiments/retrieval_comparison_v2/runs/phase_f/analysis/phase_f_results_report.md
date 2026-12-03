# NutriBite Phase F ? Comparative retrieval results

**Hybrid + reranking had the highest measured macro-average on all five metrics across 68 paired questions.** Its first canonical result was relevant for 60 questions, compared with 53 for dense, 46 for hybrid and 39 for BM25. All 272 planned executions succeeded on the first attempt. Each contributed five scores and a complete top ten. Wall time was **81.944 seconds** on the validated local CPU environment.

## Overall comparison

| Retrieval method | Recall@5 | Recall@10 | MRR@5 | MRR@10 | MAP@5 |
|---|---|---|---|---|---|
| Dense | 0.8193 | 0.8551 | 0.8505 | 0.8523 | 0.7372 |
| BM25 | 0.6848 | 0.7031 | 0.6652 | 0.6676 | 0.5753 |
| Hybrid | 0.8232 | 0.8644 | 0.7843 | 0.7889 | 0.7019 |
| Hybrid + reranking | 0.8425 | 0.8978 | 0.9184 | 0.9208 | 0.7965 |

Values are rounded to four decimals here. [Full-precision method averages](../comparison.csv) and [all individual values](../per_query_metrics.csv) are available in the run directory.

## Absolute changes on the metric scale

| Method minus baseline | Recall@5 | Recall@10 | MRR@5 | MRR@10 | MAP@5 |
|---|---|---|---|---|---|
| Hybrid ? Dense | +0.0038 | +0.0093 | -0.0662 | -0.0635 | -0.0353 |
| Hybrid ? BM25 | +0.1384 | +0.1614 | +0.1191 | +0.1212 | +0.1267 |
| Hybrid + reranking ? Hybrid | +0.0193 | +0.0334 | +0.1341 | +0.1320 | +0.0945 |

Hybrid fusion improved both recall cutoffs relative to dense, while lowering MRR and MAP. Relative to BM25, fusion improved every metric. Reranking the same fused pool improved all five aggregate means. The largest change relative to plain hybrid was MRR@5 (+0.1341).

| Reranking relative to hybrid | Queries higher | Equal | Lower |
|---|---:|---:|---:|
| Recall@5 | 6 | 57 | 5 |
| Recall@10 | 7 | 61 | 0 |
| MRR@5 | 20 | 45 | 3 |
| MRR@10 | 21 | 44 | 3 |
| MAP@5 | 21 | 39 | 8 |

Across metrics, 23 queries improved without any loss, five worsened without any gain, three had mixed changes and 37 were unchanged. No individual Recall@10 decreased, although five queries lost Recall@5. EVAL_030 illustrates both effects: its gold hits moved from ranks 1 and 2 to 1, 6, 8 and 9. [All paired changes](reranking_query_deltas.csv)

## Clinical-topic and nutrition categories

| Category | Queries | Method | Recall@5 | Recall@10 | MRR@5 | MRR@10 | MAP@5 |
|---|---|---|---|---|---|---|---|
| Age-Specific Feeding | 18 | Dense | 0.7616 | 0.7755 | 0.8750 | 0.8750 | 0.6801 |
| Age-Specific Feeding | 18 | BM25 | 0.6366 | 0.6852 | 0.6667 | 0.6759 | 0.5718 |
| Age-Specific Feeding | 18 | Hybrid | 0.8310 | 0.8588 | 0.8704 | 0.8704 | 0.7519 |
| Age-Specific Feeding | 18 | Hybrid + reranking | 0.8032 | 0.8796 | 0.8889 | 0.8889 | 0.7120 |
| Allergies & Intolerances | 6 | Dense | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Allergies & Intolerances | 6 | BM25 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Allergies & Intolerances | 6 | Hybrid | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Allergies & Intolerances | 6 | Hybrid + reranking | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Food Safety & Suitability | 11 | Dense | 0.9091 | 0.9545 | 0.7955 | 0.8068 | 0.7955 |
| Food Safety & Suitability | 11 | BM25 | 0.7273 | 0.7273 | 0.6364 | 0.6364 | 0.6364 |
| Food Safety & Suitability | 11 | Hybrid | 0.8182 | 0.9091 | 0.7727 | 0.7857 | 0.7803 |
| Food Safety & Suitability | 11 | Hybrid + reranking | 0.9091 | 0.9545 | 0.8364 | 0.8515 | 0.8364 |
| General Nutrition & Nutrients | 19 | Dense | 0.7667 | 0.8193 | 0.8070 | 0.8070 | 0.6465 |
| General Nutrition & Nutrients | 19 | BM25 | 0.6149 | 0.6342 | 0.5807 | 0.5807 | 0.4077 |
| General Nutrition & Nutrients | 19 | Hybrid | 0.7728 | 0.8272 | 0.7105 | 0.7105 | 0.5587 |
| General Nutrition & Nutrients | 19 | Hybrid + reranking | 0.8053 | 0.8640 | 0.9605 | 0.9605 | 0.7690 |
| Growth, Development & Reference Data | 6 | Dense | 0.8333 | 0.8333 | 0.8333 | 0.8333 | 0.8333 |
| Growth, Development & Reference Data | 6 | BM25 | 0.5000 | 0.5000 | 0.3667 | 0.3667 | 0.3667 |
| Growth, Development & Reference Data | 6 | Hybrid | 0.8333 | 0.8333 | 0.5278 | 0.5278 | 0.5278 |
| Growth, Development & Reference Data | 6 | Hybrid + reranking | 0.8333 | 0.8333 | 0.8333 | 0.8333 | 0.8333 |
| Pediatric Conditions | 8 | Dense | 0.8049 | 0.8902 | 0.8750 | 0.8750 | 0.7320 |
| Pediatric Conditions | 8 | BM25 | 0.8030 | 0.8030 | 0.8750 | 0.8750 | 0.7348 |
| Pediatric Conditions | 8 | Hybrid | 0.7917 | 0.8258 | 0.8125 | 0.8333 | 0.7292 |
| Pediatric Conditions | 8 | Hybrid + reranking | 0.8163 | 0.9129 | 1.0000 | 1.0000 | 0.8163 |

All four methods scored 1.0000 on all five metrics for the six allergy questions. For general nutrition (19), reranking raised MAP@5 from 0.5587 to 0.7690. For age-specific feeding (18), reranking raised Recall@10 from 0.8588 to 0.8796 but lowered MAP@5 from 0.7519 to 0.7120. Plain hybrid had the highest MAP@5 in that category. Reranked Recall@10 was 0.9129 for pediatric conditions (8), 0.9545 for food safety (11, tied with dense) and 0.8333 for growth/reference (6, tied with dense and hybrid). Subgroup sizes are small and unequal.

## Annotation complexity

| Annotation complexity | Queries | Method | Recall@5 | Recall@10 | MRR@5 | MRR@10 | MAP@5 |
|---|---|---|---|---|---|---|---|
| easy | 17 | Dense | 0.9706 | 0.9706 | 0.8137 | 0.8137 | 0.7696 |
| easy | 17 | BM25 | 0.8676 | 0.8676 | 0.7647 | 0.7647 | 0.7463 |
| easy | 17 | Hybrid | 0.9265 | 0.9853 | 0.8529 | 0.8613 | 0.8431 |
| easy | 17 | Hybrid + reranking | 0.9706 | 0.9853 | 0.9235 | 0.9235 | 0.8868 |
| hard | 15 | Dense | 0.5254 | 0.6542 | 0.7667 | 0.7750 | 0.4732 |
| hard | 15 | BM25 | 0.3655 | 0.4372 | 0.5189 | 0.5300 | 0.2642 |
| hard | 15 | Hybrid | 0.5261 | 0.6354 | 0.6111 | 0.6222 | 0.3936 |
| hard | 15 | Hybrid + reranking | 0.5859 | 0.7646 | 0.8167 | 0.8278 | 0.5222 |
| moderate | 36 | Dense | 0.8704 | 0.8843 | 0.9028 | 0.9028 | 0.8319 |
| moderate | 36 | BM25 | 0.7315 | 0.7361 | 0.6792 | 0.6792 | 0.6241 |
| moderate | 36 | Hybrid | 0.8981 | 0.9028 | 0.8241 | 0.8241 | 0.7637 |
| moderate | 36 | Hybrid + reranking | 0.8889 | 0.9120 | 0.9583 | 0.9583 | 0.8681 |

Hard cases had the lowest Recall@10 for every method. Reranking increased hard-case Recall@10 from 0.6354 to 0.7646 and MAP@5 from 0.3936 to 0.5222 (15 questions). Easy-case Recall@10 stayed at 0.9853 (17 questions). For moderate cases (36), Recall@10 rose from 0.9028 to 0.9120 while Recall@5 fell from 0.8981 to 0.8889. These labels describe annotation complexity, including complementary evidence requirements.

## Misses and attainable recall

| Method | Zero gold hits in top 5 | Zero gold hits in top 10 |
|---|---|---|
| Dense | 4 | 3 |
| BM25 | 14 | 13 |
| Hybrid | 5 | 3 |
| Hybrid + reranking | 2 | 1 |

Reranked hybrid missed both cutoffs for V2_NEW_041 (EAR versus RDA); its first gold source was at canonical rank 16. V2_NEW_037 (keeping food covered) had its first gold hit at rank 6. Both were successful executions. The [query failure analysis](query_level_failure_analysis.md) identifies every no-hit case, distinguishes candidates outside the pool from candidates below the cutoff, and gives representative improvements and regressions.

| Query | Gold sources | Recall@5 ceiling | Recall@10 ceiling | Reranked Recall@5 | Reranked Recall@10 |
|---|---|---|---|---|---|
| EVAL_007 | 6 | 0.8333 | 1.0000 | 0.3333 | 0.6667 |
| EVAL_028 | 11 | 0.4545 | 0.9091 | 0.3636 | 0.6364 |
| EVAL_030 | 6 | 0.8333 | 1.0000 | 0.1667 | 0.6667 |
| V2_NEW_021 | 8 | 0.6250 | 1.0000 | 0.6250 | 1.0000 |

Four queries had more than five relevant sources. The denominator remains the entire frozen gold set. For EVAL_028 (11 sources), the largest possible Recall@5 is 5/11 and Recall@10 is 10/11. V2_NEW_021 reached its Recall@5 ceiling for every method and all eight sources were in the reranked top ten.

## Reproducibility and interpretation

The CPU run used BGE dense retrieval, historical BM25, child-level weighted hybrid fusion (0.7 dense) and the pinned MS MARCO cross-encoder. Each branch and the fused pool had depth 30. Reranking received the identical fused pool for each paired query. Source deduplication retained the first occurrence before applying cutoffs. No semantic cache, filtering or query rewriting was used.

Recall uses the full number of relevant canonical sources; MRR averages the first-hit reciprocal rank; MAP@5 averages precision-at-hit sums divided by the full gold count. All scores are descriptive macro-averages over this frozen corpus and its annotations. No statistical significance test was performed. Earlier benchmarks used different questions and child positions that could repeat a canonical source. Their score differences cannot isolate algorithmic improvement. Exposure, clinical verification and generation quality remain separate questions.

- [Grouped metric figure (PDF)](comparative_retrieval_metrics.pdf) ? [PNG](comparative_retrieval_metrics.png)
- [Category Recall@10 and MAP@5 figure (PDF)](category_retrieval_comparison.pdf) ? [PNG](category_retrieval_comparison.png)
- [Verification report](verification_report.md) ? [Run manifest](../manifest.json) ? [Execution summary](../execution_summary.json)
- [Raw rankings](../ranking_traces.jsonl) ? [Per-attempt checkpoints](../attempts/) ? [Software failure log](../failure_analysis.jsonl)
- [Analysis source](../../../phase_f_analysis.py) ? [Figure source](../../../phase_f_figures.py)
