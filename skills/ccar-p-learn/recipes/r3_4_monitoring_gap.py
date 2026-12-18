"""3.4 Replay a silent failure through four monitors. Which one fires?

From day 4 the CRM rejects address updates, but the tool returns the rejection as
ordinary text, and the agent tells the customer that all is well.
"""
import random

from _kit import check, table

random.seed(7)
events = []
for day in range(1, 14):
    for _ in range(200):
        broken = day >= 4 and random.random() < 0.9
        events.append({"day": day, "http": 200, "latency": random.gauss(2.0, 0.2),
                       "is_error": False,  # the bug: errors are hidden in text
                       "claimed": True, "in_crm": not broken})


def first_alert(value, limit):
    """First day on which a monitor's daily average crosses its limit."""
    for day in range(1, 14):
        today = [e for e in events if e["day"] == day]
        if sum(value(e) for e in today) / len(today) > limit:
            return day
    return None


monitors = {
    "HTTP errors > 1%": first_alert(lambda e: e["http"] >= 400, 0.01),
    "average latency > 4s": first_alert(lambda e: e["latency"], 4),
    "tool errors > 2%": first_alert(lambda e: e["is_error"], 0.02),
    "claimed but not in CRM > 2%": first_alert(lambda e: e["claimed"] and not e["in_crm"], 0.02),
}
table(("monitor", "first alert"), [(m, f"day {d}" if d else "never") for m, d in monitors.items()])
check([d for d in monitors.values()] == [None, None, None, 4], "only the outcome check fires, on the day it starts")

for e in events:
    e["is_error"] = not e["in_crm"]  # fix the tool: return is_error true
check(first_alert(lambda e: e["is_error"], 0.02) == 4, "with honest tool errors, the cheap monitor catches it too")
