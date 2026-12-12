"""Run every system over the same questions and collect per-question ranks and timings."""
from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from .data import Question
from .metrics import gold_rank, hit_at, summarize
from .retrieval import BM25, Dense, Scorer, rerank, rrf

DEFAULT_SYSTEMS = ("bm25", "dense", "hybrid", "dense+minilm", "dense+bge", "hybrid+bge")


@dataclass
class Result:
    system: str
    question: Question
    ranking: list[int]
    rank: int | None
    latency_ms: float


def first_stage(name: str, query: str, bm25: BM25, dense: Dense, depth: int) -> list[int]:
    if name == "bm25":
        return bm25.search(query, depth)
    if name == "dense":
        return dense.search(query, depth)
    if name == "hybrid":
        return rrf([bm25.search(query, depth), dense.search(query, depth)], depth)
    raise ValueError(f"unknown first stage: {name}")


def run(
    paragraphs: Sequence[str],
    questions: Sequence[Question],
    bm25: BM25,
    dense: Dense,
    scorers: dict[str, Scorer],
    systems: Sequence[str] = DEFAULT_SYSTEMS,
    depth: int = 20,
    clock: Callable[[], float] = time.perf_counter,
    progress: Callable[[int, int], None] | None = None,
) -> list[Result]:
    """A system is a first stage ("bm25", "dense", "hybrid"), optionally "+<reranker>" which reorders
    that stage's top `depth` paragraphs. Latency covers the whole system for one query."""
    results = []
    for n, q in enumerate(questions, 1):
        stage_cache: dict[str, tuple[list[int], float]] = {}
        for system in systems:
            base, _, reranker = system.partition("+")
            if base not in stage_cache:
                t0 = clock()
                stage_cache[base] = (first_stage(base, q.text, bm25, dense, depth), clock() - t0)
            ranking, elapsed = stage_cache[base]
            if reranker:
                if reranker not in scorers:
                    raise ValueError(f"no scorer for reranker {reranker!r}")
                t0 = clock()
                ranking = rerank(q.text, ranking, paragraphs, scorers[reranker])
                elapsed += clock() - t0
            results.append(Result(system, q, list(ranking), gold_rank(ranking, q.gold), elapsed * 1000))
        if progress:
            progress(n, len(questions))
    return results


def report(results: Sequence[Result]) -> dict[str, dict[str, float]]:
    by_system: dict[str, list[Result]] = {}
    for r in results:
        by_system.setdefault(r.system, []).append(r)
    out = {}
    for system, rs in by_system.items():
        lat = sorted(r.latency_ms for r in rs)
        out[system] = {
            **summarize([r.rank for r in rs]),
            "latency_ms_mean": round(sum(lat) / len(lat), 1),
            "latency_ms_p95": round(lat[min(len(lat) - 1, int(0.95 * len(lat)))], 1),
            "questions": len(rs),
        }
    return out


def flips(results: Sequence[Result], baseline: str, candidate: str, k: int = 1) -> dict[str, list[tuple]]:
    """Questions where the candidate gained or lost a top-k hit relative to the baseline."""
    base = {r.question.id: r for r in results if r.system == baseline}
    gained, lost = [], []
    for r in results:
        if r.system != candidate or r.question.id not in base:
            continue
        b = base[r.question.id]
        if hit_at(r.rank, k) and not hit_at(b.rank, k):
            gained.append((r.question, b.rank, r.rank))
        elif hit_at(b.rank, k) and not hit_at(r.rank, k):
            lost.append((r.question, b.rank, r.rank))
    return {"gained": gained, "lost": lost}


def evalgate_records(results: Sequence[Result], k: int) -> list[dict]:
    """EvalGate's result format: one record per (system, run, question). Retrieval here is deterministic,
    so there is a single run and EvalGate compares systems with McNemar's test."""
    return [
        {"system": r.system, "run": 0, "question_id": r.question.id, "correct": hit_at(r.rank, k),
         "category": r.question.title, "latency_s": round(r.latency_ms / 1000, 4)}
        for r in results
    ]
