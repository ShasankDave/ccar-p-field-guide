"""A refund case: code runs the steps, an agent gets only the cases that don't fit."""
MAX_STEPS, MAX_COST = 12, 0.50  # hard limits behind the agent's own idea of "done"

def standard(case):
    return case["order_found"] and case["payments"] == 1 and case["account_open"]

def workflow(case):
    for step in ("verify customer", "check policy", "compute amount", "refund", "notify"):
        yield step, 0.002

def agent(case):  # your model loop goes here: yield (what it did, what it cost)
    yield from [("look up split payments", 0.03), ("ask ledger for closed account", 0.04), ("refund", 0.02)]

def run(case, save):
    path = "workflow" if standard(case) else "agent"
    cost = 0
    for n, (step, price) in enumerate((workflow if path == "workflow" else agent)(case), 1):
        cost += price
        save(case["id"], path, n, step, round(cost, 3))  # after every step, so a crash resumes here
        if n >= MAX_STEPS or cost > MAX_COST:
            return path, "handed to a person: limit reached"
    return path, "done"

log = []
assert run({"id": 1, "order_found": True, "payments": 1, "account_open": True}, lambda *x: log.append(x)) == ("workflow", "done")
assert run({"id": 2, "order_found": True, "payments": 3, "account_open": True}, lambda *x: log.append(x)) == ("agent", "done")
assert [x[1] for x in log].count("workflow") == 5
