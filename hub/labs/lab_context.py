"""A 60-turn agent session with 40 planted facts. Simulated; token costs are exact arithmetic."""
import random

SYSTEM, USER, REPLY, RESULT, TURNS, FACTS, SEEDS = 6000, 150, 250, 1800, 60, 40, 200
READ, WRITE = 0.10, 1.0      # price of a cached and a fresh input token, relative to list price
SURVIVE, CAUGHT = 0.80, 0.95  # chance that a fact survives one summary, or is written to notes


def session(policy, keep=0, limit=0, rng=None):
    """Returns billed input, peak context and the share of facts still reachable at the end."""
    where = [(rng.randrange(TURNS - 5), rng.random() < 0.6) for _ in range(FACTS)]  # (turn, in a tool result?)
    alive, noted = [True] * FACTS, [rng.random() < CAUGHT for _ in where]
    billed = peak = 0
    cached, prev_cut, base, start = 0, 0, SYSTEM, 0
    notes = 0
    for t in range(TURNS):
        turns = list(range(start, t))
        stable = True
        if policy == "window" and len(turns) > keep:
            start, stable = t - keep, False
        if policy == "notes" and len(turns) > keep:
            start, stable = t - keep, False
            notes = 30 * sum(1 for (w, _), n in zip(where, noted) if n and w < t)
        if policy in ("batch", "batch notes") and len(turns) >= 2 * keep:  # drop many turns at once, then leave the prefix alone
            start, stable = t - keep, False
            if policy == "batch notes":
                notes = 30 * sum(1 for (w, _), n in zip(where, noted) if n and w < start)
        body = 0
        for i in range(start, t):
            cleared = policy == "clear" and i < prev_cut
            body += USER + REPLY + (20 if cleared else RESULT)
        if policy == "clear" and t - prev_cut >= 2 * keep:  # clear in batches, so the cache survives in between
            prev_cut, stable = t - keep, False
            body = sum(USER + REPLY + (20 if i < prev_cut else RESULT) for i in range(start, t))
        context = base + notes + body + USER
        if policy == "summary" and context > limit:
            for i, (w, _) in enumerate(where):
                if w < t and alive[i]:
                    alive[i] = rng.random() < SURVIVE
            billed += context * READ + WRITE * 600  # the summarizing call
            base, start, stable = SYSTEM + 1500, t, False
            context = base + USER
        prefix = min(cached, context) if stable else SYSTEM
        billed += prefix * READ + (context - prefix) * WRITE
        cached, peak = context, max(peak, context + RESULT + REPLY)
    if policy in ("window", "notes", "batch", "batch notes"):
        kept = sum(w >= start or ("notes" in policy and n) for (w, _), n in zip(where, noted))
    elif policy == "clear":
        kept = sum(not (tool and w < prev_cut) for w, tool in where)
    else:
        kept = sum(alive)
    return billed, peak, kept / FACTS


def run():
    plans = [("Full history", "Full history", "full", 0, 0, "Send every turn. The cached prefix never breaks.")]
    plans += [(f"Last {k} turns", "Sliding window", "window", k, 0, "Drop the oldest turn each time. That changes the prefix on every call.") for k in (5, 10, 20, 30)]
    plans += [(f"Clear old tool results, keep {k}", "Clear tool results", "clear", k, 0, "Replace old tool output with a stub, in batches.") for k in (5, 10, 20)]
    plans += [(f"Summarize at {n // 1000}k", "Summarize", "summary", 0, n, "Replace history with a 1,500-token summary at the limit.") for n in (30000, 50000, 80000)]
    plans += [(f"Case facts + last {k} turns", "Facts + window", "notes", k, 0, "Write key facts to a pinned block, then drop old turns.") for k in (5, 10, 20)]
    plans += [(f"Drop in batches, keep {k}", "Drop in batches", "batch", k, 0, "Let history grow to twice the limit, then cut it once.") for k in (5, 10, 20)]
    plans += [(f"Case facts + batches, keep {k}", "Facts + batches", "batch notes", k, 0, "Pin key facts when you cut, so the prefix changes only then.") for k in (5, 10, 20)]
    out = []
    for name, group, policy, keep, limit, note in plans:
        r = [session(policy, keep, limit, random.Random(s)) for s in range(SEEDS)]
        b, p, k = (sum(x[i] for x in r) / SEEDS for i in range(3))
        out.append({"name": name, "group": group, "note": note, "m": {"facts": round(100 * k, 1), "cost": round(b / 1000), "peak": round(p / 1000, 1)}})
    return {"options": out, "facts": {"turns": TURNS, "planted": FACTS}}
