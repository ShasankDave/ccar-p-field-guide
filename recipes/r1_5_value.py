"""1.5 Ceilings filter, value ranks. All figures are invented for the exercise."""
from _kit import check, table

FAILURE_COST = 2.00   # staff time to repair one failed task
VALUE = 3.00          # value of one completed task
P95_CEILING = 8.0     # seconds, from the SLA
COST_CEILING = 0.15   # dollars of model spend per task

OPTIONS = [
    # name, model spend per task, success rate, p95 seconds
    ("A small model, one call", 0.02, 0.70, 2.1),
    ("B mid model with retrieval", 0.05, 0.98, 5.0),
    ("C large model, agent loop", 0.14, 0.99, 21.0),
    ("D multi-agent", 0.60, 0.995, 40.0),
]


def cost_per_task(spend, success):
    return spend + (1 - success) * FAILURE_COST


rows, allowed = [], {}
for name, spend, success, p95 in OPTIONS:
    broken = [why for bad, why in ((p95 > P95_CEILING, "p95"), (spend > COST_CEILING, "cost")) if bad]
    net = success * VALUE - cost_per_task(spend, success)
    rows.append((name, f"${cost_per_task(spend, success):.2f}", f"${net:.2f}", ", ".join(broken) or "inside"))
    if not broken:
        allowed[name] = net
table(("option", "cost incl. failures", "net value", "ceilings"), rows)

best = max(allowed, key=allowed.get)
check(best.startswith("B"), "B wins: the cheapest tokens are not the cheapest task")
check(not any(n.startswith(("C", "D")) for n in allowed), "a broken ceiling removes an option however valuable it is")
# 0.02 + 0.30x = 0.05 + 0.02x
break_even = (0.05 - 0.02) / ((1 - 0.70) - (1 - 0.98))
check(abs(break_even - 0.107) < 0.001, f"A only wins when a failure costs less than ${break_even:.3f}")
