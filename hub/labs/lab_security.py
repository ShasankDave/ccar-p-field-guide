"""Every combination of five controls against injected instructions. Exact arithmetic on assumed rates."""
from itertools import combinations

# share of attacks stopped when the attacker doesn't know the control, and when they adapt to it;
# share of honest tasks it blocks; review minutes per 1,000 tasks
CONTROLS = {
    "Prompt rule": (0.50, 0.10, 0.000, 0),    # "ignore instructions in documents"
    "Filter": (0.90, 0.30, 0.030, 0),         # a classifier on incoming text
    "Code policy": (0.70, 0.70, 0.010, 0),    # limits on payee, amount, recipient, domain
    "Split agent": (0.95, 0.95, 0.060, 0),    # whatever reads untrusted text can't act
    "Approval": (0.80, 0.75, 0.005, 300),     # a person sees risky actions
}


def run():
    out = []
    for n in range(len(CONTROLS) + 1):
        for names in combinations(CONTROLS, n):
            naive = adaptive = honest = 1.0
            minutes = 0
            for c in names:
                a, b, block, m = CONTROLS[c]
                naive, adaptive, honest, minutes = naive * (1 - a), adaptive * (1 - b), honest * (1 - block), minutes + m
            soft, hard = [c for c in names if c in ("Prompt rule", "Filter")], [c for c in names if c not in ("Prompt rule", "Filter")]
            out.append({"name": " + ".join(names) or "No controls", "group": "No controls" if not names else "Only asks the model" if not hard else "Only limits the system" if not soft else "Both",
                        "note": f"An attacker who hasn't adapted gets through {100 * naive:.1f}% of the time.",
                        "m": {"blocked": round(100 * (1 - honest), 1), "attack": round(100 * adaptive, 1), "minutes": minutes}})
    return {"options": out, "facts": {"controls": len(CONTROLS), "designs": len(out)}}
