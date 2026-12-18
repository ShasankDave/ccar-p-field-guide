"""Shared pieces for the labs: BM25, a small vector index and the Pareto test."""
import math
import re

import numpy as np

tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())
tokens = lambda s: math.ceil(len(s) / 4)  # rough: four characters to a token


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = [tok(d) for d in docs]
        self.len = np.array([len(d) for d in self.docs], float)
        self.avg, self.k1, self.b, self.post = self.len.mean(), k1, b, {}
        for i, d in enumerate(self.docs):
            for w in set(d):
                self.post.setdefault(w, []).append((i, d.count(w)))

    def scores(self, query):
        s, n = np.zeros(len(self.docs)), len(self.docs)
        for w in tok(query):
            p = self.post.get(w, [])
            idf = math.log(1 + (n - len(p) + 0.5) / (len(p) + 0.5))
            for i, f in p:
                s[i] += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s


class Vectors:
    """Latent semantic vectors (TF-IDF, then SVD). No neural model, so it runs anywhere."""
    def __init__(self, docs, dim=96):
        words = sorted({w for d in docs for w in tok(d)})
        self.at = {w: i for i, w in enumerate(words)}
        m = np.array([self.count(d) for d in docs])
        self.idf = np.log((1 + len(docs)) / (1 + (m > 0).sum(0))) + 1
        x = self.norm(np.log1p(m) * self.idf)
        _, _, vt = np.linalg.svd(x, full_matrices=False)
        self.v = vt[:dim].T
        self.x = self.norm(x @ self.v)

    def count(self, d):
        c = np.zeros(len(self.at))
        for w in tok(d):
            if w in self.at:
                c[self.at[w]] += 1
        return c

    @staticmethod
    def norm(x):
        return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)

    def scores(self, q):
        return self.x @ self.norm(self.norm(np.log1p(self.count(q)) * self.idf) @ self.v)


def rank(s):
    return np.argsort(-s, kind="stable")


def fuse(*orders):
    s = np.zeros(len(orders[0]))
    for o in orders:
        s[o] += 1 / (60 + np.arange(len(o)))
    return rank(s)


def frontier(options, metrics):
    """Options that nothing else beats on every metric. metrics: {key: 'low' or 'high'}"""
    sign = {k: 1 if d == "low" else -1 for k, d in metrics.items()}
    v = [[sign[k] * o["m"][k] for k in metrics] for o in options]
    return [i for i, a in enumerate(v)
            if not any(all(y <= x for x, y in zip(a, b)) and b != a for b in v)]
