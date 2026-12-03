"""Canonical-source ranking, query-level scores and paired macro summaries."""
from statistics import fmean

from artifacts import require

MEASURES = ("recall_at_5", "recall_at_10", "rr_at_5", "rr_at_10", "ap_at_5")
MACRO_NAMES = ("Recall@5", "Recall@10", "MRR@5", "MRR@10", "MAP@5")


def canonical_ranking(ranked_children, child_map, parents, sources):
    seen = {}
    for row in ranked_children:
        cid = row["child_id"]
        pid = row["parent_id"]
        sid = row["source_id"]
        require(cid in child_map and child_map[cid] == (pid, sid) and sid in sources
                and parents.get(pid) == sid, f"Inconsistent canonical mapping for {cid}")
        seen.setdefault(sid, None)
    return list(seen)


def scores(ranking, gold):
    require(bool(gold), "Cannot score an empty gold set")
    require(len(ranking) == len(set(ranking)), "Canonical ranking must be unique")
    hits = [rank for rank, source in enumerate(ranking[:10], 1) if source in gold]
    first = hits[0] if hits else None
    hits5 = [rank for rank in hits if rank <= 5]
    return dict(zip(MEASURES, (len(hits5) / len(gold), len(hits) / len(gold),
                               1 / first if hits5 else 0.0, 1 / first if hits else 0.0,
                               sum(n / rank for n, rank in enumerate(hits5, 1)) / len(gold))))


def aggregate(results, methods, query_ids):
    """Main comparison always uses the intersection; coverage includes unattempted queries."""
    indexed = {(r["method"], r["query_id"]): r for r in results}
    require(len(indexed) == len(results), "Duplicate method/query results")
    good = {m: {q for q in query_ids if indexed.get((m, q), {}).get("status") == "success"}
            for m in methods}
    paired = [q for q in query_ids if all(q in good[m] for m in methods)]
    table = []
    for m in methods:
        failures = sum(indexed.get((m, q), {}).get("status") == "failed" for q in query_ids)
        row = dict(method=m, planned=len(query_ids), successful=len(good[m]), failed=failures,
                   unattempted=len(query_ids)-len(good[m])-failures, paired_denominator=len(paired))
        if paired:
            row.update({name: fmean(indexed[m, q]["metrics"][key] for q in paired)
                        for key, name in zip(MEASURES, MACRO_NAMES)})
        table.append(row)
    return table, paired

