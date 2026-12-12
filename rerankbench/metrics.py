"""Ranking metrics. A question has exactly one gold paragraph, so these are simple and exact."""
from __future__ import annotations

from collections.abc import Sequence


def gold_rank(ranking: Sequence[int], gold: int) -> int | None:
    """1-based position of the gold paragraph, or None if it was not retrieved."""
    for pos, idx in enumerate(ranking, 1):
        if idx == gold:
            return pos
    return None


def hit_at(rank: int | None, k: int) -> bool:
    return rank is not None and rank <= k


def summarize(ranks: Sequence[int | None], ks: Sequence[int] = (1, 3, 5, 10), mrr_k: int = 10) -> dict[str, float]:
    n = max(len(ranks), 1)
    out = {f"recall@{k}": round(sum(hit_at(r, k) for r in ranks) / n, 4) for k in ks}
    out[f"mrr@{mrr_k}"] = round(sum(1 / r for r in ranks if r is not None and r <= mrr_k) / n, 4)
    return out
