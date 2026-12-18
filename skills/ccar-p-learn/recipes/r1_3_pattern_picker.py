"""1.3 Pick the simplest pattern that fits, and state its delegation boundary."""
from _kit import check, table


def pick(steps_known, one_shot=False, shared_by_teams=False, recoverable=True, valuable=True):
    if shared_by_teams:
        return "Skill", "the owner decides the method, each app decides when to load it"
    if one_shot:
        return "augmented LLM", "code decides the sources, the model decides the answer"
    if steps_known:
        return "workflow", "code decides the path, the model decides each step's content"
    if recoverable and valuable:
        return "agent", "the model decides the path, the harness decides what is allowed"
    return "workflow", "narrow the task until the steps are known"


CASES = [
    ("Answer policy questions with citations", dict(steps_known=True, one_shot=True), "augmented LLM"),
    ("Extract, validate, post invoices", dict(steps_known=True), "workflow"),
    ("Fix failing tests in a repo", dict(steps_known=False), "agent"),
    ("Contract review used by 12 teams", dict(steps_known=False, shared_by_teams=True), "Skill"),
    ("Route tickets to five queues", dict(steps_known=True), "workflow"),
    ("Investigate an outage", dict(steps_known=False), "agent"),
    ("Wire money on free-text request", dict(steps_known=False, recoverable=False), "workflow"),
    ("Rename one file", dict(steps_known=False, valuable=False), "workflow"),
]

rows = []
for name, facts, expected in CASES:
    pattern, boundary = pick(**facts)
    rows.append((name, pattern, boundary))
    assert pattern == expected, name
table(("workload", "pattern", "boundary"), rows)
check(sum(r[1] == "agent" for r in rows) == 2, "only the open-ended, recoverable, valuable tasks become agents")
