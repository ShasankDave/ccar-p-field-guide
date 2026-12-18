"""Shared helpers for the recipes. Standard library only.

Every recipe runs offline and checks its own result. Recipes that build a real
Messages API request also accept --live, which sends it with the official
`anthropic` SDK when ANTHROPIC_API_KEY is set.
"""
import json
import os
import sys


def check(condition, message):
    """Print a passing check, or stop with a non-zero exit code."""
    if not condition:
        raise SystemExit(f"FAILED  {message}")
    print(f"  ok    {message}")


def table(head, rows):
    """Print a plain aligned table."""
    rows = [[str(c) for c in row] for row in rows]
    widths = [max(len(r[i]) for r in [list(head), *rows]) for i in range(len(head))]
    for row in [list(head), ["-" * w for w in widths], *rows]:
        print("  " + "  ".join(c.ljust(w) for c, w in zip(row, widths)).rstrip())
    print()


def live(request):
    """Send `request` only when --live was passed. Returns None offline."""
    if "--live" not in sys.argv:
        print("  (offline: add --live and set ANTHROPIC_API_KEY to send this request)")
        return None
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("--live needs ANTHROPIC_API_KEY in the environment")
    import anthropic  # pip install anthropic

    response = anthropic.Anthropic().messages.create(**request)
    print(json.dumps(response.usage.model_dump(), indent=2, default=str))
    return response
