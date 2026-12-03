# Phase F verification

**Passed.** Every one of the 68 frozen queries has one successful final record per method. All 272 attempts were accounted for. No failed, duplicate, short or unattempted evaluations were observed.

| Check | Evidence |
|---|---|
| Before execution | 21/21 Phase E unit tests passed. The 7 implementation/configuration hashes, 43 tested package versions, historical service blobs and two hash-identified local model snapshots matched Phase E. |
| Benchmark release | Manifest SHA-256 9229a66c39c21e3615964c8a501f52d1a22ffa076a2eab19d6ad5c8c629b2803 and its four siblings validated. Exactly 68 queries, 135 positive query-source judgments and 122 distinct relevant IDs. |
| Corpus and index | Four pinned historical input SHA-256 values matched. The archived 558-source, 558-parent, 781-child mapping and 384-dimensional inner-product index passed verification. |
| Existing offline verifier | Verified 272 traces, 1,360 observed metric values and 68 paired queries. Checked raw stage ordering, branch-level consistency, sparse normalization, child-level fusion, identical pre-rerank pools, canonical deduplication, prefix scores, CSV parity and 280 output hashes. |
| Independent recomputation | Rebuilt rankings directly from child IDs and parent/source metadata. Compared exact frozen questions and gold sets for every pair. Computed all 1,360 scores independently using rational arithmetic; matched serialized floats within 1e-14 absolute/relative tolerance. |
| Aggregation | Independently checked all 200 score cells: 20 overall, 120 category-specific and 60 complexity-specific. Verified each denominator and coverage count. |
| Checkpoints and exclusions | Matched each final trace to its latest checksummed attempt. Failure log empty. All 28 existing smoke sibling hashes and the smoke manifest checksum still match. No smoke measurements entered any Phase F aggregate. |
| Measured time | Process wall clock 81.944 s. Runner through checkpoint completion 74.523 s, including 41.674 s for adapter/index/model setup. |

The run manifest SHA-256 is 6f536a30585e6d19e9ed99291b2c1e6ce21fe77e48797c9720e91b6565fed7cb. The checksummed run configuration contains the exact environment, input, service and model fingerprints. Verification operated on saved measurements and did not perform new inference. The primary offline verifier shares scoring primitives with the runner; the second calculation in phase_f_analysis.py uses a separate formula implementation.

From the experiment directory, run the following to reproduce verification and derived files.

~~~powershell
.\.venv\Scripts\python.exe -B verify_run.py --output runs\phase_f
.\.venv\Scripts\python.exe -B phase_f_analysis.py --output runs\phase_f
.\.venv\Scripts\python.exe -B phase_f_figures.py --output runs\phase_f
~~~

The two figures use the full-run aggregate CSVs. Both were rendered as 450-dpi PNG and vector PDF, with sample sizes on the category figure. The derived analysis has its own checksum inventory; original run files and their manifest remain intact.
