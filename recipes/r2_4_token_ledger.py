"""2.4 A token ledger for a 20-turn agent loop. Block sizes are invented."""
from _kit import check, table

TURNS = 20
FIXED = {"system prompt": 1_500, "60 tool schemas": 18_000, "policy manual": 9_000}
PER_TURN = {"tool results": 2_500, "assistant text": 300}
NEEDED_TOOLS = 8
KEEP_RESULTS = 3


def ledger(fixed, keep_results=None):
    """Tokens sent over the whole loop, by block. Each turn re-sends everything before it."""
    total = {name: size * TURNS for name, size in fixed.items()}
    for name, size in PER_TURN.items():
        sent = 0
        for turn in range(TURNS):
            carried = min(turn, keep_results) if name == "tool results" and keep_results else turn
            sent += carried * size
        total[name] = sent
    return total


before = ledger(FIXED)
lean = dict(FIXED)
lean["60 tool schemas"] = FIXED["60 tool schemas"] * NEEDED_TOOLS // 60
after = ledger(lean, keep_results=KEEP_RESULTS)

rows = sorted(before, key=before.get, reverse=True)
table(("block", "tokens x calls", "after cuts"), [(b, f"{before[b]:,}", f"{after[b]:,}") for b in rows])
check(rows[0] == "tool results", "stale tool results are the biggest block, not the prompt")
check(before["system prompt"] / sum(before.values()) < 0.05, "the system prompt is under 5% of the spend")
check(sum(after.values()) < 0.45 * sum(before.values()), "two cuts remove more than half without touching instructions")

usage = {"input_tokens": 4_000, "cache_creation_input_tokens": 3_000, "cache_read_input_tokens": 143_000}
check(sum(usage.values()) == 150_000, "real prompt size is the sum of three usage fields, not input_tokens")
