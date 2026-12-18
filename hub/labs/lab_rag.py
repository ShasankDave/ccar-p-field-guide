"""Retrieval on 232 documentation chunks and 100 labelled questions. Measured."""
import json
import pathlib

from common import BM25, Vectors, fuse, rank, tokens


def run():
    d = json.loads((pathlib.Path(__file__).parent / "data/docs.json").read_text())
    ids = [c["id"] for c in d["chunks"]]
    size = [tokens(c["text"]) for c in d["chunks"]]
    qs = [q for q in d["questions"] if any(n in ids for n in q["need"])]
    out = []
    for index, texts in (("text", [c["text"] for c in d["chunks"]]), ("text + summary", [c["summary"] + "\n" + c["text"] for c in d["chunks"]])):
        kw, vec = BM25(texts), Vectors(texts)
        orders = {"Keyword": [], "Vector": [], "Hybrid": []}
        for q in qs:
            a, b = rank(kw.scores(q["q"])), rank(vec.scores(q["q"]))
            for name, o in (("Keyword", a), ("Vector", b), ("Hybrid", fuse(a, b))):
                orders[name].append(o)
        for name, os in orders.items():
            for k in (1, 3, 5, 10, 20):
                found = [sum(n in {ids[i] for i in o[:k]} for n in q["need"]) / len(q["need"]) for q, o in zip(qs, os)]
                cost = [sum(size[i] for i in o[:k]) for o in os]
                out.append({"name": f"{name}, top {k}", "group": name, "note": "Index holds the chunk text." if index == "text" else "Index also holds a one-off summary of each chunk, written by a model.",
                            "m": {"recall": round(100 * sum(found) / len(qs), 1), "tokens": round(sum(cost) / len(qs)), "build": 0 if index == "text" else len(ids)}})
                if index != "text":
                    out[-1]["name"] += ", summaries"
    out.append({"name": "Whole corpus", "group": "No retrieval", "note": "Send everything and skip retrieval.", "m": {"recall": 100.0, "tokens": sum(size), "build": 0}})
    return {"options": out, "facts": {"chunks": len(ids), "questions": len(qs)}}
