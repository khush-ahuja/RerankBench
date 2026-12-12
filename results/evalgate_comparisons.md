# EvalGate paired comparisons (1,000 questions, run of 12 Dec 2026)

Output of `evalgate compare` in the notebook. "Better/worse" counts questions where only one of the two systems had the gold paragraph in its top k. Sign test p < 0.001 for every row.

| Comparison | Metric | Difference (95% CI) | Candidate better on | Worse on | Tied |
|---|---|---|---|---|---|
| dense+minilm vs dense | hit@1 | +17.0 (+14.5 to +19.6) | 189 | 19 | 792 |
| dense+bge vs dense | hit@1 | -16.9 (-20.3 to -13.5) | 90 | 259 | 651 |
| hybrid+bge vs hybrid | hit@1 | -22.8 (-26.2 to -19.4) | 71 | 299 | 630 |
| hybrid vs dense | hit@1 | +7.8 (+5.6 to +10.1) | 113 | 35 | 852 |
| dense+minilm vs dense | hit@5 | +6.4 (+4.8 to +8.0) | 69 | 5 | 926 |
| dense+bge vs dense | hit@5 | -7.1 (-9.5 to -4.7) | 47 | 118 | 835 |
| hybrid+bge vs hybrid | hit@5 | -8.3 (-10.5 to -6.1) | 26 | 109 | 865 |

## Checking the bge-reranker-base result

A bigger reranker scoring far below the small one looks like a bug, so it was checked three ways:

1. Sanity pair: for "What is the capital of France", "Paris is the capital and largest city of France." scores 0.9997 and an unrelated Rhine sentence 0.0002, so the score direction is right.
2. Same scores outside sentence-transformers: for "Where did the black death originate?", raw `transformers` (AutoModelForSequenceClassification, max_length 512) gives logits 1.909 for the gold paragraph and 10.288 for a paragraph about the plague reaching the Middle East and Alexandria. FastEmbed's ONNX build of the same model, a separate runtime, gives the same 1.909 and 10.288. The ranking is the model's, not the harness's.
3. Truncation is not the cause: among the 259 questions it lost, the gold paragraph's median length is 173 tokens, against 170 for the whole corpus, far under the 512 limit.
