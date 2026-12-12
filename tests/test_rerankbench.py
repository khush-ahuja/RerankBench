import json

import pytest

import run_bench
from rerankbench import bench, data
from rerankbench.metrics import gold_rank, hit_at, summarize
from rerankbench.retrieval import BM25, Dense, rerank, rrf, tokenize, top_k
from tests.fakes import HashEmbedder, keyword_scorer, squad_rows

DOCS = [
    "The Rhine flows through Germany to the North Sea.",
    "Steam engines push pistons with steam pressure.",
    "The Black Death was a plague in medieval Europe.",
]


# metrics


def test_gold_rank_and_hits():
    assert gold_rank([4, 2, 9], 2) == 2
    assert gold_rank([4, 2, 9], 7) is None
    assert hit_at(1, 1) and hit_at(3, 5) and not hit_at(6, 5) and not hit_at(None, 10)


def test_summarize_recall_and_mrr():
    s = summarize([1, 2, None, 5], ks=(1, 5), mrr_k=10)
    assert s["recall@1"] == 0.25
    assert s["recall@5"] == 0.75
    assert s["mrr@10"] == round((1 + 0.5 + 0.2) / 4, 4)


def test_mrr_ignores_ranks_past_cutoff():
    assert summarize([11], ks=(1,), mrr_k=10)["mrr@10"] == 0.0


# retrieval


def test_tokenize_drops_stopwords_and_case():
    assert tokenize("Where does THE Rhine end?") == ["rhine", "end"]


def test_bm25_finds_the_matching_paragraph():
    bm = BM25(DOCS)
    assert bm.search("steam pistons", 1) == [1]
    assert bm.search("plague Europe", 3)[0] == 2


def test_bm25_unknown_words_score_zero_and_ties_are_stable():
    bm = BM25(DOCS)
    assert bm.scores("xylophone") == [0.0, 0.0, 0.0]
    assert bm.search("xylophone", 3) == [0, 1, 2]


def test_dense_ranks_by_cosine():
    dense = Dense(DOCS, HashEmbedder())
    assert dense.search("Rhine Germany North Sea", 1) == [0]


def test_top_k_breaks_ties_by_index():
    assert top_k([0.5, 0.9, 0.9, 0.1], 3) == [1, 2, 0]


def test_rrf_rewards_agreement():
    # 7 is second in both lists, so it beats items that are first in only one
    assert rrf([[1, 7, 3], [2, 7, 4]], 1) == [7]


def test_rrf_keeps_items_found_by_one_retriever():
    assert set(rrf([[1], [2]], 5)) == {1, 2}


def test_rerank_reorders_and_keeps_order_on_ties():
    docs = ["alpha", "beta target", "gamma", "delta target"]
    assert rerank("q", [0, 1, 2, 3], docs, keyword_scorer("target")) == [1, 3, 0, 2]
    assert rerank("q", [], docs, keyword_scorer("target")) == []


# data


def test_build_maps_questions_to_gold_paragraphs_and_skips_unanswerable():
    paragraphs, titles, qs = data.build(squad_rows(), n_questions=10, seed=0)
    assert len(paragraphs) == 3 and titles == ["Rhine", "Steam_engine", "Black_Death"]
    assert {q.id for q in qs} == {"q1", "q2", "q3", "q4"}
    for q in qs:
        assert paragraphs[q.gold] == next(r["context"] for r in squad_rows() if r["id"] == q.id)


def test_build_sampling_is_seeded():
    a = [q.id for q in data.build(squad_rows(), 2, seed=1)[2]]
    b = [q.id for q in data.build(squad_rows(), 2, seed=1)[2]]
    assert a == b and len(a) == 2


# benchmark


@pytest.fixture
def setup():
    paragraphs, _, qs = data.build(squad_rows(), 10, seed=0)
    return paragraphs, qs, BM25(paragraphs), Dense(paragraphs, HashEmbedder())


def test_run_produces_one_result_per_question_and_system(setup):
    paragraphs, qs, bm, dense = setup
    systems = ["bm25", "dense", "hybrid", "dense+kw"]
    res = bench.run(paragraphs, qs, bm, dense, {"kw": keyword_scorer("steam")}, systems, depth=3)
    assert len(res) == len(qs) * len(systems)
    assert all(r.rank is not None for r in res)  # depth 3 covers the whole 3-paragraph corpus


def test_reranker_changes_ranking_and_flips_are_counted(setup):
    paragraphs, qs, bm, dense = setup
    # a scorer that always prefers the steam paragraph: helps q2, hurts the others
    res = bench.run(paragraphs, qs, bm, dense, {"kw": keyword_scorer("steam")}, ["bm25", "bm25+kw"], depth=3)
    f = bench.flips(res, "bm25", "bm25+kw")
    assert all(q.id != "q2" for q, _, _ in f["lost"])
    assert len(f["lost"]) >= 1
    ranks = {r.question.id: r.rank for r in res if r.system == "bm25+kw"}
    assert ranks["q2"] == 1


def test_latency_includes_first_stage_and_rerank(setup):
    paragraphs, qs, bm, dense = setup
    ticks = iter(range(1000))
    res = bench.run(paragraphs, qs[:1], bm, dense, {"kw": keyword_scorer("x")}, ["dense", "dense+kw"], depth=3,
                    clock=lambda: next(ticks))
    by = {r.system: r.latency_ms for r in res}
    assert by["dense"] == 1000  # one tick for the first stage
    assert by["dense+kw"] == 2000  # cached first stage plus one tick for the rerank


def test_unknown_reranker_or_stage_is_an_error(setup):
    paragraphs, qs, bm, dense = setup
    with pytest.raises(ValueError):
        bench.run(paragraphs, qs, bm, dense, {}, ["dense+missing"])
    with pytest.raises(ValueError):
        bench.run(paragraphs, qs, bm, dense, {}, ["splade"])


def test_report_and_evalgate_records(setup):
    paragraphs, qs, bm, dense = setup
    res = bench.run(paragraphs, qs, bm, dense, {}, ["bm25", "dense"], depth=3)
    rep = bench.report(res)
    assert set(rep) == {"bm25", "dense"} and rep["bm25"]["questions"] == len(qs)
    recs = bench.evalgate_records(res, k=1)
    assert len(recs) == len(res)
    assert set(recs[0]) == {"system", "run", "question_id", "correct", "category", "latency_s"}
    assert all(r["run"] == 0 for r in recs)


def test_cli_end_to_end_with_fake_models(tmp_path, monkeypatch):
    monkeypatch.setattr(run_bench.data, "load_squad_dev", lambda n, seed: data.build(squad_rows(), n, seed))
    monkeypatch.setattr(run_bench.models, "STEmbedder", HashEmbedder)
    monkeypatch.setattr(run_bench.models, "device", lambda: "cpu")
    monkeypatch.setattr(run_bench.models, "cross_encoder", lambda name: keyword_scorer("rhine"))
    run_bench.main(["--questions", "4", "--depth", "3", "--systems", "bm25,dense,dense+minilm", "--out", str(tmp_path)])
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert set(summary["results"]) == {"bm25", "dense", "dense+minilm"}
    assert summary["config"]["questions"] == 4
    lines = (tmp_path / "evalgate_at1.jsonl").read_text().splitlines()
    assert len(lines) == 12
    assert "dense+minilm vs dense" in (tmp_path / "flips.md").read_text()
