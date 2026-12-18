"""Agents that pay invoices through an unreliable API. 200,000 simulated intents for each policy."""
import numpy as np

N = 200_000
LOST, DOWN, REFUSED, WRONG, HOSTILE = 0.03, 0.04, 0.01, 0.02, 0.005
# LOST: paid, but the reply never arrived. DOWN: a 5xx before anything happened. REFUSED: a permanent business error.
# WRONG: the model filled in a wrong amount or payee. HOSTILE: injected text asked for the payment.
CHECK_WRONG, HUMAN_WRONG, HUMAN_HOSTILE = 0.7, 0.9, 0.95  # share of bad calls each control catches


def policy(retries=0, key=False, check=False, gate=0.0, lookup=False, seed=7):
    r = np.random.default_rng(seed)
    amount = r.lognormal(5, 1.1, N)
    wrong, hostile, refused = r.random(N) < WRONG, r.random(N) < HOSTILE, r.random(N) < REFUSED
    stopped = np.zeros(N, bool)
    if check:
        stopped |= wrong & (r.random(N) < CHECK_WRONG)
    reviewed = np.zeros(N, bool)
    if gate:
        reviewed = ~stopped & (amount >= np.quantile(amount, 1 - gate))
        stopped |= reviewed & ((wrong & (r.random(N) < HUMAN_WRONG)) | (hostile & (r.random(N) < HUMAN_HOSTILE)))
    paid, told, tries = np.zeros(N, int), np.zeros(N, bool), np.zeros(N, int)
    open_ = ~stopped & ~refused
    for _ in range(1 + retries):
        u = r.random(N)
        tries += open_
        down, lost = u < DOWN, (u >= DOWN) & (u < DOWN + LOST)
        effect = open_ & ~down
        paid += effect & ((paid == 0) | (not key))
        told |= effect & ~lost
        open_ &= down | lost
    if lookup:  # unclear outcome: read the status instead of paying again
        told |= paid > 0
    bad = wrong | hostile
    good = ~bad & ~refused & (paid == 1) & told
    harm = (paid > 1) | (bad & (paid > 0))
    return {"done": round(100 * float(good.sum() / (~bad & ~refused).sum()), 2), "harm": round(10_000 * float(harm.mean()), 1), "human": round(1000 * float(reviewed.mean()) * 2)}


def run():
    plans = [
        ("One attempt", "Bare call", {}, "Call once and report any error."),
        ("Retry twice", "Retries only", {"retries": 2}, "Repeat after any timeout or 5xx, with no key."),
        ("Retry twice, one key", "Stable key", {"retries": 2, "key": True}, "Every retry of an intent carries the same key."),
        ("One attempt, status lookup", "Status lookup", {"lookup": True}, "When the outcome is unclear, read the status."),
        ("Key + lookup", "Stable key", {"retries": 2, "key": True, "lookup": True}, "Retries are safe and unclear outcomes get resolved."),
        ("Key + lookup + argument check", "Argument check", {"retries": 2, "key": True, "lookup": True, "check": True}, "Code compares payee and amount with the invoice before the call."),
    ]
    plans += [("All checks, person on all" if g == 1 else f"All checks, person on top {int(g * 100)}%", "Human gate", {"retries": 2, "key": True, "lookup": True, "check": True, "gate": g}, "A person approves every payment." if g == 1 else f"A person approves the largest {int(g * 100)}% of payments.") for g in (0.05, 0.2, 0.5, 1.0)]
    plans += [("Person on every call, no code checks", "Human gate", {"retries": 2, "gate": 1.0}, "Approval replaces the engineering controls.")]
    return {"options": [{"name": n, "group": g, "note": t, "m": policy(**kw)} for n, g, kw, t in plans], "facts": {"intents": N}}
