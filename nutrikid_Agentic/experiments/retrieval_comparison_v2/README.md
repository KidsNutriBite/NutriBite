# NutriBite comparative retrieval evaluation

Run the commands below from `nutrikid_Agentic/experiments/retrieval_comparison_v2/` in PowerShell. The default input is the sibling frozen release `2.0-retrieval-frozen.1`. Membership comes from its ordered IDs and technical approval. The inherited case-level generation and clinical fields do not control selection.

## Completed experiments

Phase E supplied the tested evaluator and five-query smoke run. Phase F evaluated all 68 frozen queries with each of the four methods. All 272 executions succeeded and returned ten unique canonical sources. The offline checks covered 1,360 per-query metric values and the archived analysis verified 200 overall and subgroup metric cells. The five smoke queries have their own directory and contribute no additional observations to the full-run averages.

| Method | Recall@5 | Recall@10 | MRR@5 | MRR@10 | MAP@5 |
|---|---:|---:|---:|---:|---:|
| Dense BGE + FAISS | 0.8193 | 0.8551 | 0.8505 | 0.8523 | 0.7372 |
| BM25 | 0.6848 | 0.7031 | 0.6652 | 0.6676 | 0.5753 |
| Hybrid | 0.8232 | 0.8644 | 0.7843 | 0.7889 | 0.7019 |
| Hybrid with cross-encoder reranking | 0.8425 | 0.8978 | 0.9184 | 0.9208 | 0.7965 |

The full-precision results are in [comparison.csv](runs/phase_f/comparison.csv). The [run directory](runs/phase_f/) holds raw child and canonical rankings, checkpoints, per-query metrics and subgroup tables. The [results report](runs/phase_f/analysis/phase_f_results_report.md) and [verification report](runs/phase_f/analysis/verification_report.md) document the analysis and figures. Historical child-position scores and these canonical-source scores are not directly comparable. Phase F measured technical retrieval performance. Generation evaluation and qualified clinical review remain pending.

## Verify the archived experiments

Use a full-history clone of this repository. The pinned historical commit is an ancestor of the integrated main branch. For a shallow clone, fetch the full history first with `git fetch --unshallow origin`. Follow the environment setup below, then run these read-only checks from this directory. Materialization only creates the isolated input directory if it is absent.

```powershell
.\.venv\Scripts\python.exe -B artifacts.py --materialize
.\.venv\Scripts\python.exe -B verify_run.py --output smoke_validation
.\.venv\Scripts\python.exe -B verify_run.py --output runs\phase_f
@'
import hashlib, json
from pathlib import Path
root = Path("runs/phase_f")
analysis = root / "analysis"
spec = json.loads((analysis / "analysis_manifest.json").read_bytes())
files = {root / "manifest.json": spec["full_run_manifest_sha256"]}
files.update({analysis / k: v for k, v in spec["analysis_sha256"].items()})
files.update({Path(k): v for k, v in spec["source_sha256"].items()})
for path, expected in files.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit(f"Checksum mismatch for {path}")
print(f"Verified {len(files)} files against the analysis manifest.")
'@ | .\.venv\Scripts\python.exe -B -
```

## Local setup

This machine already had a working CPython 3.14.4 CPU stack and both public model snapshots. The experiment uses its own virtual environment with read access to those installed packages. No package installation or production environment change was necessary here.

```powershell
uv venv --python 3.14 --system-site-packages .venv
.\.venv\Scripts\python.exe -B artifacts.py --materialize
.\.venv\Scripts\python.exe -B -m unittest -v test_protocol
```

On a clean Windows x64 machine with Python 3.14.4, create the environment without `--system-site-packages` and install the pinned Windows CPU dependencies:

```powershell
uv venv --python 3.14 .venv
uv pip install --python .\.venv\Scripts\python.exe -r requirements-tested.txt
```

The tested lock records the installed distributions and their dependencies. Runtime manifests record the actual imported environment's package versions. Use the project checkout with the archived Git objects available. Materialization reads the four files from `a56c4197ceb192eddb8bbc37e2cd0611c34103c2:data/rag/`. It verifies bytes before publishing a new directory. Existing mismatched inputs stop the run. Keep the working-tree production index separate. All four verified files can also be copied byte-for-byte to another directory and passed with `--corpus`; verification remains mandatory.

If the public Hugging Face snapshots are absent, download these revisions once, outside benchmark timing, from the experiment environment. This command is unnecessary on the tested machine. It requests only the model, tokenizer and configuration files present in the recorded smoke snapshots.

```powershell
@'
import json
from pathlib import Path
from huggingface_hub import snapshot_download
models = json.loads(Path("smoke_validation/run_config.json").read_bytes())["model_snapshots"]
for model in models.values():
    snapshot_download(model["repo"], revision=model["revision"], allow_patterns=list(model["sha256"]))
'@ | .\.venv\Scripts\python.exe -B -
```

The runner itself uses locally resolved snapshots in offline mode. Its fixed device is CPU, with four PyTorch/FAISS threads. No API key, GPU, Qwen model or judge is required.

## Smoke run and resume

The five preselected questions and rationales are in [config.json](config.json). Use a new output directory to reproduce the smoke run, preserving the delivered technical artifacts:

```powershell
.\.venv\Scripts\python.exe -B run.py --smoke --methods dense bm25 hybrid hybrid_rerank --candidate-depth 30 --output runs\smoke
.\.venv\Scripts\python.exe -B run.py --smoke --methods dense bm25 hybrid hybrid_rerank --candidate-depth 30 --output runs\smoke --resume --retries 1
.\.venv\Scripts\python.exe -B verify_run.py --output runs\smoke
```

To inspect the supplied run without inference, use `verify_run.py --output smoke_validation`. Smoke mode supports `--query-ids EVAL_003 EVAL_011` or another explicit selection of at most five frozen IDs. Use `--methods` for a method subset, `--benchmark` for a frozen **directory**, and `--corpus` for a directory holding the four binary-verified inputs. This release accepts only candidate depth 30. Changed selections, code, model files, environment versions or input identities require separate output directories.

## Reproduce the full run in a new directory

```powershell
.\.venv\Scripts\python.exe -B run.py --full --methods dense bm25 hybrid hybrid_rerank --benchmark ..\golden_dataset_v2\frozen_retrieval_v2 --corpus inputs\historical --candidate-depth 30 --output runs\replication
```

This schedules 272 query-method pairs and 1,360 metric values. Append `--resume --retries 1` to the same command after interruption. Keep the archived Phase F run available for comparison.

## Ranking protocol

| Method | Child-level scoring |
|---|---|
| Dense | Encode the exact question with BGE, L2-normalize and search the archived FAISS inner-product index for 30 children. Preserve FAISS order, including its order for ties. |
| BM25 | Historical BM25Okapi and lowercase Unicode word-token regex. Use all indexed child texts. Stable descending raw-score sort preserves input order on ties, including all-zero token matches. |
| Hybrid | Collect both 30-child lists. Min-max normalize sparse scores over that branch's returned pool. When the range is ≤ 1e-6 the historical fallback is 1 for a positive score and 0 otherwise. Merge by child ID, use zero for a missing branch, and compute 0.7 × dense + (1 − 0.7) × normalized sparse. Stable descending sort preserves dense insertion order followed by sparse-only insertion order on ties. Retain 30. |
| Hybrid + reranking | The same 30 fused children, paired as [original question, child text], scored by the historical cross-encoder service and stably sorted by descending model score. |

Each method performs one candidate-generation pass per query. An unobserved branch score is recorded as JSON null; the zero contribution used inside fusion is distinct from an observed raw zero. No cache, filters, rewritten query, expansion or parent-text scoring is used. Raw stage lists are retained before parent formatting. Resolve each ranked child through the frozen metadata, check its parent and source, then keep the first occurrence of each canonical ID. Keep all unique sources for inspection. Top-10 is its prefix and top-5 is the top-10 prefix. Short lists receive no refill.

## Scores and denominators

For a successful query let G be its complete binary gold set. Recall@k is the count of unique hits through k divided by |G|. RR@k is 1/rank of the first hit through k, or zero. AP@5 sums precision at each hit through rank five and divides by **all |G|**. This historical convention applies even when |G| exceeds five. A successful empty or no-hit result scores zero. Missing positions of a short list earn no hits.

Arithmetic means across queries give Recall, MRR and MAP. Comparison tables use the common successful IDs across the selected methods; the category and annotation-complexity tables use the corresponding within-group intersection. Each row includes planned, successful, failed, unattempted and paired counts. No paired queries means blank aggregates. Only a full-mode run with all required pairs successful supports a full-benchmark comparison. Historical child-position scoring could spend several ranks on one canonical record, and historical incomplete-result policies differ. Treat the experiments as different protocols.

### Recovering an interrupted export

If the process stopped while writing summary files, the last published manifest may describe an earlier set of attempts. Preserve the original directory. To rebuild the summaries, copy only `run_config.json` and the complete `attempts/` directory into a new empty run directory, then use the same runner arguments with `--resume` and the new output path. This path validates the checkpoints, executes only unfinished pairs, and exports the latest records. Run `verify_run.py` on the new directory. Disregard setup and invocation timing in a summaries-only recovery; the actual measured per-pair latencies remain in the original checkpoints. A failed checkpoint checksum requires investigating the input bytes.

## Outputs and recovery

| Artifact | Contents |
|---|---|
| `run_config.json`, `manifest.json` | Release and code hashes, method and model identifiers, snapshot hashes, environment, selection, timing scope, output checksums. Each trace links to the run configuration by its digest. |
| `attempts/*.json` | Individually checksummed atomic checkpoints. A retry appends another attempt for the pair. A successful checkpoint is terminal. |
| `ranking_traces.jsonl` | One latest record per planned pair. Exact question, gold, branch and fused pools, raw child/parent/source IDs, component scores, unique rankings, cutoffs, latency and status. |
| `per_query_metrics.csv` | Five query-level values for successful retrievals; failures have empty metric cells and a recorded error. |
| `comparison.csv`, `category_metrics.csv`, `complexity_metrics.csv` | Paired macro comparisons and coverage, overall and by subgroup. Complexity is annotation-based. |
| `failure_analysis.jsonl`, `execution_summary.json` | Failed attempts, successful coverage, short rankings and measured times. An empty failure file means no failed attempt. |

The output lock prevents simultaneous writers. Resume verifies the configuration and existing checkpoint contents, reuses successes and retries unresolved pairs. A process stopped during a query may need to repeat that uncommitted pair. Summary exports are derived from checkpoints. Integrity or initialization errors stop execution and leave completed checkpoints intact; they are not scored as zeros. A per-query failure remains visible and yields a nonzero exit status if still unresolved. The directory `smoke_validation/` contains measured technical smoke artifacts only. Do not use its comparison table as a journal result.

