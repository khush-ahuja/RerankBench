"""Real models, all local ONNX through FastEmbed: no API key and no GPU needed."""
from __future__ import annotations

EMBEDDER = "BAAI/bge-small-en-v1.5"
RERANKERS = {
    "minilm": "Xenova/ms-marco-MiniLM-L-6-v2",  # 22M params, trained on MS MARCO
    "bge": "BAAI/bge-reranker-base",  # 278M params
}


class FastEmbedEmbedder:
    def __init__(self, model_name: str = EMBEDDER):
        from fastembed import TextEmbedding

        self.model = TextEmbedding(model_name)

    def embed_documents(self, texts):
        return [v.tolist() for v in self.model.embed(texts)]

    def embed_query(self, text):
        return next(iter(self.model.query_embed(text))).tolist()


def cross_encoder(model_name: str):
    """Returns a scorer(query, passages) -> scores for rerank()."""
    from fastembed.rerank.cross_encoder import TextCrossEncoder

    model = TextCrossEncoder(model_name)

    def score(query: str, passages: list[str]) -> list[float]:
        return [float(s) for s in model.rerank(query, passages)]

    return score
