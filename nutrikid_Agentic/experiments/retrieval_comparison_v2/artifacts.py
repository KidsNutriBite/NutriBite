"""Verify the release before using any historical input. No indexing or retrieval."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import pickle
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
APP = HERE.parents[1]
BENCHMARK = HERE.parent / "golden_dataset_v2" / "frozen_retrieval_v2"
CORPUS = HERE / "inputs" / "historical"
CONFIG = json.loads((HERE / "config.json").read_bytes())
NAMES = ("rag_data.json", "faiss.index", "metadata.pkl", "dataset_hash.txt")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_keys)


def manifest(folder):
    path = folder / "retrieval_freeze_manifest.json"
    require(file_hash(path) == CONFIG["manifest_sha256"], "Frozen manifest checksum mismatch")
    spec = read(path)
    require(spec["release"] == CONFIG["release"] and spec["status"] == "frozen", "Invalid release")
    for name, digest in spec["checksums_sha256"].items():
        require(file_hash(folder / name) == digest, f"Frozen checksum mismatch: {name}")
    return spec


def materialize(folder, spec):
    hashes = spec["verified_git_artifacts"]
    if folder.exists():
        for name in NAMES:
            require(file_hash(folder / name) == hashes["data/rag/" + name]["sha256"],
                    f"Existing input differs: {name}")
        return
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        stage = Path(temp) / "historical"
        stage.mkdir()
        for name in NAMES:
            key = "data/rag/" + name
            ref = spec["corpus_revision"] + ":" + key
            data = subprocess.check_output(["git", "cat-file", "blob", ref], cwd=APP)
            require(sha(data) == hashes[key]["sha256"], f"Historical Git checksum mismatch: {key}")
            (stage / name).write_bytes(data)
        stage.rename(folder)


class PlainMetadata(pickle.Unpickler):
    def find_class(self, module, name):
        raise ValueError("Unexpected class in historical metadata")


def validate_gold(judgments, sources):
    require(isinstance(judgments, dict) and bool(judgments), "Missing positive qrels")
    for key, value in judgments.items():
        require(key in sources and type(value) is int and value == 1, f"Invalid qrel: {key}")


def prepare(benchmark, corpus):
    spec = manifest(benchmark)
    hashes = spec["verified_git_artifacts"]
    for name in NAMES:
        require(file_hash(corpus / name) == hashes["data/rag/" + name]["sha256"], f"Wrong input: {name}")
    sources = {r["id"] for r in read(corpus / "rag_data.json")}
    meta = PlainMetadata(io.BytesIO((corpus / "metadata.pkl").read_bytes())).load()
    with (corpus / "faiss.index").open("rb") as stream:
        require(struct.unpack("<4sIQ", stream.read(16)) == (b"IxFI", 384, 781), "Wrong FAISS header")
    require(meta["dataset_hash"] == (corpus / "dataset_hash.txt").read_text().strip()
            == spec["historical_dataset_hash"], "Wrong historical dataset hash")
    require(meta["config"] == spec["index_config"], "Wrong index configuration")
    children = meta["child_chunks"]
    parents = {p["id"]: p["source_id"] for p in meta["parent_chunks"]}
    require(len(sources) == len(parents) == len(meta["parent_chunks"]) == 558
            and set(parents.values()) == sources, "Invalid parent mapping")
    require(len(children) == len({c["id"] for c in children}) == 781
            and {c["source_id"] for c in children} == sources, "Invalid indexed children")
    for c in children:
        require(c["source_id"] == parents[c["parent_id"]], f"Invalid child mapping: {c['id']}")
    rows = read(benchmark / "retrieval_benchmark_frozen.json")["cases"]
    qrels = read(benchmark / "retrieval_qrels_frozen.json")
    cases = {r["id"]: r for r in rows}
    require(list(cases) == spec["ordered_frozen_case_ids"] and set(cases) == set(qrels)
            and len(rows) == len(cases) == 68 and not set(cases).intersection(spec["diagnostic_only_ids"]),
            "Invalid benchmark membership")
    for key, row in cases.items():
        gold = qrels[key]
        validate_gold(gold, sources)
        require(set(row["relevant_chunk_ids"]) == set(gold) and row["question"].strip(),
                f"Invalid case: {key}")
    require(sum(map(len, qrels.values())) == 135 and len(set().union(*qrels.values())) == 122,
            "Invalid total judgments or sources")
    return spec, cases, qrels, children, parents, sources


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, default=BENCHMARK)
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    parser.add_argument("--materialize", action="store_true")
    args = parser.parse_args()
    if args.materialize:
        materialize(args.corpus, manifest(args.benchmark))
    prepare(args.benchmark, args.corpus)
    print("Verified frozen release: 68 queries, 135 judgments, 122 relevant sources; 558 parents, 781 children.")

