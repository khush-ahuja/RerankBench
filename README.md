# RerankBench

[![tests](https://github.com/khush-ahuja/RerankBench/actions/workflows/tests.yml/badge.svg)](https://github.com/khush-ahuja/RerankBench/actions/workflows/tests.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/khush-ahuja/RerankBench/blob/main/rerankbench_colab.ipynb)

**Does a cross-encoder reranker earn its latency?** "Add a reranker" is standard RAG advice. This benchmark measures what it buys on a public dataset: how often the right paragraph moves into the top spots, what each query costs in latency, and whether the gain is beyond chance, question by question.

## Setup

- **Corpus:** every paragraph in the SQuAD 2.0 dev set, about 1,200 from 35 Wikipedia articles. A retriever has to find one paragraph among all of them, not only among the article the question came from.
- **Questions:** 1,000 answerable dev questions, sampled with a fixed seed. Each was written from exactly one paragraph, which is the gold answer for retrieval. No LLM is involved, so there is no judge to disagree with.
- **Systems:**

| System | First stage | Reranker (top 20 candidates) |
|---|---|---|
| `bm25` | Okapi BM25 | none |
| `dense` | bge-small-en-v1.5 embeddings, cosine | none |
| `hybrid` | BM25 + dense, reciprocal rank fusion | none |
| `dense+minilm` | dense | ms-marco-MiniLM-L-6-v2 (22M params) |
| `dense+bge` | dense | bge-reranker-base (278M params) |
| `hybrid+bge` | hybrid | bge-reranker-base |

- **Metrics:** recall@1/3/5/10 (is the gold paragraph in the top k?), MRR@10, and mean and p95 latency per query on the benchmark's GPU. Recall@5 is the one a RAG system feeds its LLM; recall@1 is the one a reranker is meant to move.
- **Significance:** per-question hit@1 and hit@5 are written in [EvalGate](https://github.com/khush-ahuja/EvalGate)'s format, so each reranker is compared with its first stage by a paired test (McNemar) with a confidence interval on the gap, not by eyeballing two averages.

All models run locally with [sentence-transformers](https://www.sbert.net): no API key. A GPU is used when present; on CPU the run works but is much slower.

## Results

Run of 12 Dec 2026 on a Colab T4, 1,000 questions, 20 candidates reranked. From [`results/summary.json`](results/summary.json):

| System | Recall@1 | Recall@5 | MRR@10 | Latency per query (mean / p95) |
|---|---|---|---|---|
| bm25 | 80.3% | 93.9% | 0.861 | 2.7 / 4.3 ms |
| dense | 71.3% | 89.8% | 0.794 | 15.6 / 24.0 ms |
| hybrid | 79.1% | 95.7% | 0.865 | 23.5 / 45.6 ms |
| **dense+minilm** | **88.3%** | **96.2%** | **0.921** | 93.7 / 141.0 ms |
| dense+bge | 54.4% | 82.7% | 0.664 | 435.8 / 583.3 ms |
| hybrid+bge | 56.3% | 87.4% | 0.691 | 437.6 / 594.0 ms |

Paired comparisons with EvalGate ([details](results/evalgate_comparisons.md)), all with sign test p < 0.001:

- **The 22M-parameter MiniLM reranker helped:** +17.0 points of recall@1 over dense (95% CI +14.5 to +19.6). It moved the gold paragraph into first place on 189 questions and out of it on 19.
- **The 278M-parameter bge-reranker-base hurt:** -16.9 points of recall@1 over dense (95% CI -20.3 to -13.5), and -22.8 over hybrid. It lost the top spot on 259 questions and gained it on 90, while taking about 4.6x MiniLM's latency.
- **Hybrid beat dense** by +7.8 points of recall@1, and **BM25 beat dense on its own**, which fits SQuAD's high word overlap between question and paragraph (see Limitations).

What the bge losses look like: for "Where did the black death originate?", the gold paragraph says it began in Central Asia, but bge-reranker-base ranks a paragraph about the plague reaching the Middle East and Alexandria far higher (logit 10.3 vs 1.9). It tends to reward the paragraph that is most *about* the topic over the one that answers the question. A bigger result like this looks like a bug, so it was checked: the same logits come out of raw `transformers` and of FastEmbed's ONNX build, and truncation is ruled out ([checks](results/evalgate_comparisons.md#checking-the-bge-reranker-base-result)).

**Takeaway:** a reranker is not a free upgrade, and a bigger one is not automatically a better one. Measure it on your own data, paired by question, before paying its latency.

Every per-question result is committed in [`results/`](results/): `samples.jsonl` (gold rank and top 5 for each question and system), `evalgate_at1.jsonl` / `evalgate_at5.jsonl`, the EvalGate reports, and [`flips.md`](results/flips.md) with the questions each reranker gained or lost.

## Run it

**Colab:** click the badge above, set Runtime → Change runtime type → T4 GPU, then Runtime → Run all. It takes about 10 minutes.

**Locally:**

```bash
pip install -r requirements.txt git+https://github.com/khush-ahuja/EvalGate
python run_bench.py --questions 1000 --depth 20 --out results
evalgate compare results/evalgate_at1.jsonl --baseline dense --candidate dense+bge --html results/report.html
```

Outputs in `--out`:

| File | What's in it |
|---|---|
| `summary.json` | recall@k, MRR@10 and latency per system, plus the exact config |
| `samples.jsonl` | every question × system: gold rank, top-5 paragraphs, latency |
| `evalgate_at1.jsonl`, `evalgate_at5.jsonl` | per-question hit@1 / hit@5 for EvalGate |
| `flips.md` | questions where a reranker gained or lost the top result, for error analysis |

## Tests

```bash
pytest
```

19 offline tests with a hashing embedder and a keyword "cross-encoder", so they run in under a second with no downloads. They cover the metrics, BM25, cosine retrieval, reciprocal rank fusion, reranking order and ties, the SQuAD-to-corpus mapping and seeded sampling, latency accounting, the EvalGate output format and the CLI end to end. CI runs ruff and the tests on Python 3.10–3.12.

## Limitations

- SQuAD questions were written by people looking at the paragraph, so they share more words with it than real user queries do. That favours BM25 relative to what you'd see in production.
- One gold paragraph per question: a different paragraph that also answers it counts as a miss, so absolute recall is a lower bound.
- Latency is measured on whatever hardware runs the notebook (a Colab T4 for the committed results). Compare systems within one run; don't compare across machines, and expect CPU-only rerankers to be far slower.

## Files

```
run_bench.py             CLI: run every system, write results
rerankbench/data.py      SQuAD 2.0 dev -> corpus + questions with gold paragraphs
rerankbench/retrieval.py BM25, dense, reciprocal rank fusion, rerank
rerankbench/models.py    sentence-transformers embedder and cross-encoders
rerankbench/bench.py     runs systems, timings, metrics, flips, EvalGate records
rerankbench_colab.ipynb  one-click run on Colab
tests/                   offline tests
```

## License

MIT
