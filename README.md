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

Run the notebook (Runtime → Run all) to produce them. They are committed to [`results/`](results/) together with every per-question rank, and this section is filled in from `results/summary.json`; nothing here is typed in by hand.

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
