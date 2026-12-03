"""Fixed-depth adapter around the verified historical child-level services."""
import hashlib
import math
import os
import sys
from pathlib import Path

from artifacts import APP, CONFIG, file_hash, require

# Git blob identities of the historical algorithm implementations.
BLOBS = {"base": "f4c5e3f81bb13c03b511a72f81b2920c4f8e51b4",
         "embedding_service": "8f05c78670a1c2fc50b49f8b37ff6d88e6488fcd",
         "bm25_service": "bf20c1e4f298a45d82bba23bdd9822de3d3dc3c0",
         "fusion_service": "d84b38c7b2c528a15075e6c5aa2d7804f2d2cfde",
         "reranker_service": "0a6672d10de94a5f6e465d931e14d36e7737d241"}


def verify_services():
    for module, expected in BLOBS.items():
        data = (APP / "rag" / "services" / (module + ".py")).read_bytes().replace(b"\r\n", b"\n")
        hdr = f"blob {len(data)}\0".encode()
        require(hashlib.sha1(hdr + data).hexdigest() == expected, f"Historical service drift: {module}")


def model_files(methods):
    from huggingface_hub import snapshot_download
    needed = []
    if set(methods) - {"bm25"}:
        needed.append("dense")
    if "hybrid_rerank" in methods:
        needed.append("reranker")
    paths, snapshots = {}, {}
    for role in needed:
        spec = CONFIG["models"][role]
        path = Path(snapshot_download(spec["repo"], revision=spec["revision"], local_files_only=True))
        files = {f.relative_to(path).as_posix(): file_hash(f) for f in sorted(path.rglob("*")) if f.is_file()}
        require("model.safetensors" in files, f"Missing local model weights: {role}")
        paths[role] = path
        snapshots[role] = dict(**spec, sha256=files)
    return paths, snapshots


class Adapter:
    def __init__(self, corpus, children, methods, paths):
        verify_services()
        sys.path.insert(0, str(APP))
        import faiss
        import torch
        from rag.services.bm25_service import BM25Service
        from rag.services.embedding_service import EmbeddingService
        from rag.services.fusion_service import FusionService
        from rag.services.reranker_service import RerankerService

        torch.manual_seed(CONFIG["seed"])
        torch.set_num_threads(CONFIG["threads"])
        faiss.omp_set_num_threads(CONFIG["threads"])
        self.children = children
        self.depth = CONFIG["candidate_depth"]
        self.fusion = FusionService()
        if set(methods) - {"dense"}:
            self.bm25 = BM25Service(children)
        if "dense" in paths:
            from sentence_transformers import SentenceTransformer
            self.index = faiss.read_index(str(corpus / "faiss.index"))
            require(self.index.metric_type == faiss.METRIC_INNER_PRODUCT and
                    self.index.ntotal == len(children) and self.index.d == 384, "Wrong dense index")
            self.encoder = EmbeddingService()
            self.encoder.model = SentenceTransformer(str(paths["dense"]), device=CONFIG["device"],
                                                     local_files_only=True)
        if "reranker" in paths:
            from sentence_transformers import CrossEncoder
            self.reranker = RerankerService()
            self.reranker.model = CrossEncoder(str(paths["reranker"]), device=CONFIG["device"],
                                               local_files_only=True)

    def dense(self, query):
        vector = self.encoder.encode_query(query)
        values, indices = self.index.search(vector, self.depth)
        results = []
        for value, idx in zip(values[0], indices[0]):
            if idx == -1:
                continue
            require(0 <= idx < len(self.children), "Index returned unknown child position")
            results.append(dict(self.children[idx], dense_score=float(value)))
        return results

    def retrieve(self, method, query):
        require(method in CONFIG["methods"], "Unknown method")
        dense = self.dense(query) if method != "bm25" else []
        sparse = self.bm25.retrieve(query, top_k=self.depth) if method != "dense" else []
        hybrid = method in ("hybrid", "hybrid_rerank")
        if hybrid:
            fused = self.fusion.fuse_results(dense, sparse, alpha=CONFIG["dense_weight"])[:self.depth]
            ranked = self.reranker.rerank(query, fused, top_k=self.depth) if method == "hybrid_rerank" else fused
        else:
            fused = []
            ranked = dense if method == "dense" else sparse

        dense_scores = {r["id"]: r["dense_score"] for r in dense}
        raw_bm25 = {r["id"]: r["bm25_score"] for r in sparse}
        normalized = {r["id"]: r["score"] for r in sparse}
        fused_scores = {r["id"]: r["score"] for r in fused}

        def trace(rows):
            out = []
            for rank, r in enumerate(rows, 1):
                child = r["id"]
                values = dict(dense_similarity=dense_scores.get(child), bm25_raw=raw_bm25.get(child),
                              sparse_normalized=normalized.get(child), hybrid_score=fused_scores.get(child),
                              cross_encoder_score=r.get("rerank_score"))
                require(all(x is None or math.isfinite(x) for x in values.values()), "Nonfinite retrieval score")
                out.append(dict(rank=rank, child_id=child, parent_id=r["parent_id"],
                                source_id=r["source_id"], **values))
            return out
        return dict(dense_candidates=trace(dense), sparse_candidates=trace(sparse),
                    fused_pool=trace(fused), ranked_children=trace(ranked))

