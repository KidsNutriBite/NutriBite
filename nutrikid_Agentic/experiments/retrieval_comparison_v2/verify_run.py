"""Offline verification of completed exports. Does not execute any retrieval method."""
import argparse
import csv
import math
from pathlib import Path

from artifacts import BENCHMARK, CORPUS, file_hash, prepare, read, require, unique_keys
from run import validate_trace
from run_store import encoded
from scoring import aggregate, MEASURES, MACRO_NAMES, scores
import json


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify(folder, benchmark, corpus):
    _, cases, gold, children, parents, sources = prepare(benchmark, corpus)
    mappings = {c["id"]:(c["parent_id"],c["source_id"]) for c in children}
    manifest = read(folder / "manifest.json")
    config = read(folder / "run_config.json")
    require(manifest["configuration"] == config, "Configuration disagrees with manifest")
    for name, digest in manifest["checksums_sha256"].items():
        require(file_hash(folder / name) == digest, "Output checksum mismatch: " + name)
    records = [json.loads(line,object_pairs_hook=unique_keys) for line in
               (folder/"ranking_traces.jsonl").read_text(encoding="utf-8").splitlines()]
    metrics = csv_rows(folder/"per_query_metrics.csv")
    pairs = [(m,q) for m in config["methods"] for q in config["query_ids"]]
    require(len(records)==len(metrics)==len(pairs), "Wrong number of records")
    good = {}
    for r, line, (m,q) in zip(records,metrics,pairs):
        require((r["method"],r["query_id"]) == (line["method"],line["query_id"]) == (m,q),
                "Invalid method/query order")
        require(r["question"] == line["question"] == cases[q]["question"]
                and set(r["gold_source_ids"])==set(gold[q]) and line["status"]==r["status"],
                "Question, gold or status drift")
        if r["status"] == "failed":
            require(r["metrics"] is None and all(line[k]=="" for k in MEASURES) and r["error"],
                    "Failure treated as a score")
            continue
        require(r["status"]=="success", "Unknown execution status")
        ranking = validate_trace(r,mappings,parents,sources,config["config"]["candidate_depth"])
        require(r["unique_source_ranking"]==ranking and r["top5"]==ranking[:5] and r["top10"]==ranking[:10],
                "Canonical ranking drift")
        expected = scores(ranking[:10],gold[q])
        require(r["metrics"]==expected and all(float(line[k])==v for k,v in expected.items()),
                "Per-query score drift")
        d, s = r["dense_candidates"], r["sparse_candidates"]
        if s:
            high,low=s[0]["bm25_raw"],s[-1]["bm25_raw"]
            for item in s:
                raw=item["bm25_raw"]
                normalized=(raw-low)/(high-low) if high-low>1e-6 else float(raw>0)
                require(math.isclose(item["sparse_normalized"],normalized), "Sparse normalization drift")
        if m.startswith("hybrid"):
            # Reconstruct union in insertion order to verify stable ties and missing-branch zero handling.
            union={item["child_id"]:[item["dense_similarity"],0.0] for item in d}
            for item in s:
                union.setdefault(item["child_id"],[0.0,0.0])[1]=item["sparse_normalized"]
            alpha=config["config"]["dense_weight"]
            fused={key:alpha*a+(1-alpha)*b for key,(a,b) in union.items()}
            expected_ids=sorted(fused,key=fused.get,reverse=True)[:config["config"]["candidate_depth"]]
            require(expected_ids==[x["child_id"] for x in r["fused_pool"]], "Fusion order drift")
            require(all(x["hybrid_score"]==fused[x["child_id"]] for x in r["fused_pool"]), "Fusion score drift")
        good[m,q]=r
    for q in config["query_ids"]:
        h=good.get(("hybrid",q))
        hr=good.get(("hybrid_rerank",q))
        if h and hr:
            require(h["fused_pool"]==hr["fused_pool"], "Reranker used a different candidate pool")
        for variant in [entry for entry in (h,hr) if entry]:
            for method,stage,score in [("dense","dense_candidates","dense_similarity"),
                                       ("bm25","sparse_candidates","bm25_raw")]:
                if (method,q) in good:
                    def observed(record):
                        return [(x["child_id"],x[score]) for x in record[stage]]
                    require(observed(good[method,q])==observed(variant), "Retrieval branch changed across methods")
    table,paired=aggregate(records,config["methods"],config["query_ids"])
    exported=csv_rows(folder/"comparison.csv")
    require(len(exported)==len(table), "Comparison row count")
    for actual,expected in zip(exported,table):
        for k,v in expected.items():
            require(actual[k]==str(v), "Aggregate drift: "+k)
    summary=read(folder/"execution_summary.json")
    require(summary==manifest["summary"] and summary["paired_query_ids"]==paired and
            summary["successful_pairs"]==len(good) and summary["metric_values"]==5*len(good),"Coverage drift")
    print(f"Verified {len(records)} traces, {5*len(good)} observed metric values and {len(paired)} paired queries.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--benchmark",default=BENCHMARK,type=Path)
    p.add_argument("--corpus",default=CORPUS,type=Path)
    args=p.parse_args()
    verify(args.output,args.benchmark,args.corpus)

