"""Rolling out a release that may be bad. 3,000 simulated releases for each plan."""
import numpy as np

SIMS, PER_HOUR = 3000, 500          # requests an hour
OK, MILD, SEVERE = 0.05, 0.10, 0.50  # failure rate of a good version, and of two kinds of bad one
SHARE_SEVERE = 0.20                 # one bad release in five is severe
GRADED = 0.20                       # share of live answers that get graded
COMPLAINTS = {MILD: 24, SEVERE: 4}  # hours until people complain loudly enough, with no grading
Z = 2.6                             # roll back when the new version looks this many standard errors worse


def stage(r, share, hours, rate):
    """Hour in which the alarm goes off during a stage, or 0. Compares graded new answers with the known normal rate."""
    n = np.maximum(r.poisson(PER_HOUR * share * GRADED, (SIMS, hours)), 0).cumsum(1)
    bad = r.binomial(np.diff(n, axis=1, prepend=0), rate).cumsum(1)
    alarm = (n >= 20) & (bad / np.maximum(n, 1) - OK > Z * np.sqrt(OK * (1 - OK) / np.maximum(n, 1)))
    return np.where(alarm.any(1), alarm.argmax(1) + 1, 0)


mix = lambda mild, severe: (1 - SHARE_SEVERE) * mild + SHARE_SEVERE * severe


def plan(stages, seed=1, react=0):
    """stages: [(share, hours)]. Full traffic follows, watched for two days. Returns harm, hours to full release, false rollbacks."""
    r = np.random.default_rng(seed)
    out = {}
    for label, rate in (("mild", MILD), ("severe", SEVERE), ("good", OK)):
        live, harm, stopped = np.ones(SIMS, bool), np.zeros(SIMS), np.zeros(SIMS, bool)
        for share, hours in [*stages, (1.0, 48)]:
            at = stage(r, share, hours, rate)
            on = np.where(at > 0, np.minimum(at + react, hours + react), hours)
            harm += live * on * share * PER_HOUR * (rate - OK)
            stopped |= live & (at > 0)
            live &= at == 0
        out[label] = (harm.mean(), stopped.mean())
    return mix(out["mild"][0], out["severe"][0]), sum(h for _, h in stages), out["good"][1]


def run():
    out = []
    add = lambda name, group, harm, hours, false, note: out.append({"name": name, "group": group, "note": note, "m": {"hours": round(hours), "harm": round(float(harm)), "false": round(100 * float(false), 1)}})
    add("All at once, wait for complaints", "No canary", mix(*(COMPLAINTS[b] * PER_HOUR * (b - OK) for b in (MILD, SEVERE))), 0, 0, "No live grading. A mild fault is noticed after a day, a severe one after four hours.")
    h, t, f = plan([], react=2)
    add("All at once, person rolls back", "No canary", h, t, f, "Live answers are graded. A person needs two hours to act.")
    h, t, f = plan([])
    add("All at once, automatic rollback", "No canary", h, t, f, "Live answers are graded, and an alarm switches back at once.")
    for share in (1, 5, 10, 25):
        for hours in (4, 12, 24):
            h, t, f = plan([(share / 100, hours)])
            add(f"{share}% for {hours} h", f"Canary {share}%", h, t, f, "Then everyone. An alarm switches back at once.")
    for name, st in (("5% then 25%, 4 h each", [(.05, 4), (.25, 4)]), ("5, 25, 50%, 4 h each", [(.05, 4), (.25, 4), (.5, 4)]), ("1, 10, 50%, 8 h each", [(.01, 8), (.10, 8), (.5, 8)])):
        h, t, f = plan(st)
        add(name, "In steps", h, t, f, "Each step starts only if the last one was quiet.")
    return {"options": out, "facts": {"perhour": PER_HOUR, "graded": 20}}
