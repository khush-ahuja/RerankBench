"""SQuAD 2.0 dev set as a retrieval benchmark.

The corpus is every paragraph in the dev set (all articles, not just the ones the questions come from),
so a retriever has to find one paragraph among about 1,200. Each answerable question has exactly one
gold paragraph: the one it was written from.
"""
from __future__ import annotations

import random
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    gold: int  # index into the corpus
    title: str


def build(rows: Iterable[dict], n_questions: int, seed: int = 0) -> tuple[list[str], list[str], list[Question]]:
    """rows: dicts with id, title, context, question, answers (the Hugging Face squad_v2 schema).

    Returns (paragraphs, paragraph_titles, questions). Unanswerable questions are skipped: they have no
    gold paragraph to find. Sampling is seeded, so the same seed always gives the same questions.
    """
    rows = list(rows)
    index: dict[str, int] = {}
    paragraphs: list[str] = []
    titles: list[str] = []
    for r in rows:
        if r["context"] not in index:
            index[r["context"]] = len(paragraphs)
            paragraphs.append(r["context"])
            titles.append(r["title"])
    answerable = [r for r in rows if r["answers"]["text"]]
    picked = random.Random(seed).sample(answerable, min(n_questions, len(answerable)))
    questions = [Question(r["id"], r["question"], index[r["context"]], r["title"]) for r in picked]
    return paragraphs, titles, questions


def load_squad_dev(n_questions: int, seed: int = 0):
    from datasets import load_dataset

    return build(load_dataset("rajpurkar/squad_v2", split="validation"), n_questions, seed)
