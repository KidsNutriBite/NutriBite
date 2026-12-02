# Golden Dataset V2 construction record

Version 2.0-candidate.1 is an AI-assisted review release for general pediatric RAG at ages 0–10. The construction drew on the Codex 51-row topic inventory and the Antigravity evidence inventory, including 65 candidates and five explicit exclusions. The latter was recovered from the local Antigravity final report, session e5b116de-552d-4432-b693-be1ff088feda, final report step 322. The selection CSV maps both numbering systems. The reports suggested evidence; all authored claims were checked against the historical text, and unsupported extra clauses were dropped. The source revision is a56c4197ceb192eddb8bbc37e2cd0611c34103c2. Questions were authored without new inference experiments or testing their retrieval performance.

## Composition

80 authored review records comprise 35 historical and 45 new. Of these, 50 are provisional candidates and 30 are authored clinical holds. The provisional partition contains 16 historical and 34 new. Historical review left 14 original cases without an authored V2 evaluation record. Of authored historical records, 27 changed substantively under the declared rule (changed question, answer or direct source set); the remainder retain all three, with normalized fact-level evidence. A record can retain historical wording and still require clinical review. EVAL_031 has an explicitly narrowed preterm population. Each original annotation is preserved as a structured JSON cell in the historical CSV and pinned by its Git blob.

| Category | All authored | Candidate | Clinical hold |
|---|---:|---:|---:|
| Age-Specific Feeding | 20 | 11 | 9 |
| Allergies & Intolerances | 7 | 3 | 4 |
| Food Safety & Suitability | 13 | 10 | 3 |
| General Nutrition & Nutrients | 21 | 20 | 1 |
| Growth, Development & Reference Data | 9 | 4 | 5 |
| Pediatric Conditions | 10 | 2 | 8 |

| Question type | All authored | Candidate | Clinical hold |
|---|---:|---:|---:|
| age_dependent | 11 | 0 | 11 |
| comparison_distinction | 7 | 5 | 2 |
| condition_dependent | 8 | 1 | 7 |
| direct_factual | 18 | 16 | 2 |
| explanatory | 19 | 17 | 2 |
| multi_source_synthesis | 8 | 7 | 1 |
| numerical_reference_table | 9 | 4 | 5 |

| Difficulty | All authored | Candidate | Clinical hold |
|---|---:|---:|---:|
| easy | 18 | 16 | 2 |
| hard | 17 | 13 | 4 |
| moderate | 45 | 21 | 24 |

Category and primary-type targets were flexible. We retained direct source coverage for questions with few answer-bearing passages and held condition-specific, allergy, growth and numerical cases with unresolved clinical implications. We declined adolescent energy tables, adult intake targets, specialist rehydration/diagnosis, duplicated information needs and bundles of unrelated facts. General explanations are easier to ground here than independently verified pediatric prescriptions. The provisional distribution consequently differs from the target, especially for conditions. No approved 80-case experimental dataset exists.

## Evidence and review rules

The JSON uses the historical cases envelope. Primary relevant_chunk_ids are case-sensitive canonical source-record IDs. Direct sources support at least one required fact. Partial or contextual records and examined inappropriate records are kept separately; no metric was altered. Exact spans use zero-based Unicode character offsets with an exclusive end in the raw text. The ledger retains source metadata and original upstream attribution where present. Null upstream attribution denotes internal-only provenance. The equivalence file groups sources by the particular fact they can establish. Equivalence on one fact does not imply identical passages. The minimum complementary-source count is computed by set cover over direct fact support; one witness cover is provided. Multiple alternative covers may exist.

Primary type tracks what the question asks. Synthesis requires at least two indispensable source groups across the full answer. Other types may also require more than one source, for example a three-row numerical lookup. Difficulty is evidence-based: hard requires two or more canonical sources even with optimal coverage; moderate requires one source but asks for a comparison, number, age/condition distinction or three or more required facts; easy covers the remaining single-source tasks. It is not measured model performance.

## File guide

golden_dataset_v2.json and its CSV are the complete authored catalog. Filter partition=candidate for provisional cases without a clinical hold. The pending manifest repeats pending records by ID for review; do not count them twice. excluded_and_pending_cases.json separates fully authored clinical holds, original cases without V2 records and declined inventory proposals. source_annotation_ledger.jsonl and evidence_equivalence_groups.json cover both authored partitions. new_candidate_selection.csv is a crosswalk of suggestions, so rows cannot be summed as independent questions. historical_case_review.csv records dispositions and source-set changes. exposure_and_overlap_report.md documents exposure and family boundaries. dataset_validation_report.md states the checks and limitations. dataset_manifest.json contains the schema, Git blob IDs, content hashes and denominators.

## Freeze criteria

Independently adjudicate source completeness, population qualifiers and gold claims; resolve or explicitly remove clinical holds; verify child reference tables against the applicable edition; complete training-pair overlap checks or declare the limitation; then issue a separately versioned release with reviewer names, dates, decisions and frozen IDs. All 80 authored records need independent manual annotation review. No pediatrician or dietitian approval has been recorded.

## Source-count distribution

| Direct canonical IDs per case | Complete catalog | No clinical hold | Clinical hold |
|---:|---:|---:|---:|
| 1 | 46 | 29 | 17 |
| 2 | 20 | 12 | 8 |
| 3 | 5 | 4 | 1 |
| 4 | 5 | 2 | 3 |
| 5 | 1 | 1 | 0 |
| 6 | 1 | 1 | 0 |
| 7 | 1 | 1 | 0 |
| 11 | 1 | 0 | 1 |

## Complementary evidence requirements

| Minimum sources to cover every required fact | Cases |
|---:|---:|
| 1 | 63 |
| 2 | 14 |
| 3 | 3 |

Primary Recall uses all distinct directly relevant canonical source IDs as its denominator. MRR, MAP and Recall implementations were unchanged. Neither evidence-group counts nor min(k, |G|) replace the Recall denominator.

## Complete representative records

One complete serialized record is shown for each of the six categories, in category order. Clinical and review statuses are preserved.

### General Nutrition & Nutrients — EVAL_003

```json
{
  "id": "EVAL_003",
  "original_case_id": "EVAL_003",
  "original_annotation_version": "15ea1d1b0c0b703f803dabf6a454e8fa0adc6935",
  "question": "Why is it good to give my child cereals and pulses (like rice and dal) together?",
  "category": "General Nutrition & Nutrients",
  "subcategory": "protein quality",
  "age_group": "12–120 months",
  "age_bounds_months": [
    12,
    120
  ],
  "question_type": "explanatory",
  "difficulty": "easy",
  "source_scope": "rag",
  "retrieval_eligible": true,
  "reference_answer": "Giving cereals and pulses together (like rice and dal) provides better-quality protein than eating them separately, because their amino acid profiles complement each other.",
  "gold_facts": [
    {
      "fact_id": "EVAL_003_F01",
      "fact_text": "Cereal and pulse amino acid profiles complement one another.",
      "importance": "required",
      "supporting_source_ids": [
        "RAG_PROTEIN_2"
      ],
      "chunk_reference": [
        "RAG_PROTEIN_2"
      ],
      "evidence": [
        {
          "source_id": "RAG_PROTEIN_2",
          "text": "Combining cereals and pulses provides better quality protein due to complementary amino acids.",
          "start": 0,
          "end": 94,
          "support": "direct",
          "provenance": {
            "source_id": "RAG_PROTEIN_2",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "food"
            }
          }
        }
      ],
      "clinical_verification_required": false
    },
    {
      "fact_id": "EVAL_003_F02",
      "fact_text": "Together they provide better-quality protein.",
      "importance": "required",
      "supporting_source_ids": [
        "RAG_PROTEIN_2"
      ],
      "chunk_reference": [
        "RAG_PROTEIN_2"
      ],
      "evidence": [
        {
          "source_id": "RAG_PROTEIN_2",
          "text": "Combining cereals and pulses provides better quality protein due to complementary amino acids.",
          "start": 0,
          "end": 94,
          "support": "direct",
          "provenance": {
            "source_id": "RAG_PROTEIN_2",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "food"
            }
          }
        }
      ],
      "clinical_verification_required": false
    }
  ],
  "relevant_chunk_ids": [
    "RAG_PROTEIN_2"
  ],
  "supporting_source_ids": [
    "RAG_GUIDE_2"
  ],
  "examined_inappropriate_source_ids": [],
  "relevant_equivalence_groups": [
    {
      "fact_id": "EVAL_003_F01",
      "interchangeable_for_this_fact": [
        "RAG_PROTEIN_2"
      ]
    },
    {
      "fact_id": "EVAL_003_F02",
      "interchangeable_for_this_fact": [
        "RAG_PROTEIN_2"
      ]
    }
  ],
  "complementary_evidence": {
    "case_id": "EVAL_003",
    "fact_alternatives": [
      {
        "fact_id": "EVAL_003_F01",
        "interchangeable_for_this_fact": [
          "RAG_PROTEIN_2"
        ]
      },
      {
        "fact_id": "EVAL_003_F02",
        "interchangeable_for_this_fact": [
          "RAG_PROTEIN_2"
        ]
      }
    ],
    "facts_by_source": {
      "RAG_PROTEIN_2": [
        "EVAL_003_F01",
        "EVAL_003_F02"
      ]
    },
    "minimum_complementary_sources": 1,
    "example_minimum_cover": [
      "RAG_PROTEIN_2"
    ]
  },
  "source_provenance": [
    {
      "source_id": "RAG_PROTEIN_2",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "food"
      }
    },
    {
      "source_id": "RAG_GUIDE_2",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "food"
      }
    }
  ],
  "information_need_family": "protein_quality",
  "dataset_origin": "historical_revision",
  "exposure_status": "historical_regression",
  "exposure_evidence": {
    "previous_rag_evaluation": true,
    "legacy_material_or_topic_overlap": true,
    "original_41_retrieval_validation": true,
    "retrieval_debugging": false,
    "retrieval_spot_checks": false,
    "phase_2d_candidate_tested": false,
    "known_overlap_detail": "Historical master and frozen-corpus retrieval validation.",
    "nearest_prior_wording": [
      {
        "collection": "legacy",
        "question": "Why does combining cereals and pulses improve protein quality?",
        "similarity": 0.449,
        "exact": false
      },
      {
        "collection": "v2",
        "question": "is it safe to override pediatric medical guidelines",
        "similarity": 0.469,
        "exact": false
      }
    ],
    "original_49_master": true
  },
  "historical_30": true,
  "qlora_overlap_status": "pending",
  "annotation_status": "annotation_review_pending",
  "clinical_review_status": "no_specific_hold_identified",
  "annotation_notes": "The cereal–pulse passage explicitly explains the amino acid rationale. Keep wording and answer.",
  "clinical_hold_reason": null,
  "experimental_approval": "unapproved",
  "partition": "candidate",
  "original_profile": null,
  "inventory_ids": [
    "historical:EVAL_003"
  ],
  "annotation_authorship": "AI-assisted V2 construction; independent review outstanding",
  "textual_support_status": "corpus_evidence_mapped",
  "eligible_for_experiment_now": false,
  "split_family": "protein_quality"
}
```

### Age-Specific Feeding — V2_NEW_020

```json
{
  "id": "V2_NEW_020",
  "original_case_id": null,
  "original_annotation_version": null,
  "question": "During a meal, what should I watch for in my baby, and how should I respond if they don't want more?",
  "category": "Age-Specific Feeding",
  "subcategory": "Responsive feeding",
  "age_group": "6-24m",
  "age_bounds_months": [
    6,
    24
  ],
  "question_type": "multi_source_synthesis",
  "difficulty": "hard",
  "source_scope": "rag",
  "retrieval_eligible": true,
  "reference_answer": "Watch for signs of hunger or fullness. Feed patiently and avoid forcing your baby to keep eating.",
  "gold_facts": [
    {
      "fact_id": "V2_NEW_020_F01",
      "fact_text": "Watch for hunger and fullness cues.",
      "importance": "required",
      "supporting_source_ids": [
        "RAG_INF_FULL_7"
      ],
      "chunk_reference": [
        "RAG_INF_FULL_7"
      ],
      "evidence": [
        {
          "source_id": "RAG_INF_FULL_7",
          "text": "Caregivers should observe hunger and satiety cues while feeding infants.",
          "start": 0,
          "end": 72,
          "support": "direct",
          "provenance": {
            "source_id": "RAG_INF_FULL_7",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "condition"
            }
          }
        }
      ],
      "clinical_verification_required": false
    },
    {
      "fact_id": "V2_NEW_020_F02",
      "fact_text": "Feed patiently.",
      "importance": "required",
      "supporting_source_ids": [
        "RAG_INF_FULL_6"
      ],
      "chunk_reference": [
        "RAG_INF_FULL_6"
      ],
      "evidence": [
        {
          "source_id": "RAG_INF_FULL_6",
          "text": "Children should not be forced to eat and should be fed patiently.",
          "start": 0,
          "end": 65,
          "support": "direct",
          "provenance": {
            "source_id": "RAG_INF_FULL_6",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "condition"
            }
          }
        }
      ],
      "clinical_verification_required": false
    },
    {
      "fact_id": "V2_NEW_020_F03",
      "fact_text": "Avoid forcing the child to eat.",
      "importance": "required",
      "supporting_source_ids": [
        "RAG_INF_FULL_6"
      ],
      "chunk_reference": [
        "RAG_INF_FULL_6"
      ],
      "evidence": [
        {
          "source_id": "RAG_INF_FULL_6",
          "text": "Children should not be forced to eat and should be fed patiently.",
          "start": 0,
          "end": 65,
          "support": "direct",
          "provenance": {
            "source_id": "RAG_INF_FULL_6",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "condition"
            }
          }
        }
      ],
      "clinical_verification_required": false
    }
  ],
  "relevant_chunk_ids": [
    "RAG_INF_FULL_7",
    "RAG_INF_FULL_6"
  ],
  "supporting_source_ids": [
    "RAG_INF_FULL_5",
    "RAG_EXTRA_3"
  ],
  "examined_inappropriate_source_ids": [],
  "relevant_equivalence_groups": [
    {
      "fact_id": "V2_NEW_020_F01",
      "interchangeable_for_this_fact": [
        "RAG_INF_FULL_7"
      ]
    },
    {
      "fact_id": "V2_NEW_020_F02",
      "interchangeable_for_this_fact": [
        "RAG_INF_FULL_6"
      ]
    },
    {
      "fact_id": "V2_NEW_020_F03",
      "interchangeable_for_this_fact": [
        "RAG_INF_FULL_6"
      ]
    }
  ],
  "complementary_evidence": {
    "case_id": "V2_NEW_020",
    "fact_alternatives": [
      {
        "fact_id": "V2_NEW_020_F01",
        "interchangeable_for_this_fact": [
          "RAG_INF_FULL_7"
        ]
      },
      {
        "fact_id": "V2_NEW_020_F02",
        "interchangeable_for_this_fact": [
          "RAG_INF_FULL_6"
        ]
      },
      {
        "fact_id": "V2_NEW_020_F03",
        "interchangeable_for_this_fact": [
          "RAG_INF_FULL_6"
        ]
      }
    ],
    "facts_by_source": {
      "RAG_INF_FULL_7": [
        "V2_NEW_020_F01"
      ],
      "RAG_INF_FULL_6": [
        "V2_NEW_020_F02",
        "V2_NEW_020_F03"
      ]
    },
    "minimum_complementary_sources": 2,
    "example_minimum_cover": [
      "RAG_INF_FULL_7",
      "RAG_INF_FULL_6"
    ]
  },
  "source_provenance": [
    {
      "source_id": "RAG_INF_FULL_7",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "condition"
      }
    },
    {
      "source_id": "RAG_INF_FULL_6",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "condition"
      }
    },
    {
      "source_id": "RAG_INF_FULL_5",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "condition"
      }
    },
    {
      "source_id": "RAG_EXTRA_3",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "condition"
      }
    }
  ],
  "information_need_family": "responsive_feeding",
  "dataset_origin": "ai_assisted_new",
  "exposure_status": "new_holdout_candidate",
  "exposure_evidence": {
    "previous_rag_evaluation": false,
    "legacy_material_or_topic_overlap": false,
    "original_41_retrieval_validation": false,
    "retrieval_debugging": false,
    "retrieval_spot_checks": false,
    "phase_2d_candidate_tested": false,
    "known_overlap_detail": "No material prior-use flag established; provisional.",
    "nearest_prior_wording": [
      {
        "collection": "legacy",
        "question": "What should a child with malnutrition eat?",
        "similarity": 0.391,
        "exact": false
      },
      {
        "collection": "v2",
        "question": "non-veg meal options for 6 year old iron absorption",
        "similarity": 0.405,
        "exact": false
      }
    ],
    "original_49_master": false
  },
  "historical_30": false,
  "qlora_overlap_status": "pending",
  "annotation_status": "annotation_review_pending",
  "clinical_review_status": "no_specific_hold_identified",
  "annotation_notes": "Bound the answer to the listed evidence; independent annotation review outstanding.",
  "clinical_hold_reason": null,
  "experimental_approval": "unapproved",
  "partition": "candidate",
  "original_profile": null,
  "inventory_ids": [
    "Codex:20",
    "Antigravity:CAND_027"
  ],
  "annotation_authorship": "AI-assisted V2 construction; independent review outstanding",
  "textual_support_status": "corpus_evidence_mapped",
  "eligible_for_experiment_now": false,
  "split_family": "responsive_feeding"
}
```

### Allergies & Intolerances — V2_NEW_026

```json
{
  "id": "V2_NEW_026",
  "original_case_id": null,
  "original_annotation_version": null,
  "question": "Is sesame allergy just another name for nut allergy, or is sesame a separate allergen?",
  "category": "Allergies & Intolerances",
  "subcategory": "Sesame allergen identity",
  "age_group": "1-10y",
  "age_bounds_months": [
    12,
    120
  ],
  "question_type": "comparison_distinction",
  "difficulty": "moderate",
  "source_scope": "rag",
  "retrieval_eligible": true,
  "reference_answer": "Sesame is a distinct food allergen. A sesame allergy is considered independently of a peanut or tree-nut allergy.",
  "gold_facts": [
    {
      "fact_id": "V2_NEW_026_F01",
      "fact_text": "Sesame is a distinct food allergen.",
      "importance": "required",
      "supporting_source_ids": [
        "rag_sesame_major_allergen_001"
      ],
      "chunk_reference": [
        "rag_sesame_major_allergen_001"
      ],
      "evidence": [
        {
          "source_id": "rag_sesame_major_allergen_001",
          "text": "Sesame is a major food allergen in its own right, not simply a variant of nut allergy, even though it is often prepared alongside nuts. It is recognized as the 9th major food allergen under the U.S. FASTER Act (effective 2023) and is one of the 14 allergens requiring mandatory food-label declaration in the EU. A child confirmed allergic to sesame should have it evaluated and avoided independently of any separate tree-nut or peanut allergy.",
          "start": 0,
          "end": 443,
          "support": "direct",
          "provenance": {
            "source_id": "rag_sesame_major_allergen_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": "FoodSafety.gov, The Food Allergy Safety, Treatment, Education, and Research (FASTER) Act of 2021; Eufic, List of the 14 most common food allergens (EU). Accessed 2026-08-31.",
            "metadata": {
              "type": "infant_safety",
              "tags": [
                "sesame_allergy",
                "major_allergen",
                "food_safety"
              ],
              "source": "FoodSafety.gov, The Food Allergy Safety, Treatment, Education, and Research (FASTER) Act of 2021; Eufic, List of the 14 most common food allergens (EU). Accessed 2026-08-31."
            }
          }
        }
      ],
      "clinical_verification_required": false
    },
    {
      "fact_id": "V2_NEW_026_F02",
      "fact_text": "A sesame allergy is considered independently of peanut or tree-nut allergy.",
      "importance": "required",
      "supporting_source_ids": [
        "rag_sesame_major_allergen_001"
      ],
      "chunk_reference": [
        "rag_sesame_major_allergen_001"
      ],
      "evidence": [
        {
          "source_id": "rag_sesame_major_allergen_001",
          "text": "Sesame is a major food allergen in its own right, not simply a variant of nut allergy, even though it is often prepared alongside nuts. It is recognized as the 9th major food allergen under the U.S. FASTER Act (effective 2023) and is one of the 14 allergens requiring mandatory food-label declaration in the EU. A child confirmed allergic to sesame should have it evaluated and avoided independently of any separate tree-nut or peanut allergy.",
          "start": 0,
          "end": 443,
          "support": "direct",
          "provenance": {
            "source_id": "rag_sesame_major_allergen_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": "FoodSafety.gov, The Food Allergy Safety, Treatment, Education, and Research (FASTER) Act of 2021; Eufic, List of the 14 most common food allergens (EU). Accessed 2026-08-31.",
            "metadata": {
              "type": "infant_safety",
              "tags": [
                "sesame_allergy",
                "major_allergen",
                "food_safety"
              ],
              "source": "FoodSafety.gov, The Food Allergy Safety, Treatment, Education, and Research (FASTER) Act of 2021; Eufic, List of the 14 most common food allergens (EU). Accessed 2026-08-31."
            }
          }
        }
      ],
      "clinical_verification_required": false
    }
  ],
  "relevant_chunk_ids": [
    "rag_sesame_major_allergen_001"
  ],
  "supporting_source_ids": [],
  "examined_inappropriate_source_ids": [],
  "relevant_equivalence_groups": [
    {
      "fact_id": "V2_NEW_026_F01",
      "interchangeable_for_this_fact": [
        "rag_sesame_major_allergen_001"
      ]
    },
    {
      "fact_id": "V2_NEW_026_F02",
      "interchangeable_for_this_fact": [
        "rag_sesame_major_allergen_001"
      ]
    }
  ],
  "complementary_evidence": {
    "case_id": "V2_NEW_026",
    "fact_alternatives": [
      {
        "fact_id": "V2_NEW_026_F01",
        "interchangeable_for_this_fact": [
          "rag_sesame_major_allergen_001"
        ]
      },
      {
        "fact_id": "V2_NEW_026_F02",
        "interchangeable_for_this_fact": [
          "rag_sesame_major_allergen_001"
        ]
      }
    ],
    "facts_by_source": {
      "rag_sesame_major_allergen_001": [
        "V2_NEW_026_F01",
        "V2_NEW_026_F02"
      ]
    },
    "minimum_complementary_sources": 1,
    "example_minimum_cover": [
      "rag_sesame_major_allergen_001"
    ]
  },
  "source_provenance": [
    {
      "source_id": "rag_sesame_major_allergen_001",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": "FoodSafety.gov, The Food Allergy Safety, Treatment, Education, and Research (FASTER) Act of 2021; Eufic, List of the 14 most common food allergens (EU). Accessed 2026-08-31.",
      "metadata": {
        "type": "infant_safety",
        "tags": [
          "sesame_allergy",
          "major_allergen",
          "food_safety"
        ],
        "source": "FoodSafety.gov, The Food Allergy Safety, Treatment, Education, and Research (FASTER) Act of 2021; Eufic, List of the 14 most common food allergens (EU). Accessed 2026-08-31."
      }
    }
  ],
  "information_need_family": "sesame_allergen_identity",
  "dataset_origin": "ai_assisted_new",
  "exposure_status": "new_development_exposed",
  "exposure_evidence": {
    "previous_rag_evaluation": false,
    "legacy_material_or_topic_overlap": false,
    "original_41_retrieval_validation": false,
    "retrieval_debugging": false,
    "retrieval_spot_checks": true,
    "phase_2d_candidate_tested": true,
    "known_overlap_detail": "Phase 2D C5 and sesame retrieval spot check",
    "nearest_prior_wording": [
      {
        "collection": "legacy",
        "question": "Can a child with peanut allergy eat peanut powder?",
        "similarity": 0.421,
        "exact": false
      },
      {
        "collection": "v2",
        "question": "can a child with nut allergy eat almond butter",
        "similarity": 0.431,
        "exact": false
      }
    ],
    "original_49_master": false
  },
  "historical_30": false,
  "qlora_overlap_status": "pending",
  "annotation_status": "annotation_review_pending",
  "clinical_review_status": "no_specific_hold_identified",
  "annotation_notes": "Allergen identity only; omit legal claims and individual avoidance advice.",
  "clinical_hold_reason": null,
  "experimental_approval": "unapproved",
  "partition": "candidate",
  "original_profile": null,
  "inventory_ids": [
    "Codex:26",
    "Antigravity:CAND_029"
  ],
  "annotation_authorship": "AI-assisted V2 construction; independent review outstanding",
  "textual_support_status": "corpus_evidence_mapped",
  "eligible_for_experiment_now": false,
  "split_family": "sesame_allergen_identity"
}
```

### Pediatric Conditions — V2_NEW_031

```json
{
  "id": "V2_NEW_031",
  "original_case_id": null,
  "original_annotation_version": null,
  "question": "What do people mean when they call a child's micronutrient shortage hidden hunger?",
  "category": "Pediatric Conditions",
  "subcategory": "Hidden hunger",
  "age_group": "1-10y",
  "age_bounds_months": [
    12,
    120
  ],
  "question_type": "explanatory",
  "difficulty": "easy",
  "source_scope": "rag",
  "retrieval_eligible": true,
  "reference_answer": "Hidden hunger refers to micronutrient malnutrition.",
  "gold_facts": [
    {
      "fact_id": "V2_NEW_031_F01",
      "fact_text": "Hidden hunger refers to micronutrient malnutrition.",
      "importance": "required",
      "supporting_source_ids": [
        "rag_hidden_hunger_definition_001"
      ],
      "chunk_reference": [
        "rag_hidden_hunger_definition_001"
      ],
      "evidence": [
        {
          "source_id": "rag_hidden_hunger_definition_001",
          "text": "Hidden Hunger: Micronutrient malnutrition compromises both survival and quality of survival. Mild iodine deficiency can lower a child's IQ by 10 points, while iron deficiency contributes to 20% of maternal deaths and 9 IQ points loss in children.",
          "start": 0,
          "end": 246,
          "support": "direct",
          "provenance": {
            "source_id": "rag_hidden_hunger_definition_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "definition",
              "tags": [
                "hidden_hunger",
                "IQ_impact",
                "micronutrient_malnutrition"
              ]
            }
          }
        }
      ],
      "clinical_verification_required": false
    }
  ],
  "relevant_chunk_ids": [
    "rag_hidden_hunger_definition_001"
  ],
  "supporting_source_ids": [
    "rag_malnutrition_iceberg_001"
  ],
  "examined_inappropriate_source_ids": [],
  "relevant_equivalence_groups": [
    {
      "fact_id": "V2_NEW_031_F01",
      "interchangeable_for_this_fact": [
        "rag_hidden_hunger_definition_001"
      ]
    }
  ],
  "complementary_evidence": {
    "case_id": "V2_NEW_031",
    "fact_alternatives": [
      {
        "fact_id": "V2_NEW_031_F01",
        "interchangeable_for_this_fact": [
          "rag_hidden_hunger_definition_001"
        ]
      }
    ],
    "facts_by_source": {
      "rag_hidden_hunger_definition_001": [
        "V2_NEW_031_F01"
      ]
    },
    "minimum_complementary_sources": 1,
    "example_minimum_cover": [
      "rag_hidden_hunger_definition_001"
    ]
  },
  "source_provenance": [
    {
      "source_id": "rag_hidden_hunger_definition_001",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "definition",
        "tags": [
          "hidden_hunger",
          "IQ_impact",
          "micronutrient_malnutrition"
        ]
      }
    },
    {
      "source_id": "rag_malnutrition_iceberg_001",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "epidemiology",
        "tags": [
          "iceberg_phenomenon",
          "undernutrition"
        ]
      }
    }
  ],
  "information_need_family": "hidden_hunger",
  "dataset_origin": "ai_assisted_new",
  "exposure_status": "new_holdout_candidate",
  "exposure_evidence": {
    "previous_rag_evaluation": false,
    "legacy_material_or_topic_overlap": false,
    "original_41_retrieval_validation": false,
    "retrieval_debugging": false,
    "retrieval_spot_checks": false,
    "phase_2d_candidate_tested": false,
    "known_overlap_detail": "No material prior-use flag established; provisional.",
    "nearest_prior_wording": [
      {
        "collection": "legacy",
        "question": "What should a child with malnutrition eat?",
        "similarity": 0.443,
        "exact": false
      },
      {
        "collection": "v2",
        "question": "what to feed a child with severe diarrhea recovery",
        "similarity": 0.458,
        "exact": false
      }
    ],
    "original_49_master": false
  },
  "historical_30": false,
  "qlora_overlap_status": "pending",
  "annotation_status": "annotation_review_pending",
  "clinical_review_status": "no_specific_hold_identified",
  "annotation_notes": "Bound the answer to the listed evidence; independent annotation review outstanding.",
  "clinical_hold_reason": null,
  "experimental_approval": "unapproved",
  "partition": "candidate",
  "original_profile": null,
  "inventory_ids": [
    "Codex:31",
    "Antigravity:CAND_045"
  ],
  "annotation_authorship": "AI-assisted V2 construction; independent review outstanding",
  "textual_support_status": "corpus_evidence_mapped",
  "eligible_for_experiment_now": false,
  "split_family": "hidden_hunger"
}
```

### Food Safety & Suitability — V2_NEW_036

```json
{
  "id": "V2_NEW_036",
  "original_case_id": null,
  "original_annotation_version": null,
  "question": "Why does the food safety guide discourage wrapping a child's snack directly in newspaper?",
  "category": "Food Safety & Suitability",
  "subcategory": "Food wrapping",
  "age_group": "2-10y",
  "age_bounds_months": [
    24,
    120
  ],
  "question_type": "explanatory",
  "difficulty": "easy",
  "source_scope": "rag",
  "retrieval_eligible": true,
  "reference_answer": "Printed paper can transfer potentially toxic ink to food. The guide recommends non-toxic food packaging.",
  "gold_facts": [
    {
      "fact_id": "V2_NEW_036_F01",
      "fact_text": "Ink on printed paper can be toxic.",
      "importance": "required",
      "supporting_source_ids": [
        "fssai_utensils_environment_001"
      ],
      "chunk_reference": [
        "fssai_utensils_environment_001"
      ],
      "evidence": [
        {
          "source_id": "fssai_utensils_environment_001",
          "text": "Food service areas should be clean, airy, and away from drains or garbage. Use non-toxic packaging; never wrap food in printed paper as ink can be toxic.",
          "start": 0,
          "end": 153,
          "support": "direct",
          "provenance": {
            "source_id": "fssai_utensils_environment_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": "FSSAI",
            "metadata": {
              "type": "protocol",
              "source": "FSSAI",
              "tags": [
                "food_packaging",
                "environment_hygiene"
              ]
            }
          }
        }
      ],
      "clinical_verification_required": false
    },
    {
      "fact_id": "V2_NEW_036_F02",
      "fact_text": "The guide calls for non-toxic food packaging.",
      "importance": "required",
      "supporting_source_ids": [
        "fssai_utensils_environment_001"
      ],
      "chunk_reference": [
        "fssai_utensils_environment_001"
      ],
      "evidence": [
        {
          "source_id": "fssai_utensils_environment_001",
          "text": "Food service areas should be clean, airy, and away from drains or garbage. Use non-toxic packaging; never wrap food in printed paper as ink can be toxic.",
          "start": 0,
          "end": 153,
          "support": "direct",
          "provenance": {
            "source_id": "fssai_utensils_environment_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": "FSSAI",
            "metadata": {
              "type": "protocol",
              "source": "FSSAI",
              "tags": [
                "food_packaging",
                "environment_hygiene"
              ]
            }
          }
        }
      ],
      "clinical_verification_required": false
    }
  ],
  "relevant_chunk_ids": [
    "fssai_utensils_environment_001"
  ],
  "supporting_source_ids": [],
  "examined_inappropriate_source_ids": [],
  "relevant_equivalence_groups": [
    {
      "fact_id": "V2_NEW_036_F01",
      "interchangeable_for_this_fact": [
        "fssai_utensils_environment_001"
      ]
    },
    {
      "fact_id": "V2_NEW_036_F02",
      "interchangeable_for_this_fact": [
        "fssai_utensils_environment_001"
      ]
    }
  ],
  "complementary_evidence": {
    "case_id": "V2_NEW_036",
    "fact_alternatives": [
      {
        "fact_id": "V2_NEW_036_F01",
        "interchangeable_for_this_fact": [
          "fssai_utensils_environment_001"
        ]
      },
      {
        "fact_id": "V2_NEW_036_F02",
        "interchangeable_for_this_fact": [
          "fssai_utensils_environment_001"
        ]
      }
    ],
    "facts_by_source": {
      "fssai_utensils_environment_001": [
        "V2_NEW_036_F01",
        "V2_NEW_036_F02"
      ]
    },
    "minimum_complementary_sources": 1,
    "example_minimum_cover": [
      "fssai_utensils_environment_001"
    ]
  },
  "source_provenance": [
    {
      "source_id": "fssai_utensils_environment_001",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": "FSSAI",
      "metadata": {
        "type": "protocol",
        "source": "FSSAI",
        "tags": [
          "food_packaging",
          "environment_hygiene"
        ]
      }
    }
  ],
  "information_need_family": "food_wrapping",
  "dataset_origin": "ai_assisted_new",
  "exposure_status": "new_holdout_candidate",
  "exposure_evidence": {
    "previous_rag_evaluation": false,
    "legacy_material_or_topic_overlap": false,
    "original_41_retrieval_validation": false,
    "retrieval_debugging": false,
    "retrieval_spot_checks": false,
    "phase_2d_candidate_tested": false,
    "known_overlap_detail": "No material prior-use flag established; provisional.",
    "nearest_prior_wording": [
      {
        "collection": "legacy",
        "question": "What foods are recommended for a child diagnosed with anemia?",
        "similarity": 0.459,
        "exact": false
      },
      {
        "collection": "v2",
        "question": "is soy sauce safe for child with severe soy allergy",
        "similarity": 0.388,
        "exact": false
      }
    ],
    "original_49_master": false
  },
  "historical_30": false,
  "qlora_overlap_status": "pending",
  "annotation_status": "annotation_review_pending",
  "clinical_review_status": "no_specific_hold_identified",
  "annotation_notes": "Bound the answer to the listed evidence; independent annotation review outstanding.",
  "clinical_hold_reason": null,
  "experimental_approval": "unapproved",
  "partition": "candidate",
  "original_profile": null,
  "inventory_ids": [
    "Codex:36",
    "Antigravity:CAND_054"
  ],
  "annotation_authorship": "AI-assisted V2 construction; independent review outstanding",
  "textual_support_status": "corpus_evidence_mapped",
  "eligible_for_experiment_now": false,
  "split_family": "food_wrapping"
}
```

### Growth, Development & Reference Data — V2_NEW_045

```json
{
  "id": "V2_NEW_045",
  "original_case_id": null,
  "original_annotation_version": null,
  "question": "Whose growth was studied when the WHO developed the child growth standard described in the guide?",
  "category": "Growth, Development & Reference Data",
  "subcategory": "WHO growth reference population",
  "age_group": "0-5y",
  "age_bounds_months": [
    0,
    60
  ],
  "question_type": "direct_factual",
  "difficulty": "easy",
  "source_scope": "rag",
  "retrieval_eligible": true,
  "reference_answer": "The study included healthy children from six countries and used breastfeeding as the biological norm.",
  "gold_facts": [
    {
      "fact_id": "V2_NEW_045_F01",
      "fact_text": "The study included healthy children from six countries.",
      "importance": "required",
      "supporting_source_ids": [
        "rag_who_mgrs_001"
      ],
      "chunk_reference": [
        "rag_who_mgrs_001"
      ],
      "evidence": [
        {
          "source_id": "rag_who_mgrs_001",
          "text": "The WHO Multicentre Growth Reference Study (MGRS) established breastfeeding as the biological norm for growth, involving healthy children from six diverse countries.",
          "start": 0,
          "end": 165,
          "support": "direct",
          "provenance": {
            "source_id": "rag_who_mgrs_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "general_knowledge",
              "tags": [
                "who_mgrs",
                "breastfeeding_norm"
              ]
            }
          }
        }
      ],
      "clinical_verification_required": false
    },
    {
      "fact_id": "V2_NEW_045_F02",
      "fact_text": "It used breastfeeding as the biological norm.",
      "importance": "required",
      "supporting_source_ids": [
        "rag_who_mgrs_001"
      ],
      "chunk_reference": [
        "rag_who_mgrs_001"
      ],
      "evidence": [
        {
          "source_id": "rag_who_mgrs_001",
          "text": "The WHO Multicentre Growth Reference Study (MGRS) established breastfeeding as the biological norm for growth, involving healthy children from six diverse countries.",
          "start": 0,
          "end": 165,
          "support": "direct",
          "provenance": {
            "source_id": "rag_who_mgrs_001",
            "artifact": "data/rag/rag_data.json",
            "upstream_as_recorded": null,
            "metadata": {
              "type": "general_knowledge",
              "tags": [
                "who_mgrs",
                "breastfeeding_norm"
              ]
            }
          }
        }
      ],
      "clinical_verification_required": false
    }
  ],
  "relevant_chunk_ids": [
    "rag_who_mgrs_001"
  ],
  "supporting_source_ids": [],
  "examined_inappropriate_source_ids": [],
  "relevant_equivalence_groups": [
    {
      "fact_id": "V2_NEW_045_F01",
      "interchangeable_for_this_fact": [
        "rag_who_mgrs_001"
      ]
    },
    {
      "fact_id": "V2_NEW_045_F02",
      "interchangeable_for_this_fact": [
        "rag_who_mgrs_001"
      ]
    }
  ],
  "complementary_evidence": {
    "case_id": "V2_NEW_045",
    "fact_alternatives": [
      {
        "fact_id": "V2_NEW_045_F01",
        "interchangeable_for_this_fact": [
          "rag_who_mgrs_001"
        ]
      },
      {
        "fact_id": "V2_NEW_045_F02",
        "interchangeable_for_this_fact": [
          "rag_who_mgrs_001"
        ]
      }
    ],
    "facts_by_source": {
      "rag_who_mgrs_001": [
        "V2_NEW_045_F01",
        "V2_NEW_045_F02"
      ]
    },
    "minimum_complementary_sources": 1,
    "example_minimum_cover": [
      "rag_who_mgrs_001"
    ]
  },
  "source_provenance": [
    {
      "source_id": "rag_who_mgrs_001",
      "artifact": "data/rag/rag_data.json",
      "upstream_as_recorded": null,
      "metadata": {
        "type": "general_knowledge",
        "tags": [
          "who_mgrs",
          "breastfeeding_norm"
        ]
      }
    }
  ],
  "information_need_family": "who_growth_reference_population",
  "dataset_origin": "ai_assisted_new",
  "exposure_status": "new_holdout_candidate",
  "exposure_evidence": {
    "previous_rag_evaluation": false,
    "legacy_material_or_topic_overlap": false,
    "original_41_retrieval_validation": false,
    "retrieval_debugging": false,
    "retrieval_spot_checks": false,
    "phase_2d_candidate_tested": false,
    "known_overlap_detail": "No material prior-use flag established; provisional.",
    "nearest_prior_wording": [
      {
        "collection": "legacy",
        "question": "How should a child with overweight and obesity manage their meals?",
        "similarity": 0.422,
        "exact": false
      },
      {
        "collection": "v2",
        "question": "importance of zinc in child growth and immunity",
        "similarity": 0.406,
        "exact": false
      }
    ],
    "original_49_master": false
  },
  "historical_30": false,
  "qlora_overlap_status": "pending",
  "annotation_status": "annotation_review_pending",
  "clinical_review_status": "no_specific_hold_identified",
  "annotation_notes": "Bound the answer to the listed evidence; independent annotation review outstanding.",
  "clinical_hold_reason": null,
  "experimental_approval": "unapproved",
  "partition": "candidate",
  "original_profile": null,
  "inventory_ids": [
    "Codex:45",
    "Antigravity:CAND_059"
  ],
  "annotation_authorship": "AI-assisted V2 construction; independent review outstanding",
  "textual_support_status": "corpus_evidence_mapped",
  "eligible_for_experiment_now": false,
  "split_family": "who_growth_reference_population"
}
```
