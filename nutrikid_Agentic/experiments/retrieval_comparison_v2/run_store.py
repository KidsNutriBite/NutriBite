"""Atomic per-attempt checkpoints and regenerated human-readable exports."""
import csv
import io
import json
import os
from pathlib import Path
from statistics import fmean
import tempfile

from artifacts import file_hash, read, require, sha
from scoring import aggregate, MACRO_NAMES, MEASURES


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False).encode("utf-8")


def atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def put(path, value):
    atomic(path, json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2).encode() + b"\n")


def csv_file(path, rows, fields):
    target = io.StringIO(newline="")
    writer = csv.DictWriter(target, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    atomic(path, target.getvalue().encode("utf-8"))


def jsonl(path, records):
    atomic(path, b"".join(encoded(r) + b"\n" for r in records))


class Checkpoints:
    """One writer holds the run directory lock. Each successful pair is terminal."""
    def __init__(self, folder, identity, resume):
        self.folder = folder
        self.config_id = sha(encoded(identity))
        plan = folder / "run_config.json"
        if plan.exists():
            require(resume, "Existing run: explicitly request --resume")
            require(read(plan) == identity, "Incompatible resume configuration, models, environment or inputs")
        else:
            require(not any(p.name != ".run.lock" for p in folder.iterdir()), "Output directory must be empty")
            put(plan, identity)
        self.dir = folder / "attempts"
        self.dir.mkdir(exist_ok=True)
        self.history = {}
        for path in sorted(self.dir.glob("*.json")):
            obj = read(path)
            row = obj["record"]
            require(sha(encoded(row)) == obj["sha256"] and row["config_id"] == self.config_id,
                    f"Invalid checkpoint checksum/config: {path.name}")
            self._check(row, path)
            self.history.setdefault((row["method"], row["query_id"]), []).append(row)

    def _check(self, row, path):
        key = (row["method"], row["query_id"])
        older = self.history.get(key, [])
        require(row["attempt"] == len(older) + 1 and not any(r["status"] == "success" for r in older),
                f"Invalid attempt chronology: {key}")
        require(path.name == self.name(row) and row["status"] in ("success", "failed"),
                "Invalid checkpoint identity/status")

    @staticmethod
    def name(row):
        return f"{row['query_id']}.{row['method']}.{row['attempt']:06d}.json"

    def save(self, row):
        row["config_id"] = self.config_id
        path = self.dir / self.name(row)
        self._check(row, path)
        require(not path.exists(), f"Checkpoint already exists: {path.name}")
        put(path, {"record": row, "sha256": sha(encoded(row))})
        self.history.setdefault((row["method"], row["query_id"]), []).append(row)

    def pending(self, method, query_id):
        history = self.history.get((method, query_id), [])
        return not history or history[-1]["status"] != "success"


def export(folder, latest, history, identity, elapsed, setup, config_id):
    methods, ids = identity["methods"], identity["query_ids"]
    lines = []
    for r in latest:
        line = {k: r[k] for k in ("query_id","question","method","category","annotation_complexity","status",
                                  "attempt","latency_ms","error")}
        if r["status"] == "success":
            line.update(r["metrics"], unique_count=len(r["top10"]), raw_count=len(r["ranked_children"]))
        lines.append(line)
    jsonl(folder / "ranking_traces.jsonl", latest)
    csv_file(folder / "per_query_metrics.csv", lines, ["query_id","question","method","category",
             "annotation_complexity","status","attempt","latency_ms","raw_count","unique_count",*MEASURES,"error"])
    table, paired = aggregate(latest, methods, ids)
    fields = ["method","planned","successful","failed","unattempted","paired_denominator",*MACRO_NAMES]
    csv_file(folder / "comparison.csv", table, fields)
    for field, filename in [("category","category_metrics.csv"), ("annotation_complexity","complexity_metrics.csv")]:
        groups = {}
        for row in latest:
            groups.setdefault(row[field], set()).add(row["query_id"])
        rows = []
        for value, group in sorted(groups.items()):
            partial, _ = aggregate(latest, methods, [q for q in ids if q in group])
            rows.extend({field:value, **r} for r in partial)
        csv_file(folder / filename, rows, [field,*fields])
    failures = [r for attempts in history.values() for r in attempts if r["status"] == "failed"]
    jsonl(folder / "failure_analysis.jsonl", failures)
    good = [r for r in latest if r["status"] == "success"]
    summary = dict(mode=identity["mode"], requested_pairs=len(methods)*len(ids), successful_pairs=len(good),
                   metric_values=5*len(good), short_successes=sum(len(r["top10"])<10 for r in good),
                   failed_attempts=len(failures), paired_query_ids=paired, common_paired_count=len(paired),
                   complete_across_selected_methods=len(paired)==len(ids),
                   latest_execution_seconds=elapsed, model_and_index_setup_seconds=setup,
                   mean_retrieval_latency_ms_by_method={m:fmean(r["latency_ms"] for r in good if r["method"]==m)
                   for m in methods if any(r["method"]==m for r in good)})
    put(folder / "execution_summary.json", summary)
    paths = ["run_config.json","execution_summary.json","ranking_traces.jsonl","per_query_metrics.csv",
             "comparison.csv","category_metrics.csv","complexity_metrics.csv","failure_analysis.jsonl"]
    paths.extend(p.relative_to(folder).as_posix() for p in sorted((folder/"attempts").glob("*.json")))
    put(folder / "manifest.json", dict(config_id=config_id, configuration=identity, summary=summary,
        checksums_sha256={n:file_hash(folder/n) for n in paths},
        latency_scope="Wall ms per query/method: query encoding when applicable through final child scoring; excludes setup, canonical mapping, metrics and I/O.",
        timing_scope="Execution seconds from runner entry through validated attempts, before summary export; includes input/model checks and setup."))
    return summary

