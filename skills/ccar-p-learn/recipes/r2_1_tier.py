"""2.1 Pick a model tier by elimination.

Prices are dollars per million tokens from Anthropic's model catalog (December 2026).
Latency and accuracy figures are invented: measure your own.
"""
from _kit import check, table

TIERS = {
    "claude-haiku-5-5": dict(price=(0.10, 0.50), over_100k=(0.50, 2.50), p95=0.8, accuracy=0.95, zdr=True),
    "claude-sonnet-5-5": dict(price=(2, 10), p95=1.9, accuracy=0.97, zdr=True),
    "claude-opus-5-5": dict(price=(4, 20), p95=3.5, accuracy=0.98, zdr=True),
    "claude-fable-5-2": dict(price=(8, 40), p95=6.0, accuracy=0.985, zdr=False),
}


def cost(tier, tokens_in, tokens_out):
    t = TIERS[tier]
    price_in, price_out = t["over_100k"] if "over_100k" in t and tokens_in > 100_000 else t["price"]
    return (tokens_in * price_in + tokens_out * price_out) / 1e6


def choose(tokens_in, tokens_out, p95, floor, budget, zdr=False):
    verdicts = {}
    for name, t in TIERS.items():
        why = []
        if t["p95"] > p95:
            why.append(f"p95 {t['p95']}s")
        if t["accuracy"] < floor:
            why.append(f"accuracy {t['accuracy']:.1%}")
        if cost(name, tokens_in, tokens_out) > budget:
            why.append(f"${cost(name, tokens_in, tokens_out):.5f} a call")
        if zdr and not t["zdr"]:
            why.append("needs 30-day retention")
        verdicts[name] = why
    fits = [n for n, why in verdicts.items() if not why]
    return (min(fits, key=lambda n: cost(n, tokens_in, tokens_out)) if fits else None), verdicts


winner, verdicts = choose(800, 20, p95=1.0, floor=0.94, budget=0.0005)
table(("ticket classifier", "rejected because"), [(n, ", ".join(w) or "fits") for n, w in verdicts.items()])
check(winner == "claude-haiku-5-5", "Haiku wins the high-volume classifier")

winner, verdicts = choose(60_000, 4_000, p95=10, floor=0.98, budget=1.0, zdr=True)
table(("contract analysis, zero retention", "rejected because"), [(n, ", ".join(w) or "fits") for n, w in verdicts.items()])
check(winner == "claude-opus-5-5", "Opus wins: Sonnet misses the floor, Fable breaks retention")
check(cost("claude-haiku-5-5", 100_001, 0) > 4.9 * cost("claude-haiku-5-5", 100_000, 0), "Haiku input costs 5x above 100K tokens")
