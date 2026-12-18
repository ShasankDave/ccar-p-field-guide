"""4.6 Profile spend by route, then apply levers in order with a quality floor.

Token volumes and quality effects are invented. Prices are Sonnet 5.5 and Haiku 5.5.
"""
from _kit import check, table

IN, OUT, READ, WRITE = 2 / 1e6, 10 / 1e6, 0.05, 1.25
FLOOR = 0.92
ROUTES = {  # calls a day, stable prefix, changing input, output, hit rate, someone waiting?
    "chat": dict(calls=40_000, prefix=12_000, tail=1_000, out=300, hit=0.05, waiting=True, quality=0.95),
    "nightly summaries": dict(calls=20_000, prefix=500, tail=6_000, out=500, hit=0.80, waiting=False, quality=0.94),
}


def spend(r):
    prefix = r["prefix"] * (r["hit"] * READ + (1 - r["hit"]) * WRITE)
    cost = r["calls"] * ((prefix + r["tail"]) * IN + r["out"] * OUT)
    return cost * (0.5 if r.get("batch") else 1) * r.get("model_price", 1)


LEVERS = [
    ("fix the cache prefix", lambda r: {"hit": 0.95} if r["hit"] < 0.5 else {}),
    ("batch what nobody waits for", lambda r: {} if r["waiting"] else {"batch": True}),
    ("smaller model", lambda r: {"model_price": 0.05, "quality": r["quality"] - 0.04}),
]

start, rows = {n: spend(r) for n, r in ROUTES.items()}, []
now = {n: dict(r) for n, r in ROUTES.items()}
for name, lever in LEVERS:
    for route in now:
        change = lever(now[route])
        if not change:
            continue
        trial = {**now[route], **change}
        verdict = "keep" if trial["quality"] >= FLOOR else f"reject: quality {trial['quality']:.0%}"
        rows.append((route, name, f"${spend(now[route]):,.0f}", f"${spend(trial):,.0f}", verdict))
        if verdict == "keep":
            now[route] = trial
table(("route", "lever", "before/day", "after/day", "verdict"), rows)

blended = sum(r["hit"] * r["calls"] for r in ROUTES.values()) / sum(r["calls"] for r in ROUTES.values())
check(0.25 < blended < 0.35, f"the blended hit rate of {blended:.0%} describes neither route")
check(not now["chat"].get("batch"), "the interactive route is never batched")
check(all(r["quality"] >= FLOOR for r in now.values()), "every accepted change keeps quality above the floor")
total = sum(spend(r) for r in now.values())
check(total < 0.4 * sum(start.values()), f"free levers alone cut ${sum(start.values()):,.0f} to ${total:,.0f} a day")
