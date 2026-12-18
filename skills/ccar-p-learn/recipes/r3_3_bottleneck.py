"""3.3 Split the wait into parts, then test each lever against the biggest part."""
from _kit import check, table


def seconds(calls=1, ttft=0.8, output=1_500, speed=200, outside=0.7):
    """task time = calls x time to first token + output tokens / speed + everything else"""
    return {"first token": calls * ttft, "output": output / speed, "outside the model": outside}


LEVERS = {
    "cache the prompt": dict(ttft=0.4),
    "halve the output": dict(output=750),
    "faster retrieval": dict(outside=0.4),
    "merge calls into one": dict(calls=1),
}


def report(name, base):
    parts = seconds(**base)
    total = sum(parts.values())
    gains = {lever: total - sum(seconds(**{**base, **change}).values()) for lever, change in LEVERS.items()}
    table((name, "seconds"), [(k, f"{v:.1f}") for k, v in parts.items()] + [("total", f"{total:.1f}")])
    table(("lever", "saves"), [(k, f"{v:.2f}s") for k, v in sorted(gains.items(), key=lambda g: -g[1])])
    return max(parts, key=parts.get), max(gains, key=gains.get)


part, lever = report("long answers", {})
check((part, lever) == ("output", "halve the output"), "output dominates, so caching barely helps here")
part, lever = report("tool loop", dict(calls=12, ttft=0.8, output=900))
check(part == "first token" and lever == "merge calls into one", "in a 12-call loop, calls dominate and merging them wins")
