"""10% first, graded live, and a switch back that nobody has to press."""
from math import sqrt

PLAN = {"first_share": 0.10, "hours": 4, "normal_failures": 0.05, "alarm": 2.6, "at_least": 20}

def alarm(failed, graded):
    p = PLAN["normal_failures"]
    return graded >= PLAN["at_least"] and failed / graded - p > PLAN["alarm"] * sqrt(p * (1 - p) / graded)

def release(bundle, previous, hourly_grades, route):
    """bundle: one version for prompt, model, tools and index together."""
    failed = graded = 0
    route({bundle: PLAN["first_share"], previous: 1 - PLAN["first_share"]})
    for hour, (bad, n) in enumerate(hourly_grades, 1):
        failed, graded = failed + bad, graded + n
        if alarm(failed, graded):
            route({previous: 1.0})
            return f"rolled back after {hour} h: {failed} of {graded} failed"
        if hour == PLAN["hours"]:
            route({bundle: 1.0})
    return "live for everyone"

routes = []
assert release("v42", "v41", [(1, 10), (0, 10), (1, 10), (0, 10)], routes.append) == "live for everyone"
assert routes[-1] == {"v42": 1.0}
assert release("v43", "v42", [(3, 10), (4, 10), (3, 10)], routes.append).startswith("rolled back after 2 h")
assert routes[-1] == {"v42": 1.0}
