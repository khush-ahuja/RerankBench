"""Small deterministic stand-ins for the real models, so the tests run offline in well under a second."""
import hashlib

from rerankbench.retrieval import tokenize


class HashEmbedder:
    """Bag-of-words feature hashing: paragraphs that share words with the query score higher."""

    def __init__(self, dim: int = 128):
        self.dim = dim

    def _vec(self, text):
        v = [0.0] * self.dim
        for w in tokenize(text):
            v[int(hashlib.md5(w.encode()).hexdigest(), 16) % self.dim] += 1.0
        return v

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


def keyword_scorer(keyword):
    """A 'cross-encoder' that only cares whether a passage contains one keyword."""

    def score(query, passages):
        return [1.0 if keyword in p.lower() else 0.0 for p in passages]

    return score


def squad_rows():
    """Three paragraphs, four answerable questions and one unanswerable, in the squad_v2 schema."""
    rhine = "The Rhine flows from the Swiss Alps through Germany and the Netherlands to the North Sea."
    steam = "A steam engine uses the pressure of steam to push a piston, turning heat into mechanical work."
    plague = "The Black Death was a bubonic plague pandemic that killed millions in Europe in the 1340s."
    ans = {"text": ["x"], "answer_start": [0]}
    none = {"text": [], "answer_start": []}
    return [
        {"id": "q1", "title": "Rhine", "context": rhine, "question": "Where does the Rhine end?", "answers": ans},
        {"id": "q2", "title": "Steam_engine", "context": steam, "question": "What does steam push?", "answers": ans},
        {"id": "q3", "title": "Black_Death", "context": plague, "question": "When did the plague hit Europe?",
         "answers": ans},
        {"id": "q4", "title": "Rhine", "context": rhine, "question": "Which mountains does the Rhine start in?",
         "answers": ans},
        {"id": "q5", "title": "Steam_engine", "context": steam, "question": "Who invented the jet engine?",
         "answers": none},
    ]
