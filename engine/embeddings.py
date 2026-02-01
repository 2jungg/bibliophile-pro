from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
import numpy as np
import joblib
import os

class EmbeddingEngine:
    def __init__(self, use_lsa=True, n_components=100):
        self.use_lsa = use_lsa
        self.n_components = n_components
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words=None # Simple cleaning is done beforehand
        )
        self.svd = TruncatedSVD(n_components=n_components) if use_lsa else None
        self.is_fitted = False

    def fit_transform(self, texts):
        X = self.vectorizer.fit_transform(texts)
        if self.use_lsa:
            # Adjust n_components if texts are fewer than n_components
            actual_components = min(self.n_components, X.shape[1] - 1, X.shape[0] - 1)
            if actual_components < self.n_components:
                self.svd = TruncatedSVD(n_components=max(1, actual_components))
            X = self.svd.fit_transform(X)
        self.is_fitted = True
        return X

    def transform(self, texts):
        if not self.is_fitted:
            raise ValueError("Engine not fitted")
        X = self.vectorizer.transform(texts)
        if self.use_lsa:
            X = self.svd.transform(X)
        return X

    def get_embedding_dim(self):
        if self.use_lsa:
            return self.svd.n_components
        return len(self.vectorizer.get_feature_names_out())

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self, path)

    @staticmethod
    def load(path):
        return joblib.load(path)
