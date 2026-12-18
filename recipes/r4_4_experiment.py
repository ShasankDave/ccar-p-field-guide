"""4.4 How many trials separate a real gain from luck?"""
import math
import random

from _kit import check, table

random.seed(5)


def noise_floor(cases, trials):
    """Rough 95% half-width for a pass rate, from the official eval checklist."""
    return 1 / math.sqrt(cases * trials)


def trials_needed(cases, effect):
    return math.ceil(1 / (cases * effect ** 2))


def paired_gap(cases, trials, lift):
    """Average B minus A over the same cases. Difficulty cancels out."""
    gap = 0.0
    for _ in range(cases):
        p = min(0.95, max(0.05, random.gauss(0.75, 0.2)))
        q = min(1.0, p + lift)
        a = sum(random.random() < p for _ in range(trials)) / trials
        b = sum(random.random() < q for _ in range(trials)) / trials
        gap += b - a
    return gap / cases


designs = [(50, 1), (25, 2), (100, 2), (50, 10)]
rows, false_wins = [], {}
for cases, trials in designs:
    lucky = sum(paired_gap(cases, trials, 0.0) >= 0.04 for _ in range(400)) / 400
    false_wins[(cases, trials)] = lucky
    rows.append((f"{cases} x {trials}", f"±{noise_floor(cases, trials):.0%}", f"{lucky:.0%}"))
table(("cases x trials", "noise floor", "identical configs show a 4-point win"), rows)

check(round(noise_floor(25, 2), 2) == 0.14 and round(noise_floor(100, 2), 2) == 0.07, "matches the published examples")
check(false_wins[(50, 1)] > 0.2, "with one trial, two identical prompts often look 4 points apart")
check(false_wins[(50, 10)] < 0.1, "ten trials make that rare")
check(trials_needed(50, 0.04) == 13, "50 cases need about 13 trials each to see 4 points")

p = 0.75
table(("k", "pass@k (any)", "pass^k (all)"), [(k, f"{1 - (1 - p) ** k:.0%}", f"{p ** k:.0%}") for k in (1, 3, 10)])
check(round(p ** 3, 2) == 0.42, "75% per try means all three succeed only 42% of the time")
