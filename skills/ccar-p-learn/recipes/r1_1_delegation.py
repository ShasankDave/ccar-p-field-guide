"""1.1 Derive who owns each step of a refund process from rules, not opinion."""
from _kit import check, table

REFUND_LIMIT = 50  # money above this is high stakes

STEPS = [
    # name, reversible, money at risk, needs judgment, accountable person
    ("Read the ticket", True, 0, False, "Support lead"),
    ("Classify the reason", True, 0, False, "Support lead"),
    ("Draft the reply", True, 0, True, "Support agent"),
    ("Refund up to the limit", False, 40, False, "Support lead"),
    ("Refund above the limit", False, 900, True, "Finance manager"),
    ("Close the account", False, 0, True, "Account manager"),
]


def owner(reversible, money, judgment):
    if not reversible and (judgment or money > REFUND_LIMIT):
        return "person commits, Claude prepares"
    if not reversible:
        return "Claude acts inside a hard limit, logged"
    return "Claude drafts, person samples" if judgment else "Claude acts"


rows = [(n, owner(r, m, j), who) for n, r, m, j, who in STEPS]
table(("step", "split", "accountable"), rows)

split = {n: s for n, s, _ in rows}
check(split["Close the account"].startswith("person"), "an irreversible judgment call stays with a person")
check(split["Read the ticket"] == "Claude acts", "a reversible, low-stakes step is not slowed by a gate")
check(all(who for *_, who in rows), "every step names someone accountable")
