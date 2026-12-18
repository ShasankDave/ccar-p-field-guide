"""Choosing a model per task. 200,000 simulated tasks, three made-up price tiers."""
import numpy as np

N = 200_000
PRICE = {"Small": 1, "Medium": 5, "Large": 20}      # relative, for a task of the same size. Not real prices.
SKILL = {"Small": 0.45, "Medium": 0.70, "Large": 0.90}  # difficulty at which half the answers are right
NOISE = 0.18    # error of the router's guess at difficulty
JUDGE = 0.80    # a small model that checks an answer is right this often
CODE = 0.97     # a code check is right this often, where one exists


def run():
    r = np.random.default_rng(5)
    hard = r.beta(1.6, 2.4, N)
    right = {m: r.random(N) < 1 / (1 + np.exp(-(s - hard) * 11)) for m, s in SKILL.items()}
    guess = hard + r.normal(0, NOISE, N)
    out = []

    def add(name, group, ok, cost, calls, note):
        out.append({"name": name, "group": group, "note": note, "m": {"cost": round(float(np.mean(cost)), 2), "right": round(100 * float(np.mean(ok)), 1), "calls": round(float(np.mean(calls)), 2)}})

    for m in PRICE:
        add(f"Always {m.lower()}", "One model", right[m], PRICE[m], 1, "Every task goes to the same model.")
    for share in (25, 50, 75):
        pick = r.random(N) < share / 100
        add(f"Coin toss, {share}% large", "Coin toss", np.where(pick, right["Large"], right["Small"]), np.where(pick, 20, 1), 1, "The baseline that a router has to beat.")
    for cut in (0.2, 0.3, 0.4, 0.5):
        pick = guess > cut
        add(f"Router, cut at {cut}", "Router", np.where(pick, right["Large"], right["Small"]), np.where(pick, 20, 1) + 0.1, 1, "Guess the difficulty first, then call the small or the large model.")
    for check, acc, label in ((1.0, JUDGE, "model check"), (0.0, CODE, "code check")):
        for second in ("Medium", "Large"):
            passed = np.where(r.random(N) < acc, right["Small"], ~right["Small"])
            add(f"Small, then {second.lower()}, {label}", f"Cascade, {label}", np.where(passed, right["Small"], right[second]), 1 + check + np.where(passed, 0, PRICE[second]), (1 + (check > 0)) + ~passed, "Start small and move up only when the check fails.")
        p1 = np.where(r.random(N) < acc, right["Small"], ~right["Small"])
        p2 = np.where(r.random(N) < acc, right["Medium"], ~right["Medium"])
        ok = np.where(p1, right["Small"], np.where(p2, right["Medium"], right["Large"]))
        cost = 1 + check + np.where(p1, 0, 5 + check + np.where(p2, 0, 20))
        add(f"All three in turn, {label}", f"Cascade, {label}", ok, cost, (1 + (check > 0)) * (1 + ~p1) + (~p1 & ~p2), "Small, then medium, then large.")
    return {"options": out, "facts": {"tasks": N}}
