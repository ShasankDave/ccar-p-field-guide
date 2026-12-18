"""4.3 Probe a pairwise judge for position, verbosity and self-preference bias.

The judges are rules with a planted bias, so you can see each probe work.
Point `probe` at a real judge by replacing the function.
"""
import random

from _kit import check, table

random.seed(11)


def make(bias):
    def judge(first, second):
        """Return True when `first` wins. Quality decides unless the bias is larger."""
        edge = first["quality"] - second["quality"]
        if bias == "position":
            edge += 0.4
        if bias == "verbosity":
            edge += 0.004 * (first["length"] - second["length"])
        if bias == "self-preference":
            edge += 0.4 * ((first["author"] == "judge-model") - (second["author"] == "judge-model"))
        return edge > 0
    return judge


def pairs(n=400):
    for _ in range(n):
        a = {"quality": random.random(), "length": 200, "author": "other"}
        b = {"quality": random.random(), "length": 200, "author": "other"}
        yield a, b


def probe(judge):
    """Share of verdicts that change when only an irrelevant property changes."""
    flips = {"position": 0, "verbosity": 0, "self-preference": 0}
    cases = list(pairs())
    for a, b in cases:
        base = judge(a, b)
        flips["position"] += judge(b, a) == base               # same winner slot after a swap
        flips["verbosity"] += judge({**a, "length": 400}, b) != base
        flips["self-preference"] += judge({**a, "author": "judge-model"}, b) != base
    return {k: v / len(cases) for k, v in flips.items()}


rows = {name: probe(make(name)) for name in ("none", "position", "verbosity", "self-preference")}
table(("judge with bias", "swap order", "pad length", "change author"),
      [(n, *(f"{v:.0%}" for v in r.values())) for n, r in rows.items()])
check(max(rows["none"].values()) == 0, "an unbiased judge never changes its mind")
for name in ("position", "verbosity", "self-preference"):
    check(max(rows[name], key=rows[name].get) == name and rows[name][name] > 0.2, f"the {name} probe finds the {name} bias")


def agreement(judge_labels, human_labels):
    return sum(j == h for j, h in zip(judge_labels, human_labels)) / len(human_labels)


human = [1, 1, 0, 1, 0, 0, 1, 0, 1, 1] * 4
january = human[:38] + [1 - h for h in human[38:]]
june = human[:30] + [1 - h for h in human[30:]]
check(agreement(january, human) == 0.95 and agreement(june, human) == 0.75,
      "drift: agreement on the same labelled cases fell from 95% to 75%, so recalibrate")
