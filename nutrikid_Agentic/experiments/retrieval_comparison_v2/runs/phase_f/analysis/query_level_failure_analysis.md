# Query-level retrieval quality

All 272 executions succeeded and each returned ten distinct canonical sources. A miss below means zero frozen relevant sources within the specified cutoff. A question with a hit can still have incomplete recall.

| Method | No hit through rank 5 | No hit through rank 10 |
|---|---|---|
| Dense | 4 | 3 |
| BM25 | 14 | 13 |
| Hybrid | 5 | 3 |
| Hybrid + reranking | 2 | 1 |

## Cases to inspect

- **V2_NEW_041, distinguishing EAR from RDA.** Every method missed both annotated definition passages in the top ten. Dense first returned one at canonical rank 23, BM25 at 16, hybrid at 21 and hybrid + reranking at 16. The highest-ranked reranked source was a protein table containing both abbreviations and age-specific values. The two gold passages explain the distributions underlying the two terms. The miss reflects the ordering of definition versus table evidence. One gold source was already present in the hybrid pool.
- **V2_NEW_037, covering food before eating.** Reranking moved the first annotated source to rank 6 from outside hybrid?s top ten. The first reranked source concerned patient feeding; the passage at rank 6 described protection from flies and insects. The top-5 miss and top-10 hit are from the same ranking.
- **EVAL_028, dietary iron in diagnosed anemia.** Hybrid had no gold source through rank 5 and three through rank 10. Reranking placed gold at ranks 1, 2, 3, 4, 6, 7 and 8. With eleven relevant sources the ceilings are 5/11 and 10/11. Reranked Recall@10 was 7/11.
- **EVAL_016, reduced appetite in a two-year-old.** The two gold sources moved from ranks 1 and 2 to 1 and 7. The first-hit metric stayed perfect, but Recall@5 and AP@5 each fell from 1.0 to 0.5. **EVAL_013** and **V2_NEW_022** each moved their first gold hit from rank 1 to rank 2.

## All misses

**Dense**

- Top 5 ? EVAL_013, V2_NEW_037, V2_NEW_041, V2_NEW_053.
- Top 10 ? EVAL_013, V2_NEW_041, V2_NEW_053.

**BM25**

- Top 5 ? EVAL_010, EVAL_016, EVAL_048, V2_NEW_001, V2_NEW_004, V2_NEW_006, V2_NEW_017, V2_NEW_020, V2_NEW_023, V2_NEW_036, V2_NEW_037, V2_NEW_039, V2_NEW_041, V2_NEW_052.
- Top 10 ? EVAL_016, EVAL_048, V2_NEW_001, V2_NEW_004, V2_NEW_006, V2_NEW_017, V2_NEW_020, V2_NEW_023, V2_NEW_036, V2_NEW_037, V2_NEW_039, V2_NEW_041, V2_NEW_052.

**Hybrid**

- Top 5 ? EVAL_028, V2_NEW_036, V2_NEW_037, V2_NEW_041, V2_NEW_053.
- Top 10 ? V2_NEW_037, V2_NEW_041, V2_NEW_053.

**Hybrid + reranking**

- Top 5 ? V2_NEW_037, V2_NEW_041.
- Top 10 ? V2_NEW_041.

## Effect on individual questions

A query improved if at least one of the five metrics rose and none fell. Worsened uses the reverse rule. Mixed means at least one metric moved in each direction. Unchanged refers to the five scores; the underlying rankings can still differ.

**Improved (23)** ? EVAL_001, EVAL_003, EVAL_004, EVAL_028, EVAL_029, EVAL_048, V2_NEW_001, V2_NEW_003, V2_NEW_004, V2_NEW_005, V2_NEW_007, V2_NEW_008, V2_NEW_009, V2_NEW_017, V2_NEW_020, V2_NEW_021, V2_NEW_023, V2_NEW_036, V2_NEW_037, V2_NEW_039, V2_NEW_052, V2_NEW_053, V2_NEW_054.

**Worsened (5)** ? EVAL_006, EVAL_007, EVAL_013, EVAL_016, V2_NEW_022.

**Mixed (3)** ? EVAL_010, EVAL_030, V2_NEW_018.

**Unchanged (37)** ? EVAL_005, EVAL_008, EVAL_009, EVAL_011, EVAL_012, EVAL_015, EVAL_017, EVAL_027, EVAL_031, EVAL_035, EVAL_037, EVAL_038, EVAL_039, EVAL_040, EVAL_041, EVAL_042, EVAL_043, V2_NEW_002, V2_NEW_006, V2_NEW_011, V2_NEW_014, V2_NEW_015, V2_NEW_016, V2_NEW_025, V2_NEW_026, V2_NEW_027, V2_NEW_028, V2_NEW_030, V2_NEW_031, V2_NEW_033, V2_NEW_034, V2_NEW_035, V2_NEW_041, V2_NEW_044, V2_NEW_045, V2_NEW_055, V2_NEW_056.

The [miss table](no_hit_queries.csv) contains exact questions, all gold IDs and the first observed relevant rank in the unique candidate pool. The [paired change table](reranking_query_deltas.csv) gives the before/after hit positions and each metric change for all 68 questions. The full [ranking trace](../ranking_traces.jsonl) preserves every child and score.
