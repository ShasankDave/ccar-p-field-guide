"""2.6 What survives 40 turns? Context editing, compaction and memory compared.

The "summary" is a fixed rule, so the result is repeatable. A model writes the real one.
"""
from _kit import check, table

TURNS, RESULT, TALK = 40, 4_000, 250
FACTS = {2: "contract tier: gold", 5: "decision: refund approved"}


def run(clear_results=False, compact_at=None, memory=None):
    history, peak = [], 0  # entries are [kind, tokens, fact]
    for turn in range(TURNS):
        history.append(["talk", TALK, FACTS.get(turn)])
        history.append(["result", RESULT, None])
        if memory is not None and turn in FACTS:
            memory.append(FACTS[turn])
        if clear_results:
            for entry in [h for h in history if h[0] == "result"][:-3]:
                entry[1] = 0
        size = sum(h[1] for h in history)
        if compact_at and size > compact_at:
            facts = [h[2] for h in history if h[2]]
            history = [["summary", 1_000, "; ".join(facts) or None]]
            size = 1_000
        peak = max(peak, size)
    kept = " ".join(h[2] or "" for h in history)
    return peak, all(f in kept for f in FACTS.values())


def next_day(memory=None):
    """A new session starts with empty history. Only memory carries over."""
    return bool(memory) and all(f in memory for f in FACTS.values())


notes = []
plain, edited, compacted = run(), run(clear_results=True), run(compact_at=60_000)
remembered = run(clear_results=True, compact_at=60_000, memory=notes)
table(("strategy", "peak tokens", "facts today", "facts tomorrow"), [
    ("nothing", f"{plain[0]:,}", plain[1], next_day()),
    ("context editing", f"{edited[0]:,}", edited[1], next_day()),
    ("compaction", f"{compacted[0]:,}", compacted[1], next_day()),
    ("editing + compaction + memory", f"{remembered[0]:,}", remembered[1], next_day(notes)),
])
check(edited[0] < plain[0] / 5, "tool results were the bulk, so clearing them is enough to stay small")
check(compacted[1] and not next_day(), "compaction keeps facts in the session, not across sessions")
check(next_day(notes), "only memory survives to the next day")
