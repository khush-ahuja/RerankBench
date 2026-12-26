"""Real models through sentence-transformers. Uses a GPU when there is one (Colab: T4), else the CPU."""
from __future__ import annotations

EMBEDDER = "BAAI/bge-small-en-v1.5"
QUERY_PROMPT = "Represent this sentence for searching relevant passages: "  # bge's retrieval instruction
RERANKERS = {
    "minilm": "cross-encoder/ms-marco-MiniLM-L-6-v2",  # 22M params, trained on MS MARCO
    "bge": "BAAI/bge-reranker-base",  # 278M params
    # is the bge-reranker-base result about size, or about that one model? (not in the default systems)
    "bge-v2-m3": "BAAI/bge-reranker-v2-m3",  # 568M params, its successor
    "mxbai": "mixedbread-ai/mxbai-rerank-base-v1",  # 184M params, different lab and training data
}


def device() -> str:
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


def versions() -> dict[str, str]:
    """Library versions, saved with the results: a tokenizer change can move a cross-encoder's scores."""
    from importlib.metadata import PackageNotFoundError, version

    out = {}
    for name in ("sentence-transformers", "transformers", "tokenizers", "torch", "datasets", "numpy"):
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            pass
    return out


class STEmbedder:
    def __init__(self, model_name: str = EMBEDDER):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name, device=device())

    def embed_documents(self, texts):
        return self.model.encode(texts, batch_size=64, normalize_embeddings=True).tolist()

    def embed_query(self, text):
        return self.model.encode(QUERY_PROMPT + text, normalize_embeddings=True).tolist()


def cross_encoder(model_name: str):
    """Returns a scorer(query, passages) -> scores for rerank()."""
    from sentence_transformers import CrossEncoder

    model = CrossEncoder(model_name, device=device(), max_length=512)

    def score(query: str, passages: list[str]) -> list[float]:
        return [float(s) for s in model.predict([(query, p) for p in passages], batch_size=32)]

    return score
