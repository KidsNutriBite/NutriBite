# Phase E implementation and technical validation

**The local framework completed the authorized five-question smoke test across all four methods.** There were 20 successful pairs, 100 query-level metric values, five common paired queries, zero short top-10s and zero failed attempts. A subsequent resume verified all 20 checkpoints and executed zero retrieval calls. These numbers establish execution coverage. The smoke questions were deliberately selected for technical coverage and cannot estimate comparative benchmark performance.

## Input integrity

The starting branch was `rag-evaluation-v2` at `f7fecdf`. The SHA-256 of the frozen release manifest was `9229a66c39c21e3615964c8a501f52d1a22ffa076a2eab19d6ad5c8c629b2803`. All four sibling hashes matched. The release contains exactly 68 distinct questions, 135 binary positive judgments and 122 distinct relevant canonical sources. All IDs resolve. Membership follows the release-level authorization. None of the 11 diagnostic exclusions is present.

All four corresponding working-tree data files differed from the historical objects. The verifier materialized verified bytes into `inputs/historical/` using Git revision `a56c4197ceb192eddb8bbc37e2cd0611c34103c2`.

| Historical file | Verified SHA-256 |
|---|---|
| rag_data.json | `63ea61232a2d940eb2365cbc9e3112869b5f64ce167dda40fe5b0e1d9bd0c92b` |
| faiss.index | `4bcf25811550c2ee2adb5beebe8ac0f446f3576cf93d710d388ed846cf028186` |
| metadata.pkl | `6bfab2f46e0e92955efd9344d68c425225d33370fda1c3e321c86b7a4d5cda28` |
| dataset_hash.txt | `7d51e4b3728850fcb04de91102ab3b97cbb149f708fc676f345350283cb601d2` |

Verified 558 sources, 558 parents, all 781 child-to-parent-to-source mappings, a 384-dimensional inner-product index, the stored dataset hash and 600/150/30 parent size, child size and overlap. No index was built.

## Historical implementation and deliberate protocol changes

The adapter calls the repository's `EmbeddingService.encode_query`, `BM25Service.retrieve`, `FusionService.fuse_results` and `RerankerService.rerank`. Their normalized source files, and the shared service base, match the historical Git blob IDs. Dense search reproduces the historical `index.search` loop against the archived FAISS index. Query embedding uses the raw question with no instruction prefix followed by L2 normalization. Sparse tokenization uses lowercase regex word tokens, BM25Okapi defaults and the original top-pool normalization. Fusion preserves the child union, dense weighting of 0.7, normalized sparse weighting of 1 − 0.7 and zero missing-branch contributions. Cross-encoder inputs use the question and child text.

The historical top-level service computes pool size as max(rerank_top_n, 3 × k), formats parent contexts, uses a semantic cache when enabled and can rebuild a missing index. The experiment bypasses that orchestration. It fixes branch/fused/reranking depth at 30, skips unnecessary query encoding for BM25-only, captures scores before overwrite, and retains the first occurrence of each canonical source before cutting once at 10 and taking its five-item prefix. The historical retrieval metrics' incomplete-ranking behavior does not implement this freeze's short-success rule. Source-ID rankings and changed denominators for successful-query aggregation prevent direct historical score comparisons under an identical-protocol claim.

## Preselected smoke questions

| ID | Selection rationale | Gold sources |
|---|---|---:|
| EVAL_003 | Single-source general nutrition mechanism | 1 |
| EVAL_007 | General nutrition with several iron-absorption witnesses | 6 |
| EVAL_011 | Age-specific feeding frequency | 1 |
| EVAL_028 | Pediatric condition and the large gold-set ceiling | 11 |
| EVAL_039 | Toddler food safety | 1 |

Selection preceded inference. All applicable branches returned 30 children, both hybrid methods retained the same 30 fused children per question, and reranking preserved the pool membership. Across pairs the 30 final children mapped to 27–30 unique sources. The offline export verifier reconstructed the fusion scores and stable order, cross-checked single-branch versus hybrid candidate scores, rebuilt canonical rankings and checked every individual score against JSONL and CSV. It also checked the paired overall table, manifest hashes and coverage. No parameter was selected using smoke scores.

## Local environment and timing

Windows 11 Home x64, OS build 10.0.26300; Intel Core 7 240H, 16 logical processors, 16,755,736,576 bytes installed RAM. The RTX 4050 Laptop GPU reports 6,141 MiB and driver 561.00. The installed PyTorch build is CPU-only (2.12.1+cpu); CUDA was unavailable to it. The run used four CPU threads. The experiment-specific virtual environment exposes existing system packages read-only for dependency reuse. It uses CPython 3.14.4, Transformers 5.12.1, Sentence-Transformers 5.6.0, FAISS CPU 1.14.3, rank-bm25 0.2.2 and NumPy 2.4.6. Actual imports and inference succeeded. The unrelated application environment declares a different Python installation and was not used.

Both model snapshots were already cached. BGE used revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`; the MS MARCO cross-encoder used `233902d25c440f23af6f7d6e94d2946bac0bee0a`. Snapshot file hashes accompany the run. These pins identify the Phase E models; the submission-era model revisions and dependency versions are not established by the archived index.

| Observed timing | Value |
|---|---:|
| Complete smoke command wall time, including startup, exports and shutdown | 21.175 s |
| Runner entry through checkpoint completion, before export | 19.197 s |
| Adapter, index and model setup | 15.794 s |
| Mean dense retrieval latency | 41.06 ms |
| Mean BM25 retrieval latency | 2.90 ms |
| Mean hybrid retrieval latency | 28.21 ms |
| Mean hybrid + reranker latency | 327.98 ms |

Per-pair latency includes query encoding where applicable and child scoring. It excludes setup, canonical scoring and file writes. Five observations and sequential execution do not support a speed comparison. Full local CPU execution appears practical; its runtime has not been measured. Kaggle and API keys are unnecessary on this host.

## Tests, scoring and deliverables

A separate recovery check copied only the run configuration and the 20 checkpoints into a temporary empty output directory. Resume regenerated byte-identical traces, per-query metrics and all three comparison tables with no additional retrieval. Independent grouping of the saved query-level scores reproduced every category and complexity mean.

All **21 deterministic unit tests passed**. They cover the hand-calculated 2/3 recall, 1/2 reciprocal rank and 1/3 AP example; large gold sets; short and empty successes; failures; paired macro means; canonical duplicates and invalid mappings; depth and stable ties; resume and retry. The smoke test additionally exercised real model loading, archived index loading, score capture, complete output writing and checkpoint integrity.

Recall@5/10 divides unique prefix hits by the complete canonical gold count. RR@5/10 is the reciprocal of the first hit or zero. AP@5 sums precisions at relevant ranks divided by the complete gold count. Macro means yield Recall, MRR and MAP. Failed executions have no score. Missing ranks in successful short lists count as misses. Paired comparison tables include coverage and the shared successful denominator.

| Location | Deliverable |
|---|---|
| config.json, requirements-tested.txt, .gitignore | Protocol and selections, pinned dependency closure, local environment and historical-input exclusions |
| artifacts.py | Release verification and isolated Git materialization |
| retrieval.py | Fixed-depth historical service adapter and stage-level score capture |
| scoring.py | Canonical ranking and metric definitions |
| run_store.py, run.py | Resumable orchestration, checkpoints, coverage and comparison exports |
| test_protocol.py, verify_run.py | Unit tests and offline validation of serialized measurements |
| smoke_validation/ | Manifest, measured summary, raw JSONL traces, per-query CSV, coverage and comparison tables, empty failure log and 20 successful checkpoints |
| README.md | Setup, CLI options, resume procedure and exact future Phase F command |

All project changes for this task are under this experiment directory. The initial Git status already contained two modified clinical Word documents, the local historical case review CSV and two untracked manuscript files. The frozen benchmark, historical corpus/index, production retrieval implementation, NER and entity-aware components were preserved. No Qwen inference, fine-tuning, RAGAS, external judging, clinical approval, full benchmark execution, commit or push took place.

