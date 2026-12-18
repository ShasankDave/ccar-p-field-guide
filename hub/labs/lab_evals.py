"""Does an eval notice a 5-point drop? 4,000 simulated comparisons for each design."""
import numpy as np

SIMS, BASE, DROP = 4000, 0.85, 0.05
JUDGE, PERSON_MIN = 0.90, 3  # judge agrees with the truth 90% of the time; a person needs 3 minutes a case


def design(cases, trials, grader, change, rng):
    """Share of comparisons that flag the new version as worse (one-sided, 5% level, paired by case)."""
    p = rng.beta(BASE * 4, (1 - BASE) * 4, (SIMS, cases))
    q = np.clip(p - change * p / BASE, 0, 1)
    def grade(prob, new):
        x = rng.random((SIMS, cases, trials)) < prob[..., None]
        if grader.startswith("judge"):
            miss = rng.random(x.shape)
            x = np.where(x, miss < JUDGE, miss > JUDGE)
            if grader == "judge, biased" and new:  # likes the new version's style
                x = x | (rng.random(x.shape) < 0.25)
        return x.mean(-1)
    d = grade(p, False) - grade(q, True)
    se = d.std(1, ddof=1) / np.sqrt(cases)
    return float((d.mean(1) > 1.645 * np.maximum(se, 1e-9)).mean())


def run():
    out, rng = [], np.random.default_rng(3)
    for grader, label in (("code", "Code check"), ("judge", "Calibrated judge"), ("judge, biased", "Biased judge"), ("person", "People")):
        for cases in (20, 50, 100, 200, 400, 800):
            for trials in (1, 3):
                if (grader == "person" and (trials == 3 or cases > 400)) or (cases == 20 and trials == 3):
                    continue
                hit, false = design(cases, trials, grader, DROP, rng), design(cases, trials, grader, 0, rng)
                runs = 2 * cases * trials
                calls = runs * (2 if grader.startswith("judge") else 1)
                out.append({"name": f"{label}, {cases} × {trials}", "group": label,
                            "note": f"{cases} cases, {trials} trial{'s' if trials > 1 else ''} each, both versions on the same cases. False alarms: {false * 100:.0f}%.",
                            "m": {"catch": round(100 * hit), "calls": calls, "people": round(runs * PERSON_MIN / 60, 1) if grader == "person" else 0}})
    return {"options": out, "facts": {"drop": 5, "base": 85}}
