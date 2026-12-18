"""1.4 Orchestrator with delegation contracts, a failing worker, checkpoint and resume.

The workers are fixed functions, so the control flow is visible without a model.
"""
from dataclasses import dataclass

from _kit import check, table


@dataclass(frozen=True)
class Contract:
    task: str
    objective: str
    output_format: str
    tools: tuple
    boundary: str


CONTRACTS = [
    Contract("pricing", "List plan prices", "{claim, source}", ("read",), "prices only, no features"),
    Contract("limits", "List rate limits", "{claim, source}", ("read",), "published limits only"),
    Contract("regions", "List regions", "{claim, source}", ("read",), "current regions only"),
]
calls = []


def worker(contract, attempt):
    calls.append(contract.task)
    if contract.task == "limits" and attempt == 1:
        raise TimeoutError("source timed out")
    return {"claim": f"{contract.task} found", "source": f"docs/{contract.task}"}


def run(contracts, store, attempt):
    """Do the missing work only. `store` survives a crash, like a file or table."""
    errors = {}
    for c in contracts:
        if c.task in store:
            continue
        try:
            store[c.task] = worker(c, attempt)
        except TimeoutError as error:
            errors[c.task] = str(error)  # reported to the lead, never swallowed
    return errors


def synthesize(contracts, store):
    missing = [c.task for c in contracts if c.task not in store]
    unsourced = [t for t, r in store.items() if not r.get("source")]
    if missing or unsourced:
        raise ValueError(f"cannot synthesize: missing {missing}, unsourced {unsourced}")
    return [f"{r['claim']} ({r['source']})" for r in store.values()]


check(all(all(vars(c).values()) for c in CONTRACTS), "every delegation has an objective, format, tools and boundary")
store = {}
errors = run(CONTRACTS, store, attempt=1)
check(errors == {"limits": "source timed out"}, "the lead sees which worker failed and why")
try:
    synthesize(CONTRACTS, store)
    raise SystemExit("FAILED  synthesis ran on partial results")
except ValueError as error:
    print(f"  ok    synthesis refuses partial results: {error}")
run(CONTRACTS, store, attempt=2)
table(("report line",), [(line,) for line in synthesize(CONTRACTS, store)])
check(calls.count("pricing") == 1 and calls.count("limits") == 2, "resume repeated only the failed task")
