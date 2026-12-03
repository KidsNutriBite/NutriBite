"""Independent offline scoring, subgroup verification and query-level diagnostics for Phase F."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import json
from math import isclose
from pathlib import Path
from statistics import mean

from artifacts import BENCHMARK, CORPUS, prepare, require, read, sha
from run_store import encoded

METHODS=("dense","bm25","hybrid","hybrid_rerank")
METRICS=("Recall@5","Recall@10","MRR@5","MRR@10","MAP@5")
FIELDS=("recall_at_5","recall_at_10","rr_at_5","rr_at_10","ap_at_5")


def values(ranking, gold):
    """Exact rational arithmetic, independent of the evaluator's metric functions."""
    first=next((pos for pos,s in enumerate(ranking,1) if s in gold),None)
    recalls=[Fraction(len(set(ranking[:k]) & gold),len(gold)) for k in (5,10)]
    reciprocal=[Fraction(1,first) if first is not None and first<=k else Fraction(0) for k in (5,10)]
    ap=sum((Fraction(len(set(ranking[:i]) & gold),i) for i,s in enumerate(ranking[:5],1) if s in gold),
           Fraction(0))/len(gold)
    return dict(zip(METRICS,recalls+reciprocal+[ap]))


def rows(path):
    with path.open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream))


def save_csv(path, data, columns):
    with path.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=columns)
        writer.writeheader()
        writer.writerows(data)


def check_number(observed,expected):
    require(isclose(float(observed),float(expected),abs_tol=1e-14,rel_tol=1e-14),
            f"Numeric mismatch: {observed} vs {expected}")


def analyze(folder):
    _,cases,qrels,children,_,_=prepare(BENCHMARK,CORPUS)
    cm={c["id"]:c for c in children}
    cfg=read(folder/"run_config.json")
    require(cfg["mode"]=="full" and list(cases)==cfg["query_ids"] and list(METHODS)==cfg["methods"],
            "Expected complete four-method Phase F plan")
    records=[json.loads(l) for l in (folder/"ranking_traces.jsonl").read_text(encoding="utf-8").splitlines()]
    pairs={(m,i) for m in METHODS for i in cases}
    index={(r["method"],r["query_id"]):r for r in records}
    require(len(index)==len(records)==len(pairs) and set(index)==pairs,"Invalid planned pairs")
    checkpoints={}
    for p in sorted((folder/"attempts").glob("*.json")):
        obj=read(p); r=obj["record"]
        require(sha(encoded(r))==obj["sha256"],"Attempt digest mismatch")
        key=r["method"],r["query_id"]
        require(key in pairs and r["attempt"]==len(checkpoints.get(key,[]))+1,"Invalid retry history")
        checkpoints.setdefault(key,[]).append(r)
    require(all(checkpoints[k][-1]==index[k] for k in pairs),"Checkpoint/export mismatch")
    expected={};misses=[];ceilings=[];deltas=[]
    short=[]
    for key,r in index.items():
        m,i=key;gold=set(qrels[i])
        require(cases[i]["question"]==r["question"] and list(qrels[i])==r["gold_source_ids"],
                "Frozen question/gold drift")
        if r["status"]!="success":
            require(r["status"]=="failed" and r["metrics"] is None and r["error"],"Invalid failed result")
            continue
        ranked=[]
        for child in r["ranked_children"]:
            src=cm[child["child_id"]]["source_id"]
            require(src==child["source_id"] and cm[child["child_id"]]["parent_id"]==child["parent_id"],
                    "Trace mapping mismatch")
            if src not in ranked:
                ranked.append(src)
        require(ranked==r["unique_source_ranking"] and ranked[:10]==r["top10"] and ranked[:5]==r["top5"],
                "Rank prefix mismatch")
        if len(ranked)<10:
            short.append(key)
        expected[key]=values(ranked,gold)
        for metric,field in zip(METRICS,FIELDS):
            check_number(r["metrics"][field],expected[key][metric])
        if not set(ranked[:5]) & gold:
            rank=next((n for n,s in enumerate(ranked,1) if s in gold),None)
            misses.append(dict(method=m,query_id=i,question=r["question"],category=r["category"],
                               gold_source_ids=" | ".join(qrels[i]),first_gold_rank_in_unique_pool=rank,
                               miss_at_5=True,miss_at_10=not bool(set(ranked[:10]) & gold),
                               first_returned_source=ranked[0] if ranked else None))
    paired=[i for i in cases if all((m,i) in expected for m in METHODS)]
    verified_cells=0
    for name,group in [("comparison.csv",None),("category_metrics.csv","category"),("complexity_metrics.csv","annotation_complexity")]:
        data=rows(folder/name)
        groups={cases[i][group] for i in cases} if group else {None}
        keys=[(r[group] if group else None,r["method"]) for r in data]
        require(len(keys)==len(set(keys)) and set(keys)=={(g,m) for g in groups for m in METHODS},"Subgroup rows")
        for row in data:
            relevant=[i for i in cases if not group or cases[i][group]==row[group]]
            common=[i for i in relevant if i in paired]; m=row["method"]
            successful=sum((m,i) in expected for i in relevant)
            require((int(row["planned"]),int(row["successful"]),int(row["failed"]),
                     int(row["unattempted"]),int(row["paired_denominator"]))==
                    (len(relevant),successful,len(relevant)-successful,0,len(common)), "Subgroup coverage")
            for metric in METRICS:
                if common:
                    check_number(row[metric],mean(expected[m,i][metric] for i in common));verified_cells+=1
                else:
                    require(row[metric]=="","No common observations")
    for i,r in cases.items():
        n=len(qrels[i])
        if n>5:
            row=dict(query_id=i,question=r["question"],gold_count=n,max_recall_at_5=min(5,n)/n,
                     max_recall_at_10=min(10,n)/n)
            for m in METHODS:
                for k in [5,10]:
                    row[f"{m}_recall_at_{k}"]=float(expected[m,i][f"Recall@{k}"]) if (m,i) in expected else None
            ceilings.append(row)
        if ("hybrid",i) not in expected or ("hybrid_rerank",i) not in expected:
            continue
        before=index["hybrid",i];after=index["hybrid_rerank",i]
        diff={metric:expected["hybrid_rerank",i][metric]-expected["hybrid",i][metric] for metric in METRICS}
        pos=any(x>0 for x in diff.values());neg=any(x<0 for x in diff.values())
        label="mixed" if pos and neg else "improved" if pos else "worsened" if neg else "unchanged"
        def hit_ranks(row):
            return "|".join(str(n) for n,s in enumerate(row["top10"],1) if s in qrels[i])
        deltas.append(dict(query_id=i,question=r["question"],category=r["category"],classification=label,
                           hybrid_gold_ranks_at_10=hit_ranks(before),reranked_gold_ranks_at_10=hit_ranks(after),
                           **{k:float(v) for k,v in diff.items()}))
    dest=folder/"analysis";dest.mkdir(exist_ok=True)
    save_csv(dest/"no_hit_queries.csv",misses,["method","query_id","question","category","gold_source_ids",
             "first_gold_rank_in_unique_pool","miss_at_5","miss_at_10","first_returned_source"])
    save_csv(dest/"reranking_query_deltas.csv",deltas,["query_id","question","category","classification",
             "hybrid_gold_ranks_at_10","reranked_gold_ranks_at_10",*METRICS])
    if ceilings:
        save_csv(dest/"large_gold_sets.csv",ceilings,list(ceilings[0]))
    pairs_to_compare=[("hybrid","dense"),("hybrid","bm25"),("hybrid_rerank","hybrid")]
    delta_table=[dict(method=a,baseline=b,**{k:float(mean(expected[a,i][k]-expected[b,i][k]
                 for i in paired)) if paired else None for k in METRICS}) for a,b in pairs_to_compare]
    save_csv(dest/"method_deltas.csv",delta_table,["method","baseline",*METRICS])
    totals=dict(planned=len(records),successful=len(expected),metrics=5*len(expected),paired=len(paired),
                checkpoints=sum(map(len,checkpoints.values())),verified_aggregate_cells=verified_cells,
                short_rankings=short,reranking=dict(Counter(r["classification"] for r in deltas)),
                misses_by_method={m:{"top5":sum(r["method"]==m for r in misses),
                "top10":sum(r["method"]==m and r["miss_at_10"] for r in misses)} for m in METHODS},
                per_metric_reranking={k:{"up":sum(r[k]>0 for r in deltas),"equal":sum(r[k]==0 for r in deltas),
                "down":sum(r[k]<0 for r in deltas)} for k in METRICS})
    (dest/"diagnostic_counts.json").write_text(json.dumps(totals,indent=2)+"\n",encoding="utf8")
    print(json.dumps(totals,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=Path(__file__).resolve().parent/"runs"/"phase_f")
    analyze(p.parse_args().output)

