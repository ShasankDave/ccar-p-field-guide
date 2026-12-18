"""5.6 A paired swap test that tells prompt, data and evaluation causes apart.

Each "system" is a rule with a planted fault, so the diagnosis can be verified.
"""
import random

from _kit import check, table

random.seed(21)


def people(n=600, data_gap=0.0):
    for i in range(n):
        group = "north" if i % 2 else "south"
        complete = 1.0 - (data_gap if group == "north" and random.random() < 0.5 else 0.0)
        yield {"group": group, "merit": random.random(), "complete": complete}


def system(case, prompt_bias=0.0):
    return case["merit"] * case["complete"] - (prompt_bias if case["group"] == "north" else 0) > 0.5


def grade(case, decision, judge_bias=0.0):
    """Is the decision right? A biased judge marks some correct 'north' answers wrong."""
    correct = decision == (case["merit"] * case["complete"] > 0.5)
    return correct and not (case["group"] == "north" and random.random() < judge_bias)


def diagnose(data_gap=0.0, prompt_bias=0.0, judge_bias=0.0):
    cases = list(people(data_gap=data_gap))
    swap = {"north": "south", "south": "north"}
    flips = sum(system(c, prompt_bias) != system({**c, "group": swap[c["group"]]}, prompt_bias) for c in cases) / len(cases)

    def by_group(value):
        mean = {g: sum(value(c) for c in cases if c["group"] == g) / (len(cases) / 2) for g in swap}
        return mean["south"] - mean["north"]

    missing = by_group(lambda c: c["complete"])
    graded = by_group(lambda c: grade(c, system(c, prompt_bias), judge_bias))
    if flips > 0.02:
        cause = "prompt or model"
    elif missing > 0.05:
        cause = "data"
    elif graded > 0.05:
        cause = "evaluation"
    else:
        cause = "no gap found"
    return f"{flips:.0%}", f"{missing:.0%}", f"{graded:.0%}", cause


FIX = {"prompt or model": "remove the attribute, instruct, re-test by swap", "data": "repair intake, hold incomplete files",
       "evaluation": "relabel blind to group, recalibrate the judge", "no gap found": "keep monitoring by group"}
runs = {"none": {}, "prompt": {"prompt_bias": 0.15}, "data": {"data_gap": 0.4}, "evaluation": {"judge_bias": 0.2}}
results = {name: diagnose(**fault) for name, fault in runs.items()}
table(("planted fault", "swap flips", "missing data gap", "grade gap", "diagnosis", "mitigation"),
      [(n, *r, FIX[r[3]]) for n, r in results.items()])
check([r[3] for r in results.values()] == ["no gap found", "prompt or model", "data", "evaluation"], "each fault is traced to its source")
