"""Retrievers and rerankers.

Every retriever returns paragraph indices, best first. Models are injected, so the offline tests can use
small deterministic stand-ins (see tests/fakes.py) and the benchmark can use real ones (models.py).
"""
from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Callable, Sequence
from typing import Protocol

_WORD = re.compile(r"[a-z0-9]+")
STOPWORDS = frozenset(
    "a an and are as at be by did do does for from had has have how in is it its of on or that the this to "
    "was were what when where which who whom whose why with".split()
)


def tokenize(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in STOPWORDS]


class BM25:
    """Okapi BM25 over a fixed list of paragraphs."""

    def __init__(self, docs: Sequence[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(d)) for d in docs]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = sum(self.lens) / max(len(self.lens), 1)
        df: Counter[str] = Counter()
        for tf in self.tfs:
            df.update(tf.keys())
        n = len(docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def scores(self, query: str) -> list[float]:
        terms = [t for t in tokenize(query) if t in self.idf]
        out = []
        for tf, length in zip(self.tfs, self.lens, strict=True):
            s = 0.0
            norm = self.k1 * (1 - self.b + self.b * length / self.avg_len)
            for t in terms:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + norm)
            out.append(s)
        return out

    def search(self, query: str, k: int) -> list[int]:
        return top_k(self.scores(query), k)


class Embedder(Protocol):
    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class Dense:
    """Cosine similarity over embeddings computed once for the whole corpus."""

    def __init__(self, docs: Sequence[str], embedder: Embedder):
        import numpy as np

        self.np, self.embedder = np, embedder
        m = np.asarray(embedder.embed_documents(list(docs)), dtype=np.float32)
        self.matrix = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12)

    def scores(self, query: str) -> list[float]:
        q = self.np.asarray(self.embedder.embed_query(query), dtype=self.np.float32)
        q = q / max(float(self.np.linalg.norm(q)), 1e-12)
        return (self.matrix @ q).tolist()

    def search(self, query: str, k: int) -> list[int]:
        return top_k(self.scores(query), k)


def top_k(scores: Sequence[float], k: int) -> list[int]:
    """Indices of the k highest scores; ties broken by lower index so results are deterministic."""
    return sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k]


def rrf(rankings: Sequence[Sequence[int]], k: int, c: int = 60) -> list[int]:
    """Reciprocal rank fusion (Cormack et al., 2009): sum of 1 / (c + rank) across rankings."""
    fused: dict[int, float] = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking, 1):
            fused[idx] = fused.get(idx, 0.0) + 1.0 / (c + rank)
    return sorted(fused, key=lambda i: (-fused[i], i))[:k]


Scorer = Callable[[str, list[str]], list[float]]


def rerank(query: str, candidates: Sequence[int], docs: Sequence[str], scorer: Scorer) -> list[int]:
    """Reorder candidate paragraphs by a cross-encoder score. Ties keep the first-stage order."""
    if not candidates:
        return []
    scores = scorer(query, [docs[i] for i in candidates])
    order = sorted(range(len(candidates)), key=lambda j: (-scores[j], j))
    return [candidates[j] for j in order]
