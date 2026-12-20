"""TF-IDF retrieval index over document chunks."""
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config


class TfidfIndex:
    """Stores chunk texts plus a TF-IDF matrix for cosine-similarity search."""

    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.vectorizer = TfidfVectorizer(
            stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = (
            self.vectorizer.fit_transform([c["text"] for c in self.chunks])
            if self.chunks else None
        )

    def search(self, query, top_k=config.TOP_K, min_score=config.MIN_SCORE):
        """Return up to top_k chunks sorted by descending similarity score."""
        if not self.chunks or self.matrix is None or not query.strip():
            return []
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ranked = scores.argsort()[::-1][:top_k]
        return [
            {**self.chunks[i], "score": round(float(scores[i]), 4)}
            for i in ranked
            if scores[i] >= min_score
        ]

    def save(self, path):
        joblib.dump(self, path)

    @staticmethod
    def load(path):
        return joblib.load(path)
