"""6.3 Test a handoff package by playing incidents against it."""
from _kit import check, table

INCIDENTS = {
    "Quality seems lower this week": ["eval set", "launch results", "eval command"],
    "Every call returns 429": ["limit and spend-cap contacts", "fallback steps"],
    "New prompt makes answers worse": ["prompt versions", "rollback steps"],
    "Model retirement notice arrives": ["model ID and retirement owner", "eval set", "eval command"],
}
PACKAGE = {"architecture", "code", "dashboards", "escalation list", "prompt versions", "rollback steps"}


def play(package):
    return {name: [need for need in needs if need not in package] for name, needs in INCIDENTS.items()}


first = play(PACKAGE)
table(("incident", "blocked by missing"), [(n, ", ".join(m) or "can act") for n, m in first.items()])
check(sum(bool(m) for m in first.values()) == 3, "a package that looks complete blocks three of four incidents")

gaps = sorted({m for missing in first.values() for m in missing},
              key=lambda m: -sum(m in missing for missing in first.values()))
check(gaps[0] in ("eval set", "eval command"), "the eval set and its command unblock the most")
check(not any(play(PACKAGE | set(gaps)).values()), "adding the five missing items clears every incident")

NORMAL = {"cost per day": "$480 ± 60", "cache hit rate": "94%", "eval pass rate": "95% (200 cases x 2)", "p95": "6.1 s"}
table(("what normal looks like", "at launch"), NORMAL.items())
