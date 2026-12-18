"""1.6 Solve for a deployment surface and runtime.

The tables below copy a few rows from the official platform-availability and
data-retention pages (read December 2026). Check the live pages before a real decision.
"""
from _kit import check, table

SURFACES = {
    "Claude API": {"processor": "Anthropic",
                   "features": {"batches", "files", "mcp_connector", "inference_geo", "managed_agents"}},
    "Amazon Bedrock": {"processor": "AWS", "features": {"managed_agents"}},
    "Google Vertex AI": {"processor": "Google", "features": set()},
    "Microsoft Foundry": {"processor": "Anthropic",  # files: only when hosted on Anthropic
                          "features": {"files", "mcp_connector"}},
}
RUNTIMES = {
    "Messages API loop": {"hosted_by": "you", "vendor_stores_sessions": False, "custom_gate": True},
    "Agent SDK / headless Claude Code": {"hosted_by": "you", "vendor_stores_sessions": False, "custom_gate": True},
    "Claude Managed Agents": {"hosted_by": "Anthropic", "vendor_stores_sessions": True, "custom_gate": True},
}


def solve(processor=None, features=(), zero_retention=False, want_hosting=False):
    surfaces = [s for s, f in SURFACES.items()
                if (processor is None or f["processor"] == processor) and set(features) <= f["features"]]
    runtimes = []
    for name, r in RUNTIMES.items():
        if zero_retention and r["vendor_stores_sessions"]:
            continue
        if want_hosting and r["hosted_by"] == "you":
            continue
        runtimes.append(name)
    return surfaces, runtimes


CASES = {
    "Bank, AWS must be the data processor": dict(processor="AWS"),
    "Same bank, also needs Batches": dict(processor="AWS", features=("batches",)),
    "Hospital, no stored sessions": dict(zero_retention=True),
    "Startup, wants the loop hosted": dict(want_hosting=True, features=("managed_agents", "files")),
}
answers = {name: solve(**c) for name, c in CASES.items()}
table(("workload", "surfaces", "runtimes"),
      [(n, ", ".join(s) or "none", ", ".join(r)) for n, (s, r) in answers.items()])

check(answers["Bank, AWS must be the data processor"][0] == ["Amazon Bedrock"], "a processor requirement decides the surface")
check(answers["Same bank, also needs Batches"][0] == [], "adding Batches leaves no surface: renegotiate a constraint")
check("Claude Managed Agents" not in answers["Hospital, no stored sessions"][1], "a no-storage rule excludes Managed Agents")
