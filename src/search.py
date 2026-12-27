"""Step 2: search methods. Each one gives a score to every text of the index."""
import math
from collections import Counter

import numpy as np

from .corpus import normalise


def words(text):
    return normalise(text).split()


def letter_groups(text, sizes=(3, 4)):
    """Groups of 3 and 4 letters: two spellings of a word still share some groups."""
    padded = f" {normalise(text)} "
    return [padded[i:i + n] for n in sizes for i in range(len(padded) - n + 1)]


class BM25:
    """Counts shared units. Rare units weigh more, long texts weigh less."""

    def __init__(self, cut=words, k1=1.5, b=0.75):
        self.cut, self.k1, self.b = cut, k1, b

    def fit(self, texts):
        self.docs = [Counter(self.cut(t)) for t in texts]
        self.sizes = [sum(d.values()) for d in self.docs]
        self.mean = sum(self.sizes) / len(self.sizes)
        self.found_in = Counter(unit for d in self.docs for unit in d)
        return self

    def scores(self, query):
        result = np.zeros(len(self.docs))
        for unit in set(self.cut(query)):
            df = self.found_in.get(unit, 0)
            if not df:
                continue
            idf = math.log(1 + (len(self.docs) - df + 0.5) / (df + 0.5))
            for i, doc in enumerate(self.docs):
                tf = doc.get(unit, 0)
                if tf:
                    size = 1 - self.b + self.b * self.sizes[i] / self.mean
                    result[i] += idf * tf * (self.k1 + 1) / (tf + self.k1 * size)
        return result


class Embeddings:
    """Compares meaning: each text becomes a vector, close vectors mean close texts."""
    _model = None
    _cache = {}

    def __init__(self, name="intfloat/multilingual-e5-small"):
        self.name = name

    def _encode(self, texts, prefix):
        if Embeddings._model is None:
            from sentence_transformers import SentenceTransformer
            Embeddings._model = SentenceTransformer(self.name)
        new = [prefix + t for t in dict.fromkeys(texts) if prefix + t not in self._cache]
        if new:
            for text, vector in zip(new, self._model.encode(new, normalize_embeddings=True)):
                self._cache[text] = vector
        return np.array([self._cache[prefix + t] for t in texts])

    def fit(self, texts):
        self.vectors = self._encode(texts, "passage: ")   # prefixes required by the E5 models
        return self

    def scores(self, query):
        return self.vectors @ self._encode([query], "query: ")[0]


class Hybrid:
    """Joins the rankings of two methods (reciprocal rank fusion)."""

    def __init__(self, first, second, k=60):
        self.methods, self.k = (first, second), k

    def fit(self, texts):
        for method in self.methods:
            method.fit(texts)
        return self

    def scores(self, query):
        total = 0
        for method in self.methods:
            ranks = np.argsort(np.argsort(-method.scores(query), kind="stable"))
            total = total + 1 / (self.k + ranks + 1)
        return total


METHODS = {
    "bm25_words": lambda: BM25(words),
    "bm25_letters": lambda: BM25(letter_groups),
    "embeddings": lambda: Embeddings(),
    "hybrid": lambda: Hybrid(BM25(letter_groups), Embeddings()),
}


def rank_answers(scores, answer_ids):
    """Several texts belong to one answer: keep the best score of each answer."""
    best = {}
    for score, answer_id in zip(scores, answer_ids):
        best[answer_id] = max(score, best.get(answer_id, -math.inf))
    return sorted(best.items(), key=lambda pair: (-pair[1], pair[0]))
