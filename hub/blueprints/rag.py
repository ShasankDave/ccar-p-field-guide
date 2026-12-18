"""Filter by rights, search, then refuse politely when the matches are weak."""
TOP_K, WEAK = 10, 0.35

def retrieve(question, user, index, score):
    allowed = [p for p in index if p["group"] in user["groups"]]  # before the search, not after
    ranked = sorted(((score(question, p["text"]), p) for p in allowed), key=lambda x: -x[0])[:TOP_K]
    best = [(s, p) for s, p in ranked if s >= WEAK]
    if not best:
        return {"answer": "I can't find that in the documents you can see.", "passages": []}
    return {
        "context": "\n\n".join(f'<source id="{p["id"]}" version="{p["version"]}">\n{p["text"]}\n</source>' for _, p in best),
        "passages": [p["id"] for _, p in best],  # log these with the answer
    }

def overlap(q, t):  # stand-in for your vector score
    q, t = set(q.lower().split()), set(t.lower().split())
    return len(q & t) / len(q)

index = [{"id": "travel-7", "version": "2026-11", "group": "staff", "text": "The bike allowance is EUR 1,500 a year"},
         {"id": "pay-2", "version": "2026-10", "group": "hr", "text": "The pay bands a year are listed here"}]
assert retrieve("what is the bike allowance", {"groups": ["staff"]}, index, overlap)["passages"] == ["travel-7"]
assert retrieve("list the pay bands", {"groups": ["staff"]}, index, overlap)["passages"] == []
