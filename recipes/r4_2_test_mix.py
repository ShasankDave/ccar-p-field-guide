"""4.2 Build a test mix that covers traffic and still sees the risky slice."""
import math

from _kit import check, table

TRAFFIC = {"order status": 0.70, "returns": 0.25, "legal complaint": 0.05}
TRUE_PASS = {"order status": 0.98, "returns": 0.94, "legal complaint": 0.60}  # unknown in real life
BUDGET, FLOOR = 100, 30


def noise(n):
    return 1 / math.sqrt(n)


def allocate(floor):
    risky = {s: max(floor, round(BUDGET * share)) for s, share in TRAFFIC.items() if share < 0.1}
    left = BUDGET - sum(risky.values())
    rest = {s: share for s, share in TRAFFIC.items() if s not in risky}
    return {**{s: round(left * share / sum(rest.values())) for s, share in rest.items()}, **risky}


plain, stratified = allocate(0), allocate(FLOOR)
table(("slice", "traffic", "plain mix", "noise", "with floor", "noise"),
      [(s, f"{TRAFFIC[s]:.0%}", plain[s], f"±{noise(plain[s]):.0%}", stratified[s], f"±{noise(stratified[s]):.0%}") for s in TRAFFIC])
check(plain["legal complaint"] == 5 and noise(5) > 0.4, "five cases say nothing reliable about the riskiest slice")
check(stratified["legal complaint"] == FLOOR, "the floor buys resolution where failure hurts")

unweighted = sum(stratified[s] * TRUE_PASS[s] for s in TRAFFIC) / sum(stratified.values())
weighted = sum(TRAFFIC[s] * TRUE_PASS[s] for s in TRAFFIC)
print(f"  raw average {unweighted:.1%}, reweighted to traffic {weighted:.1%}, legal slice {TRUE_PASS['legal complaint']:.0%}\n")
check(unweighted < 0.90 < weighted, "reweight the headline number, or oversampling drags it down")


def gate(slices, minimum):
    return all(slices[s] >= minimum[s] for s in minimum)


check(not gate(TRUE_PASS, {"order status": 0.95, "legal complaint": 0.90}), "a per-slice gate blocks the release that the average would pass")
