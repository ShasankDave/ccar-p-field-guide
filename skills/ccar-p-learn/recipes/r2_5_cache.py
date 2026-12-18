"""2.5 A prefix-cache simulator. Compares breakpoint placements by price.

Simplified: blocks are whole strings, one model, no minimum prefix length.
Multipliers: 5-minute write 1.25x, read 0.05x (Sonnet 5.5), input $2 per million tokens.
"""
from _kit import check, table

WRITE, READ, PRICE, TTL = 1.25, 0.05, 2 / 1e6, 300


def run(requests, gap=10):
    """Each request is a list of (text, tokens, breakpoint?). Returns (dollars, tokens read)."""
    cache, dollars, read_total = {}, 0.0, 0
    for n, blocks in enumerate(requests):
        now, best, prefix, size = n * gap, 0, "", 0
        marks = []
        for text, tokens, marked in blocks:
            prefix, size = prefix + "|" + text, size + tokens
            if marked:
                marks.append((prefix, size))
        for key, length in marks:
            if key in cache and now - cache[key] < TTL:
                best = max(best, length)
        written = (marks[-1][1] if marks else 0) - best
        for key, _ in marks:
            cache[key] = now  # a read refreshes the timer, a write starts it
        dollars += (best * READ + written * WRITE + (size - best - written)) * PRICE
        read_total += best
    return dollars, read_total


def traffic(style):
    out = []
    for n in range(50):
        manual, question = ("manual", 20_000), (f"question {n}", 200)
        if style == "no cache":
            out.append([(*manual, False), (*question, False)])
        elif style == "marker at the end":
            out.append([(*manual, False), (*question, True)])
        elif style == "timestamp first":
            out.append([(f"time {n}", 10, False), (*manual, True), (*question, False)])
        else:
            out.append([(*manual, True), (*question, False)])
    return out


styles = ["no cache", "marker at the end", "timestamp first", "marker after manual"]
results = {s: run(traffic(s)) for s in styles}
table(("placement", "50 requests", "tokens read"), [(s, f"${d:.3f}", f"{r:,}") for s, (d, r) in results.items()])
check(results["marker at the end"][0] > results["no cache"][0], "a misplaced marker costs more than no caching")
check(results["timestamp first"][1] == 0, "one changing byte at the top prevents every read")
check(results["marker after manual"][0] < 0.12 * results["no cache"][0], "the right placement cuts the bill by about 90%")
check(run(traffic("marker after manual"), gap=600)[1] == 0, "a 10-minute gap outlives the 5-minute entry: consider the 1-hour lifetime")
