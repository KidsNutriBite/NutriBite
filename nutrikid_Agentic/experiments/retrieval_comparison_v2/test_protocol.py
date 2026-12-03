import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from artifacts import CONFIG, validate_gold
from retrieval import Adapter, verify_services
from run import attempt, selection, validate_trace
from run_store import Checkpoints
from scoring import aggregate, canonical_ranking, scores


class MetricTests(unittest.TestCase):
    def test_first(self):
        self.assertEqual(set(scores(["A"],{"A"}).values()),{1.0})

    def test_later_than_five(self):
        r = scores(list("12345A"),{"A"})
        self.assertEqual((r["rr_at_5"],r["rr_at_10"],r["recall_at_10"],r["ap_at_5"]),(0,1/6,1,0))

    def test_miss(self):
        self.assertEqual(set(scores(["B"],{"A"}).values()),{0.0})

    def test_manual_example(self):
        r = scores(list("XAYBZ"),set("ABC"))
        self.assertEqual((r["recall_at_5"],r["rr_at_5"],r["ap_at_5"]),(2/3,1/2,1/3))

    def test_six_gold(self):
        self.assertEqual(scores(list("ABCDE"),set("ABCDEF"))["ap_at_5"],5/6)

    def test_eleven_gold(self):
        r = scores(list("ABCDEFGHIJ"),set("ABCDEFGHIJK"))
        self.assertEqual((r["recall_at_5"],r["recall_at_10"],r["ap_at_5"]),(5/11,10/11,5/11))

    def test_short(self):
        r = scores(["X","A"],{"A","B"})
        self.assertEqual((r["recall_at_10"],r["rr_at_10"],r["ap_at_5"]),(0.5,0.5,0.25))

    def test_empty(self):
        self.assertEqual(set(scores([],{"A"}).values()),{0.0})

    def test_invalid_gold(self):
        for bad in ({},{"A":0},{"A":True},{"B":1},{"A":1.0}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_gold(bad,{"A"})
        with self.assertRaises(ValueError):
            scores([],set())

    def test_paired_vs_full(self):
        def row(m,q,s):
            return dict(method=m,query_id=q,status="failed" if s is None else "success",
                        metrics=None if s is None else scores(s,{"A"}))
        rows=[row("m","1",["A"]),row("m","2",[]),row("n","1",[]),row("n","2",None)]
        table, paired = aggregate(rows,["m","n"],["1","2"])
        self.assertEqual(paired,["1"])
        self.assertEqual((table[0]["MAP@5"],table[1]["MAP@5"],table[1]["successful"]),(1,0,1))
        self.assertEqual(aggregate(rows,["m"],["1","2"])[0][0]["MRR@5"],0.5)

    def test_no_paired_denominator(self):
        table, paired = aggregate([],["dense"],["q"])
        self.assertEqual(paired,[])
        self.assertNotIn("MAP@5",table[0])
        self.assertEqual(table[0]["unattempted"],1)


def mapped(sequence):
    rows = [dict(child_id=str(i),parent_id=v+"p",source_id=v) for i,v in enumerate(sequence)]
    child_map = {r["child_id"]:(r["parent_id"],r["source_id"]) for r in rows}
    return rows, child_map, {v+"p":v for v in sequence}, set(sequence)


class RankingTests(unittest.TestCase):
    def test_duplicate_children(self):
        self.assertEqual(canonical_ranking(*mapped("AABA")),["A","B"])

    def test_duplicate_before_hit(self):
        ranking = canonical_ranking(*mapped("XXXXXA"))
        self.assertEqual(scores(ranking,{"A"})["rr_at_5"],0.5)

    def test_missing_source_mapping_even_after_cutoff(self):
        rows, child_map, parents, sources = mapped("ABCDEFGHIJK")
        rows[-1]["source_id"] = "Z"
        with self.assertRaises(ValueError):
            canonical_ranking(rows,child_map,parents,sources)
        rows[-1]["source_id"]="K"
        del parents["Kp"]
        with self.assertRaises(ValueError):
            canonical_ranking(rows,child_map,parents,sources)

    def test_prefix(self):
        ranking=canonical_ranking(*mapped("AAAAABCDEFGHIJK"))
        self.assertEqual(ranking[:10],list("ABCDEFGHIJ"))
        self.assertEqual(ranking[:10][:5],ranking[:5])

    def test_top_k_and_capture(self):
        from artifacts import APP
        import sys
        sys.path.insert(0,str(APP))
        from rag.services.fusion_service import FusionService
        for method in CONFIG["methods"]:
            with self.subTest(method=method):
                a=Adapter.__new__(Adapter)
                a.depth=30
                chunks=[dict(id=str(i),source_id=str(i),parent_id=str(i)+"p",text="child") for i in range(40)]
                dense=[dict(c,dense_score=0.5) for c in chunks[:30]]
                sparse=[dict(c,bm25_score=12.0,score=0.8) for c in chunks[10:]]
                a.encoder=Mock();a.index=Mock();a.children=chunks
                a.index.search.return_value=([[r["dense_score"] for r in dense]],[list(range(30))])
                a.bm25=Mock();a.bm25.retrieve.return_value=sparse
                a.fusion=FusionService();a.reranker=Mock()
                a.reranker.rerank.side_effect=lambda q,rows,top_k:[dict(r,rerank_score=1.0) for r in rows][:top_k]
                res=a.retrieve(method,"q")
                if method!="bm25":
                    self.assertEqual(a.index.search.call_args.args[1],30)
                else:
                    a.index.search.assert_not_called()
                if method!="dense":
                    a.bm25.retrieve.assert_called_once_with("q",top_k=30)
                else:
                    a.bm25.retrieve.assert_not_called()
                if method=="hybrid_rerank":
                    self.assertEqual(len(a.reranker.rerank.call_args.args[1]),30)
                    self.assertEqual(a.reranker.rerank.call_args.kwargs["top_k"],30)
                if method.startswith("hybrid"):
                    first=res["ranked_children"][0]
                    self.assertEqual(first["child_id"],"10")
                    self.assertEqual(first["bm25_raw"],12)
                    self.assertAlmostEqual(first["hybrid_score"],0.7*0.5+0.3*0.8)
                    self.assertEqual([r["child_id"] for r in res["fused_pool"][:20]],[str(i) for i in range(10,30)])
                self.assertEqual(len(res["ranked_children"]),30)

    def test_historical_bm25_ties(self):
        import sys
        from artifacts import APP
        sys.path.insert(0,str(APP))
        from rag.services.bm25_service import BM25Service
        bm=BM25Service([{"id":"b","text":"Milk!"},{"id":"a","text":"Milk!"}])
        self.assertEqual(bm._tokenize("Milk + egGs_2"),["milk","eggs_2"])
        rows=bm.retrieve("unknown",top_k=30)
        self.assertEqual([(r["id"],r["score"]) for r in rows],[("b",0),("a",0)])

    def test_failed_vs_empty(self):
        a=Mock();case=dict(id="q",question="why?",category="cat",annotation_complexity="easy")
        args=(a,"dense",case,{"A":1},{},{},{"A"},1,30)
        a.retrieve.return_value={k:[] for k in ("dense_candidates","sparse_candidates","ranked_children","fused_pool")}
        empty=attempt(*args)
        self.assertEqual((empty["status"],empty["metrics"]["ap_at_5"]),("success",0))
        a.retrieve.side_effect=RuntimeError("simulated failure")
        failed=attempt(*args)
        self.assertEqual((failed["status"],failed["metrics"]),("failed",None))

    def test_resume_and_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);s=Checkpoints(d,{"depth":30},False)
            s.save(dict(method="m",query_id="q",attempt=1,status="failed"))
            s=Checkpoints(d,{"depth":30},True)
            self.assertTrue(s.pending("m","q"))
            s.save(dict(method="m",query_id="q",attempt=2,status="success"))
            s=Checkpoints(d,{"depth":30},True)
            self.assertFalse(s.pending("m","q"))
            with self.assertRaises(ValueError):
                s.save(dict(method="m",query_id="q",attempt=3,status="success"))
            with self.assertRaises(ValueError):
                Checkpoints(d,{"depth":31},True)
            self.assertEqual(len(s.history["m","q"]),2)

    def test_smoke_boundary_and_release_membership(self):
        args=SimpleNamespace(candidate_depth=30,methods=["dense"],retries=0,full=False,query_ids=None)
        cases={q:{"eligible_for_experiment_now":False} for q in CONFIG["smoke_cases"]}
        self.assertEqual(selection(args,cases),list(CONFIG["smoke_cases"]))
        args.query_ids=list("abcdef")
        with self.assertRaises(ValueError):
            selection(args,cases)
        args.candidate_depth=10
        with self.assertRaises(ValueError):
            selection(args,cases)

    def test_historical_service_integrity(self):
        verify_services()


if __name__=="__main__":
    unittest.main()

