"""Three questions before a tuned model ships: better, still able, and worth it?"""

def verdict(prompted, tuned, old_before, old_after, requests, big, small, build, upkeep, months=12):
    """Scores are shares. Prices are per 1,000 requests, build and upkeep in the same currency."""
    if tuned < prompted:
        return "no: the best prompt still wins"
    if old_before - old_after > 0.02:
        return f"no: it forgot {100 * (old_before - old_after):.0f} points of what it could do"
    saving = requests / 1000 * (big - small) - upkeep
    if saving <= 0:
        return "no: the upkeep costs more than it saves"
    pays_back = build / saving
    return f"yes: pays for itself in {pays_back:.0f} months" if pays_back <= months else "no: the base model will be replaced first"

def mix(new, general, share=0.5):
    """Half general examples, so the model doesn't forget the rest of its job."""
    n = int(len(new) * share / (1 - share))
    return new + general[:n]

money = dict(requests=500_000, big=12, small=2, build=20_000, upkeep=2_500)
assert verdict(.91, .93, .88, .87, **money) == "yes: pays for itself in 8 months"
assert verdict(.91, .95, .88, .71, **money) == "no: it forgot 17 points of what it could do"
assert verdict(.91, .93, .88, .88, **{**money, "requests": 100_000}).startswith("no: the upkeep")
assert len(mix(["new"] * 120, ["old"] * 500)) == 240
