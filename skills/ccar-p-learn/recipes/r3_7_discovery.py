"""3.7 Which tools belong up front, and which behind search?

Cost unit: input-token equivalents per conversation. Example numbers are invented.
"""
from _kit import check, table

TURNS = 8
CACHE_READ = 0.05      # Sonnet 5.5 and Opus 5.5
SEARCH_COST = 1_500    # extra turn: query, results, re-reading context


def upfront(tokens):
    return tokens * CACHE_READ * TURNS  # sent every turn, read from cache


def discovered(tokens, share):
    return share * (tokens * (1 + CACHE_READ * (TURNS - 1)) + SEARCH_COST)


def break_even(tokens):
    """Share of conversations above which loading up front is cheaper."""
    return min(1.0, upfront(tokens) / (tokens * (1 + CACHE_READ * (TURNS - 1)) + SEARCH_COST))


CATALOG = [("lookup_order", 600, 0.97), ("refund", 700, 0.40), ("export_audit", 900, 0.01), ("merge_accounts", 800, 0.02)]
rows = []
for name, tokens, share in CATALOG:
    place = "up front" if upfront(tokens) < discovered(tokens, share) else "behind search"
    rows.append((name, f"{share:.0%}", f"{break_even(tokens):.0%}", place))
table(("tool", "used in", "break-even", "placement"), rows)
place = {r[0]: r[3] for r in rows}
check(place["lookup_order"] == "up front", "a tool used in nearly every conversation is loaded up front")
check(place["export_audit"] == "behind search", "a rare tool waits behind search")

RARE = 116
all_in = 4 * 600 + RARE * 600
check(all_in > 70_000, f"loading all 120 schemas takes {all_in:,} tokens of context before the first question")
check(4 * 600 < 0.04 * all_in, "four common tools up front use under 4% of that")
