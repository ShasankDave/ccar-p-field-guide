"""3.5 BM25 with and without chunk context, plus a fallback threshold.

In production, add contextual embeddings and a reranker, and let a model write
the context line for each chunk. Here the line is written by hand.
"""
import math
import re
from collections import Counter

from _kit import check, table

CHUNKS = [  # (id, context added before indexing, original chunk)
    ("pump-1", "X200 pump manual, fault codes.", "E47 means the inlet is blocked. Clean the filter."),
    ("pump-2", "X200 pump manual, maintenance.", "Replace the seal every 2,000 hours."),
    ("fan-1", "F10 fan manual, fault codes.", "E47 means the motor is too hot. Let it cool."),
    ("fan-2", "F10 fan manual, maintenance.", "Oil the bearing every 500 hours."),
]


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25(query, docs, k1=1.5, b=0.75):
    bags = [Counter(words(d)) for d in docs]
    average = sum(sum(bag.values()) for bag in bags) / len(bags)
    scores = []
    for bag in bags:
        score = 0.0
        for w in words(query):
            n = sum(w in other for other in bags)
            idf = math.log(1 + (len(bags) - n + 0.5) / (n + 0.5))
            score += idf * bag[w] * (k1 + 1) / (bag[w] + k1 * (1 - b + b * sum(bag.values()) / average))
        scores.append(score)
    return scores


def search(query, contextual, threshold=1.0):
    docs = [f"{context} {text}" if contextual else text for _, context, text in CHUNKS]
    scores = bm25(query, docs)
    best = max(range(len(docs)), key=scores.__getitem__)
    tie = sum(abs(s - scores[best]) < 1e-9 for s in scores) > 1
    if scores[best] < threshold:
        return "not found: ask or widen"
    return "ambiguous" if tie else CHUNKS[best][0]


QUERIES = ["F10 E47", "X200 E47", "F10 bearing hours", "refund policy"]
table(("query", "plain chunks", "contextual chunks"), [(q, search(q, False), search(q, True)) for q in QUERIES])
check(search("F10 E47", False) != "fan-1", "a bare chunk has lost which machine it describes")
check(search("F10 E47", True) == "fan-1" and search("X200 E47", True) == "pump-1", "one context line restores it")
check(search("refund policy", True).startswith("not found"), "a low score triggers the fallback, not a guess")


def architecture(tokens, changes_hourly=False, multi_hop=False):
    if changes_hourly or multi_hop:
        return "agentic search"
    return "full context, cached" if tokens < 200_000 else "contextual index"


check([architecture(40_000), architecture(2_000_000), architecture(2_000_000, multi_hop=True)]
      == ["full context, cached", "contextual index", "agentic search"], "corpus size and query shape pick the architecture")
