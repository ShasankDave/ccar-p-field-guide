"""1.2 Find the component that fails first. Example limits are invented: use your own."""
from _kit import check, table


def load(rpm, prefix, tail, output, cached):
    """Return demand / capacity for each component at `rpm` requests a minute."""
    uncached = tail if cached else prefix + tail  # cache reads skip the limit on most models
    demand = {
        "requests/min": rpm,
        "input tokens/min": rpm * uncached,
        "output tokens/min": rpm * output,
        "vector store queries/min": rpm,
        "ticket system writes/min": rpm * 0.2,
    }
    capacity = {
        "requests/min": 4_000,
        "input tokens/min": 2_000_000,
        "output tokens/min": 400_000,
        "vector store queries/min": 3_000,
        "ticket system writes/min": 300,
    }
    return {k: demand[k] / capacity[k] for k in demand}


def worst(ratios):
    return max(ratios, key=ratios.get)


before = load(400, 9_000, 3_000, 600, cached=False)
after = load(400, 9_000, 3_000, 600, cached=True)
table(("component", "no cache", "cached prefix"), [(k, f"{before[k]:.0%}", f"{after[k]:.0%}") for k in before])

check(worst(before) == "input tokens/min" and before[worst(before)] > 1, "input tokens fail first without caching")
check(max(after.values()) < 1, "caching the stable prefix brings every component under its limit")
longer = load(400, 9_000, 3_000, 1_200, cached=True)
check(worst(longer) == "output tokens/min" and longer[worst(longer)] > 1, "longer answers move the constraint to output tokens")
