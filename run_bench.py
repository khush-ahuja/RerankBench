"""Does a reranker earn its latency? BM25, dense and hybrid retrieval, with and without cross-encoder
rerankers, on SQuAD 2.0 dev.

    python run_bench.py --questions 1000 --out results

Writes to --out:
  summary.json          recall@1/3/5/10, MRR@10 and latency per system, plus the config
  samples.jsonl         every question x system: gold rank, top-5 paragraphs, latency
  evalgate_at1.jsonl    hit@1 per question, in EvalGate's format (and evalgate_at5.jsonl for hit@5)
  flips.md              questions where a reranker gained or lost the top spot, for error analysis

Compare two systems with EvalGate (https://github.com/khush-ahuja/EvalGate):
  evalgate compare results/evalgate_at1.jsonl --baseline dense --candidate dense+bge
"""
import argparse
import json
import platform
import sys
import time
from pathlib import Path

from rerankbench import bench, data, models
from rerankbench.retrieval import BM25, Dense


def write_flips(path: Path, results, pairs):
    lines = ["# Where reranking changed the top result", ""]
    for baseline, candidate in pairs:
        f = bench.flips(results, baseline, candidate, k=1)
        lines += [f"## {candidate} vs {baseline}: gained {len(f['gained'])}, lost {len(f['lost'])} top-1 hits", ""]
        for label in ("lost", "gained"):
            lines += [f"### {label.capitalize()} (first 10)", ""]
            for q, b_rank, c_rank in f[label][:10]:
                lines.append(f"- **{q.text}** ({q.title}): gold rank {b_rank} -> {c_rank}")
            lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--questions", type=int, default=1000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--depth", type=int, default=20, help="candidates passed to the reranker")
    p.add_argument("--systems", default=",".join(bench.DEFAULT_SYSTEMS))
    p.add_argument("--out", default="results")
    a = p.parse_args(argv)
    systems = a.systems.split(",")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    paragraphs, _, questions = data.load_squad_dev(a.questions, a.seed)
    print(f"{len(paragraphs)} paragraphs, {len(questions)} answerable questions")
    t0 = time.perf_counter()
    bm25 = BM25(paragraphs)
    dense = Dense(paragraphs, models.STEmbedder())
    print(f"indexed in {time.perf_counter() - t0:.0f}s")
    needed = {s.partition("+")[2] for s in systems} - {""}
    scorers = {name: models.cross_encoder(models.RERANKERS[name]) for name in needed}

    def progress(n, total):
        if n % 100 == 0 or n == total:
            print(f"  {n}/{total} questions", flush=True)

    results = bench.run(paragraphs, questions, bm25, dense, scorers, systems, a.depth, progress=progress)
    summary = bench.report(results)
    config = {"dataset": "SQuAD 2.0 dev (rajpurkar/squad_v2), answerable questions", "paragraphs": len(paragraphs),
              "questions": len(questions), "seed": a.seed, "depth": a.depth, "embedder": models.EMBEDDER,
              "rerankers": {k: models.RERANKERS[k] for k in sorted(needed)},
              "device": models.device(), "platform": platform.platform(),
              "versions": models.versions()}
    (out / "summary.json").write_text(json.dumps({"config": config, "results": summary}, indent=2))
    with open(out / "samples.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps({"system": r.system, "id": r.question.id, "question": r.question.text,
                                "title": r.question.title, "gold": r.question.gold, "rank": r.rank,
                                "top5": r.ranking[:5], "latency_ms": round(r.latency_ms, 2)}) + "\n")
    for k in (1, 5):
        with open(out / f"evalgate_at{k}.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(x) + "\n" for x in bench.evalgate_records(results, k))
    pairs = [(s.partition("+")[0], s) for s in systems if "+" in s and s.partition("+")[0] in systems]
    write_flips(out / "flips.md", results, pairs)

    cols = ["recall@1", "recall@3", "recall@5", "recall@10", "mrr@10", "latency_ms_mean", "latency_ms_p95"]
    print("\n" + f"{'system':<14}" + "".join(f"{c:>17}" for c in cols))
    for s in systems:
        print(f"{s:<14}" + "".join(f"{summary[s][c]:>17}" for c in cols))
    print(f"\nwrote results to {out}/")


if __name__ == "__main__":
    sys.exit(main())
