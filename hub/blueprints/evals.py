"""The release gate: same cases, both versions, rule fixed before the run."""
from math import sqrt

RULE = {"cases": 200, "trials": 3, "block_if_drop_over": 0.02}

def gate(old, new):
    """old, new: {case id: share of trials passed}. Returns the verdict and the numbers behind it."""
    diff = [new[c] - old[c] for c in old]
    mean = sum(diff) / len(diff)
    spread = sqrt(sum((d - mean) ** 2 for d in diff) / (len(diff) - 1))
    margin = 1.645 * spread / sqrt(len(diff))
    worse = sorted((c for c in old if new[c] < old[c]), key=lambda c: new[c] - old[c])[:10]
    if len(diff) < RULE["cases"]:
        verdict = "hold: too few cases"
    elif mean + margin < 0:
        verdict = "block: clearly worse"
    elif mean - margin < -RULE["block_if_drop_over"]:
        verdict = "hold: could be more than 2 points worse, add cases"
    else:
        verdict = "ship"
    return {"verdict": verdict, "change": round(mean, 3), "plus_minus": round(margin, 3), "read_first": worse}

old = {i: 1.0 if i % 10 else 0.0 for i in range(200)}
assert gate(old, old)["verdict"] == "ship"
assert gate(old, {i: v if i % 8 else 0.0 for i, v in old.items()})["verdict"] == "block: clearly worse"
assert gate({1: 1.0, 2: 1.0}, {1: 1.0, 2: 0.0})["verdict"].startswith("hold: too few")
