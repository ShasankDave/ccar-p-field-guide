"""3.1 Compare granted tools with a trace, then write a deny-by-default toolset."""
import json
from collections import Counter

from _kit import check, table

GRANTED = {  # tool: can it change or send anything?
    "web_search": False, "web_fetch": False, "read": False, "grep": False,
    "bash": True, "write": True, "send_email": True,
}
TRACE = ["web_search"] * 41 + ["web_fetch"] * 77 + ["read"] * 12 + ["grep"] * 5

used = Counter(TRACE)
rows = []
for tool, side_effect in GRANTED.items():
    action = "keep" if used[tool] else ("remove first" if side_effect else "remove")
    rows.append((tool, used[tool], "yes" if side_effect else "no", action))
table(("tool", "calls", "side effects", "action"), rows)

keep = [r[0] for r in rows if r[3] == "keep"]
# Managed Agents toolset shape: everything off, then an allowlist by name.
toolset = {
    "type": "agent_toolset_20260401",
    "default_config": {"enabled": False},
    "configs": [{"name": name, "enabled": True} for name in keep],
}
print(json.dumps(toolset, indent=2), "\n")

check(toolset["default_config"]["enabled"] is False, "new tools stay off until someone adds them")
check(not any(GRANTED[name] for name in keep), "the research worker has no side-effecting tool left")
check({"bash", "send_email"} <= {r[0] for r in rows if r[3] == "remove first"}, "unused tools with side effects go first")
