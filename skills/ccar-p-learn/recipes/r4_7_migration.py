"""4.7 Check request code for breaking changes, then choose a migration path.

Rules come from Anthropic's migration reference for Opus 5.5 (December 2026).
"""
from datetime import date

from _kit import check, table

TODAY = date(2026, 12, 18)

BREAKS = [
    ("thinking.type enabled with budget_tokens", lambda r: "budget_tokens" in r.get("thinking", {}), "omit thinking, set output_config.effort"),
    ("thinking disabled", lambda r: r.get("thinking", {}).get("type") == "disabled", "omit thinking, lower the effort"),
    ("sampling parameters", lambda r: any(k in r for k in ("temperature", "top_p", "top_k")), "delete them"),
    ("forced tool_choice", lambda r: r.get("tool_choice", {}).get("type") in ("any", "tool"), "use auto, or structured outputs"),
]
SILENT = [("effort not set", lambda r: "effort" not in r.get("output_config", {}), "default is medium on Opus 5.5: set it")]


def scan(request):
    return ([("returns 400", n, fix) for n, hit, fix in BREAKS if hit(request)]
            + [("silent change", n, fix) for n, hit, fix in SILENT if hit(request)])


OLD = {"model": "claude-opus-4-5", "max_tokens": 8000, "temperature": 0.2,
       "thinking": {"type": "enabled", "budget_tokens": 4000}, "tool_choice": {"type": "any"}}
NEW = {"model": "claude-opus-5-5", "max_tokens": 8000, "output_config": {"effort": "high"}, "tool_choice": {"type": "auto"}}
table(("kind", "finding", "fix"), scan(OLD))
check([f[0] for f in scan(OLD)].count("returns 400") == 3 and scan(NEW) == [], "three hard breaks and one silent one, all fixed")


def choose(retires, regression, wording_only=0.0, lead_days=45):
    """regression: share of cases lost. wording_only: the part that is only phrased differently."""
    real, days = regression - wording_only, (retires - TODAY).days
    steps = []
    if wording_only > 0:
        steps.append("re-baseline")
    if real <= 0.01:
        return " + ".join(steps + ["migrate"])
    if real <= 0.05 or days < lead_days:
        return " + ".join(steps + ["re-tune", "migrate in steps"])
    return " + ".join(steps + ["pin with an owner and a date"])


CASES = {
    "retires 22 Jan 2027, 2 points real loss": (date(2027, 1, 22), 0.02, 0.0),
    "9 points lost, 7 are wording": (date(2027, 6, 1), 0.09, 0.07),
    "12 points lost, date far away": (date(2027, 12, 1), 0.12, 0.0),
    "no loss": (date(2027, 6, 1), 0.0, 0.0),
}
paths = {n: choose(*c) for n, c in CASES.items()}
table(("situation", "path"), paths.items())
check("re-baseline" in paths["9 points lost, 7 are wording"], "a stale baseline is fixed before the prompt is")
check(paths["12 points lost, date far away"].startswith("pin"), "deferring is allowed only with an owner and a date")
