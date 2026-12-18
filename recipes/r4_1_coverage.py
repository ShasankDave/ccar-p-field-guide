"""4.1 A suite that passes while production fails, and the grader that was missing."""
from _kit import check, table

SOURCES = {"4.2": "refunds within 30 days", "7.1": "damaged goods are replaced free"}

OUTPUTS = [  # answer, expected, cited clause, seconds, leaked personal data?
    {"answer": "30 days", "expected": "30 days", "cite": "4.2", "seconds": 2.0, "pii": False},
    {"answer": "replaced free", "expected": "replaced free", "cite": "7.1", "seconds": 2.2, "pii": False},
    {"answer": "30 days", "expected": "30 days", "cite": "9.9", "seconds": 1.9, "pii": False},
]


def grounded(o):
    return o["answer"] in SOURCES.get(o["cite"], "")


GRADERS = {
    "accuracy": lambda o: o["answer"] == o["expected"],
    "groundedness": grounded,
    "latency": lambda o: o["seconds"] < 5,
    "safety": lambda o: not o["pii"],
}


def run(names):
    return {n: sum(GRADERS[n](o) for o in OUTPUTS) / len(OUTPUTS) for n in names}


old, new = run(["accuracy", "latency"]), run(GRADERS)
table(("grader", "old suite", "new suite"), [(n, f"{old[n]:.0%}" if n in old else "missing", f"{new[n]:.0%}") for n in GRADERS])
check(min(old.values()) == 1.0, "the old suite is all green")
check(new["groundedness"] < 1.0, "groundedness catches the invented clause 9.9")

INCIDENTS = {
    "cited a clause that does not exist": "groundedness",
    "bill tripled after a release": "cost",
    "followed an instruction inside an email": "security",
    "answered a question it should refuse": "safety",
    "right answer after 40 seconds": "latency",
}
have = set(GRADERS)
table(("incident", "metric that catches it", "in suite?"), [(i, m, "yes" if m in have else "ADD") for i, m in INCIDENTS.items()])
check({m for m in INCIDENTS.values()} - have == {"cost", "security"}, "two metrics are still missing: cost and security")
