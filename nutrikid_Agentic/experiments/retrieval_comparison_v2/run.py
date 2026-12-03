"""Execute the frozen technical retrieval protocol. Full runs require explicit --full."""
import argparse
from datetime import datetime, timezone
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import sys
import time

from filelock import FileLock

from artifacts import BENCHMARK, CONFIG, CORPUS, HERE, file_hash, prepare, read, require
from retrieval import Adapter, BLOBS, model_files, verify_services
from run_store import Checkpoints, export
from scoring import canonical_ranking, scores


def validate_trace(r, mappings, parents, sources, depth):
    method = r["method"]
    for field in ("dense_candidates","sparse_candidates","fused_pool","ranked_children"):
        stage = r[field]
        require(len(stage) <= depth and len({v["child_id"] for v in stage}) == len(stage),
                f"Invalid pool size or duplicate child: {field}")
        require([v["rank"] for v in stage] == list(range(1,len(stage)+1)), "Invalid child ranks")
        canonical_ranking(stage, mappings, parents, sources)
    stages = ((r["dense_candidates"],"dense_similarity"),(r["sparse_candidates"],"bm25_raw"),
              (r["fused_pool"],"hybrid_score"))
    for stage, key in stages:
        vals = [v[key] for v in stage]
        require(all(x is not None for x in vals) and vals == sorted(vals, reverse=True), "Invalid "+key)
    require(all(v["sparse_normalized"] is not None for v in r["sparse_candidates"]), "Missing BM25 normalization")
    raw = r["ranked_children"]
    if method == "hybrid_rerank":
        vals = [v["cross_encoder_score"] for v in raw]
        require(all(x is not None for x in vals) and vals == sorted(vals,reverse=True), "Invalid rerank scores")
        require({v["child_id"] for v in raw} == {v["child_id"] for v in r["fused_pool"]}, "Rerank pool changed")
    else:
        stage = {"dense":"dense_candidates","bm25":"sparse_candidates","hybrid":"fused_pool"}[method]
        require(raw == r[stage], "Unexpected final child order")
    return canonical_ranking(raw, mappings, parents, sources)


def attempt(adapter, method, case, gold, mappings, parents, sources, number, depth):
    row = dict(query_id=case["id"], question=case["question"], gold_source_ids=list(gold),
               category=case["category"], annotation_complexity=case["annotation_complexity"],
               method=method, attempt=number, utc=datetime.now(timezone.utc).isoformat(),
               candidate_depth=depth, metrics=None, error=None)
    start = time.perf_counter()
    try:
        stages = adapter.retrieve(method, case["question"])
        row["latency_ms"] = (time.perf_counter()-start)*1000
        row.update(stages)
        ranking = validate_trace(row, mappings, parents, sources, depth)
        row.update(status="success", unique_source_ranking=ranking, top5=ranking[:5], top10=ranking[:10],
                   metrics=scores(ranking[:10], gold), candidate_counts={k:len(v) for k,v in stages.items()})
    except Exception as exc:
        row.setdefault("latency_ms", (time.perf_counter()-start)*1000)
        row.update(status="failed", metrics=None, error=f"{type(exc).__name__}: {exc}")
    return row


def selection(args, cases):
    require(args.candidate_depth == CONFIG["candidate_depth"], "This protocol requires depth 30")
    require(len(set(args.methods)) == len(args.methods), "Duplicate methods")
    require(args.retries >= 0, "Retries cannot be negative")
    if args.full:
        require(args.query_ids is None, "Explicit query IDs apply only to smoke tests")
        return list(cases)
    ids = args.query_ids or list(CONFIG["smoke_cases"])
    require(1 <= len(ids) <= 5 and len(set(ids)) == len(ids) and set(ids) <= set(cases),
            "Select 1–5 distinct frozen smoke IDs")
    return ids


def execute(args):
    start = time.perf_counter()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    spec, cases, qrels, children, parents, sources = prepare(args.benchmark, args.corpus)
    ids = selection(args, cases)
    verify_services()
    paths, models = model_files(args.methods)
    deps = {}
    for line in (HERE/"requirements-tested.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            name, _ = line.split("==")
            deps[name] = metadata.version(name)
    identity = dict(mode="full" if args.full else "technical_smoke_only", config=CONFIG,
        methods=args.methods, query_ids=ids, frozen_release=spec["release"], corpus_revision=spec["corpus_revision"],
        input_sha256={k:v["sha256"] for k,v in spec["verified_git_artifacts"].items() if k.startswith("data/rag/")},
        benchmark_sha256=spec["checksums_sha256"], model_snapshots=models, service_git_blobs=BLOBS,
        implementation_sha256={n:file_hash(HERE/n) for n in ["artifacts.py","retrieval.py","scoring.py",
                              "run_store.py","run.py","requirements-tested.txt","config.json"]},
        dependencies=deps, python=platform.python_version(), platform=platform.platform(),
        logical_processors=os.cpu_count(), machine=platform.machine(), processor=platform.processor())
    mapping = {c["id"]:(c["parent_id"],c["source_id"]) for c in children}
    folder = args.output.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    with FileLock(str(folder/".run.lock"),timeout=0):
        store = Checkpoints(folder, identity, args.resume)
        jobs = [(m,q) for m in args.methods for q in ids]
        require(set(store.history) <= set(jobs), "Unknown checkpoint method/query")
        for (m,q), records in store.history.items():
            for row in records:
                require(row["question"] == cases[q]["question"] and row["gold_source_ids"] == list(qrels[q]),
                        "Checkpoint query/gold mismatch")
                if row["status"] == "success":
                    ranking = validate_trace(row, mapping, parents, sources, args.candidate_depth)
                    require(row["top5"] == ranking[:5] and row["top10"] == ranking[:10]
                            and row["unique_source_ranking"] == ranking
                            and row["metrics"] == scores(ranking[:10], qrels[q]), "Invalid checkpoint ranking/metrics")
        pending = [(m,q) for m,q in jobs if store.pending(m,q)]
        if not pending and (folder/"manifest.json").exists():
            prior = read(folder/"manifest.json")
            require(prior["config_id"] == store.config_id and all(file_hash(folder/n)==h
                    for n,h in prior["checksums_sha256"].items()), "Existing output checksum mismatch")
            print(f"Resume verified: {len(jobs)} successful pairs; zero retrieval calls.")
            return 0
        t = time.perf_counter()
        adapter = Adapter(args.corpus,children,args.methods,paths) if pending else None
        setup = time.perf_counter()-t
        for m,q in pending:
            for _ in range(args.retries+1):
                number = 1 + len(store.history.get((m,q),[]))
                row = attempt(adapter,m,cases[q],qrels[q],mapping,parents,sources,number,args.candidate_depth)
                store.save(row)
                print(f"{m} {q} attempt {number}: {row['status']}",flush=True)
                if row["status"] == "success":
                    break
        latest = [store.history[job][-1] for job in jobs]
        summary = export(folder,latest,store.history,identity,time.perf_counter()-start,setup,store.config_id)
        print(json.dumps(summary,indent=2))
        return 0 if summary["complete_across_selected_methods"] else 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke",action="store_true")
    mode.add_argument("--full",action="store_true")
    p.add_argument("--methods",nargs="+",choices=CONFIG["methods"],default=CONFIG["methods"])
    p.add_argument("--benchmark",type=Path,default=BENCHMARK,help="Frozen release directory")
    p.add_argument("--corpus",type=Path,default=CORPUS)
    p.add_argument("--candidate-depth",type=int,default=30)
    p.add_argument("--query-ids",nargs="+")
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--resume",action="store_true")
    p.add_argument("--retries",type=int,default=0,help="Additional attempts per failed pair in this invocation")
    sys.exit(execute(p.parse_args()))

