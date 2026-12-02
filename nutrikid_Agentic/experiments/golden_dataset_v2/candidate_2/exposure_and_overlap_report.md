# Exposure and overlap

The source labels describe known prior use. Every fine-tuning overlap check remains pending. No row is a verified holdout. Candidate.1 and the supplied independent review identify historical evaluation, the historical 30, legacy questions, development checks and candidate testing. Record-level exposure evidence and original IDs remain in the catalog. Rewording an existing question preserves its historical cohort.

| Exposure | Catalog | Retrieval | Generation |
|---|---:|---:|---:|
| historical_regression | 35 | 29 | 15 |
| new_development_exposed | 13 | 12 | 9 |
| new_holdout_candidate | 31 | 27 | 20 |

Historical 30-case members in these three columns total 22, 20 and 9. Counts include revised descendants.

V2_NEW_015 moved to development-exposed because its antibody information need overlaps EVAL_030 and the formerly tested breastfeeding topic. Continuing feeding during diarrhea and identifying protective milk components remain distinct tasks. V2_NEW_006 and V2_NEW_033 retain thematic overlap annotations with previously tested iodine and malnutrition topics. CAND_022 overlaps legacy Q_GOAL_10. Its undeveloped wording would not qualify it as a holdout.

## Related cases to keep together across splits

- dietary_variety — EVAL_001, V2_NEW_053
- dietary_protein — EVAL_003, V2_NEW_007
- dietary_iron_availability — EVAL_006, EVAL_007, EVAL_028
- exclusive_breastfeeding_transition — EVAL_010, V2_NEW_018
- complementary_feeding_amount_frequency — EVAL_011, EVAL_012, V2_NEW_023
- human_milk_and_infection — EVAL_030, V2_NEW_015
- child_age_band_nutrient_tables — EVAL_045, EVAL_046

## Wording screen

Compared all 3081 pairs after case folding and punctuation removal. Exact duplicates total zero. The screen flagged 1 pairs at token Jaccard ≥0.55 or character sequence ratio ≥0.72.

- EVAL_045 / EVAL_046 — token 0.81, sequence 0.861

Similar wording can identify different age bands, nutrients or operations. The family review also covers cases below the thresholds. Frequency at two ages and amount progression, for example, can be separate questions and still belong to one family. These checks do not certify semantic independence from the unavailable 400 training examples. Compare those examples by normalized question, information need, answer and evidence family before reporting held-out generation performance. Deterministic retrieval can proceed after its own freeze decision.
