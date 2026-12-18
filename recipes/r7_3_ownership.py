"""7.3 A merge gate that keeps a person accountable for AI-assisted code."""
from _kit import check, table

OWNERS = {"billing/": {"ana", "raj"}, "docs/": {"ana", "raj", "kim"}}
BOTS = {"claude", "ci"}
MAX_LINES = 400


def blockers(pr):
    found = []
    people = set(pr["approvals"]) - BOTS
    if not people - {pr["author"]}:
        found.append("no human approval")
    elif not people & OWNERS[pr["path"]] - {pr["author"]}:
        found.append("approver does not own this code")
    if pr["lines"] > MAX_LINES:
        found.append(f"{pr['lines']} lines is too much to review: split it")
    if pr["fixes_bug"] and not pr["test_failed_before"]:
        found.append("no test that failed before the change")
    return found


BASE = dict(author="kim", path="billing/", lines=120, fixes_bug=True, test_failed_before=True)
PRS = {
    "AI wrote it, AI approved it": {**BASE, "author": "claude", "approvals": ["claude", "ci"]},
    "approved by someone from another team": {**BASE, "approvals": ["kim", "leo"]},
    "2,300 generated lines": {**BASE, "approvals": ["ana"], "lines": 2_300},
    "bug fix without proof": {**BASE, "approvals": ["raj"], "test_failed_before": False},
    "AI-assisted, owned and proven": {**BASE, "approvals": ["claude", "raj"]},
}
results = {name: blockers(pr) for name, pr in PRS.items()}
table(("pull request", "blocked because"), [(n, "; ".join(b) or "can merge") for n, b in results.items()])
check(results["AI wrote it, AI approved it"] == ["no human approval"], "green checks and an AI review do not add up to an owner")
check([n for n, b in results.items() if not b] == ["AI-assisted, owned and proven"], "AI help is fine once a code owner takes responsibility")
