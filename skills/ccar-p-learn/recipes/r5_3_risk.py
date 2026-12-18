"""5.3 Rank risks by exposure, then show what one control changes. Scores are examples."""
from _kit import check, table

RISKS = [
    # name, area, likelihood 0-1, impact 1-10, uncontrolled share 0-1, owner
    ("Unpinned MCP server beside prod credentials", "supply chain", 0.35, 10, 1.0, "Platform"),
    ("No spend cap on a public loop", "quota", 0.50, 6, 1.0, "Service owner"),
    ("Injection through inbound email", "attack surface", 0.60, 8, 0.3, "Security"),
    ("Unsupported claim in a summary", "failure mode", 0.40, 5, 0.5, "Product"),
    ("Awkward tone", "failure mode", 0.60, 1, 1.0, "Product"),
]


def rank(risks):
    return sorted(((l * i * u, n, a, o) for n, a, l, i, u, o in risks), reverse=True)


before = rank(RISKS)
table(("exposure", "risk", "area", "owner"), [(f"{e:.2f}", n, a, o) for e, n, a, o in before])
check({r[2] for r in before} == {"supply chain", "quota", "attack surface", "failure mode"}, "all four areas are covered")
check(before[-1][1] == "Awkward tone", "the likeliest risk ranks last, because little follows from it")

# Control: allowlist and pin MCP servers, and remove production credentials from laptops.
after = rank([(n, a, l, i, 0.1 if a == "supply chain" else u, o) for n, a, l, i, u, o in RISKS])
print("  after pinning servers and removing credentials, the order is:")
table(("exposure", "risk"), [(f"{e:.2f}", n) for e, n, *_ in after])
check(after[0][1].startswith("No spend cap"), "one control moves the top risk: rank again after every change")
