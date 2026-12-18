#!/usr/bin/env python3
"""Run every lab, mark the frontier on the two chart axes and write results.json.  python hub/labs/run.py [--check]"""
import importlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from common import frontier  # noqa: E402

METRICS = {  # the first two are the chart's axes
    "flow": {"tokens": ["Thousand tokens per case", "low"], "right": ["Cases handled right, %", "high"], "calls": ["Calls in a row", "low"]},
    "models": {"cost": ["Cost per task, small model = 1", "low"], "right": ["Right answers, %", "high"], "calls": ["Calls in a row", "low"]},
    "security": {"blocked": ["Honest tasks blocked, %", "low"], "attack": ["Adaptive attacks that succeed, %", "low"], "minutes": ["Review minutes per 1,000 tasks", "low"]},
    "ops": {"hours": ["Hours until everyone has it", "low"], "harm": ["Extra failures from a bad release", "low", "log"], "false": ["Good releases rolled back, %", "low"]},
    "rag": {"tokens": ["Tokens sent per question", "low", "log"], "recall": ["Needed passages found, %", "high"], "build": ["Summaries to write", "low"]},
    "context": {"cost": ["Input billed per session, thousand tokens", "low"], "facts": ["Facts still available at the end, %", "high"], "peak": ["Largest context, thousand tokens", "low"]},
    "mcp": {"tokens": ["Tool tokens per request", "low", "log"], "reach": ["Right tool within reach, %", "high"], "extra": ["Extra model turns", "low"]},
    "tools": {"human": ["Approval time, minutes per 1,000 payments", "low"], "harm": ["Harmful payments per 10,000", "low"], "done": ["Valid payments completed, %", "high"]},
    "evals": {"calls": ["Model calls per comparison", "low", "log"], "catch": ["Chance to catch a 5-point drop, %", "high"], "people": ["Reviewer hours", "low"]},
    "tuning": {"old": ["Old task still right, %", "high"], "new": ["New task right, %", "high"], "params": ["Weights trained", "low"]},
}


def results():
    out = {}
    for lab, metrics in METRICS.items():
        r = importlib.import_module("lab_" + lab).run()
        best = set(frontier(r["options"], {k: m[1] for k, m in list(metrics.items())[:2]}))
        for i, o in enumerate(r["options"]):
            o["front"] = i in best
        out[lab] = {"metrics": metrics, **r}
    return json.loads(json.dumps(out))


if __name__ == "__main__":
    new, path = results(), HERE / "results.json"
    if "--check" in sys.argv:
        old = json.loads(path.read_text())
        same = all(abs(v - o["m"][k]) <= max(1.5, abs(v) * .03) for lab in new for n, o in zip(new[lab]["options"], old[lab]["options"]) for k, v in n["m"].items())
        raise SystemExit(0 if same else "results.json no longer matches the labs")
    path.write_text(json.dumps(new, indent=1) + "\n")
    for lab, r in new.items():
        print(f"\n{lab}: {r['facts']}")
        for o in r["options"]:
            print(" *" if o["front"] else "  ", o["name"], o["m"])
