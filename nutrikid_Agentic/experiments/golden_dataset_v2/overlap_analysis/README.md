# Fine-tuning and prior evaluation exposure

This directory preserves findings from the completed independent overlap investigation. Its inputs comprised 79 Golden Dataset V2 cases, 360 training examples, 40 validation examples and 120 prior evaluation questions. The original screen covered 41,080 Golden-to-source pairs. It found zero identical normalized question strings across those pairs. Substantive reuse was still present.

| Cohort | Cases | Training | Validation | Prior evaluation | Any of the three |
|---|---:|---:|---:|---:|---:|
| Active catalog | 79 | 37 | 16 | 16 | 39 |
| Frozen technical retrieval | 68 | 34 | 16 | 16 | 36 |
| Provisional generation | 44 | 20 | 10 | 9 | 21 |

Each count includes equivalent needs, core answers expressed in another task, and partial factual overlap. A case can occur in multiple columns. For the catalog, the training total comprises 12 equivalent needs, 4 core answers in another task and 21 partial factual overlaps. The separate comparison of the 120 prior benchmark prompts found 17 normalized matches to training prompts.

Training membership establishes availability during fine-tuning. Validation and prior benchmark matches indicate different kinds of development exposure. The investigation cannot establish memorization or the absence of exposure for unmatched cases. Source identifiers were incomplete and their cross-dataset correspondence remains unresolved. The classifications leave the frozen technical benchmark, previous experimental measurements and clinical review status intact.

## Public evidence

The case table preserves the original categorical decisions and split-specific evidence identifiers. The pair screen records all 41,080 pair scores. The original adjudicators used answer content as well as question similarity. Readers can inspect the scores and classifications here. Rechecking individual semantic judgments requires authorized access to the original text-bearing evidence.

## Original package inventory

Original local archive `NutriBite_overlap_evidence.zip` was 960,736 bytes. SHA-256 `44a63cf3e7da486813187769f2e5cba044b8f0cf147db70c6dde52727955be4e`. The ZIP and source-text tables remain with the local research materials. Size and SHA-256 below describe the original uncompressed members.

| Member | Bytes | SHA-256 | Publication decision |
|---|---:|---|---|
| `NutriBite_overlap_report.html` | 11,013 | `b5c104bc80e43069f715bf5c2f74334472a56e10ab59ccf76958378b255008fb` | Original report links to local text-bearing evidence tables. The findings and limitations are summarized here. |
| `case_overlap.csv` | 44,048 | `6f299a6576f4519fc6ef01bb421af24f0b2bc2c1189974674996a130a58ea9ea` | The public projection retains every case, membership flag, split finding, evidence ID and answer-coverage label. Repeated questions, answers and free-text notes stay in the original. |
| `pair_screen.csv` | 2,336,315 | `ab4fb231b7c095c4456d27663fd3bcb27514e431ee2e5a2242ca9539fe3aeea1` | Preserved byte-for-byte. Contains research IDs, exact-match flags and similarity scores. |
| `adjudicated_evidence.csv` | 251,220 | `953d02f84f992b70ab69ae82451c63f5aaa5962572e6610a78fd8e8806b8b31f` | Paired questions, targets, rubrics and rationale. |
| `candidate_evidence.csv` | 1,709,639 | `4d80cbb98cbedf858ade2c7ea49ad3070d0680cef05d4c67776e7110f2e4d613` | Screened training, validation and benchmark text. |
| `previous_benchmark_matches.csv` | 3,807 | `615cb7dea581a0a7853d3d57728f004686ecf237ac803bbc43f71a33c30f3010` | Verbatim benchmark and split prompts. |
| `prior_response_neighbors.csv` | 121,440 | `850a491fe4a894f3932a2d46e0bcde29821dd2145d275c32e5421c95058ab8dd` | Prior prompts and model responses. |
| `split_neighbors.csv` | 17,705 | `ea05f1ce28c71e95ae7a5fc9cc931bb4581e3c14e3549ced2c2c6088392e3f29` | Verbatim validation and training questions. |
