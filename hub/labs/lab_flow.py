"""Six ways to run the same six-step case. 100,000 simulated cases for each design."""
import numpy as np

N, STEPS, UNUSUAL = 100_000, 6, 0.20   # one case in five doesn't fit the standard path
CODE_STEP, AGENT_STEP, HANDOFF = 0.995, 0.975, 0.97  # chance that a step, or a handoff between agents, goes right
CAUGHT, ROUTER = 0.80, 0.95            # a check catches this share of wrong steps; a router sorts cases this well
EXTRA = 3                              # extra steps an agent takes on an unusual case
PROMPT, GROWTH = 3.0, 1.2              # thousand tokens: fixed part of each call, and growth per step


def tokens(steps):
    """Each call sends the prompt and everything so far."""
    return steps * PROMPT + GROWTH * steps * (steps - 1) / 2


def agent(r, odd, checks=False):
    """Returns right, tokens, calls in a row."""
    steps = STEPS + EXTRA * odd + r.integers(0, 3, len(odd))  # agents wander a little
    step = 1 - (1 - AGENT_STEP) * ((1 - CAUGHT) if checks else 1)
    right = r.random(len(odd)) < step ** steps
    calls = steps * (1.3 if checks else 1)
    return right, tokens(steps) + (steps * 0.3 * PROMPT if checks else 0), calls


def run():
    out = []
    r = np.random.default_rng(11)
    odd = r.random(N) < UNUSUAL
    fixed = ~odd & (r.random(N) < CODE_STEP ** STEPS)
    flat = np.full(N, STEPS * PROMPT)          # every step gets only what it needs
    sent = np.where(odd, r.random(N) < ROUTER, r.random(N) > ROUTER)  # what the router calls unusual
    a, at, ac = agent(r, odd)
    c, ct, cc = agent(r, odd, True)

    def add(name, group, right, tok, calls, note):
        out.append({"name": name, "group": group, "note": note, "m": {"tokens": round(float(np.mean(tok)), 1), "right": round(100 * float(np.mean(right)), 1), "calls": round(float(np.mean(calls)), 1)}})

    add("Fixed workflow", "Workflow", fixed, flat, np.full(N, STEPS), "Code runs the six steps in order. Unusual cases fail.")
    add("One agent", "Agent", a, at, ac, "The model decides every step.")
    add("One agent, checked steps", "Agent", c, ct, cc, "Code or a second call checks each step, and a wrong step is redone.")
    add("Workflow, agent for the rest", "Hybrid", np.where(sent, a, fixed), np.where(sent, at, flat) + 1, np.where(sent, ac, STEPS) + 1, "A router sends unusual cases to an agent.")
    add("Workflow, checked agent for the rest", "Hybrid", np.where(sent, c, fixed), np.where(sent, ct, flat) + 1, np.where(sent, cc, STEPS) + 1, "As above, with each agent step checked.")
    for k in (2, 3, 4):  # a chain of specialists: shorter contexts, more handoffs
        steps = STEPS + EXTRA * odd + r.integers(0, 3, N)
        right = r.random(N) < AGENT_STEP ** steps * HANDOFF ** (k - 1)
        add(f"Chain of {k} agents", "Several agents", right, k * tokens(steps / k) + (k - 1) * 1.5, steps + k - 1, "Each agent does part of the work and hands over.")
    for k in (2, 3, 4):  # a lead with workers side by side
        steps = STEPS + EXTRA * odd + r.integers(0, 3, N)
        right = r.random(N) < AGENT_STEP ** (steps + 2) * HANDOFF ** k
        add(f"Lead with {k} workers", "Several agents", right, tokens(2) + k * tokens(steps / k) + 3 * k, 2 + steps / k, "Workers run side by side, and the lead combines their results.")
    return {"options": out, "facts": {"cases": N, "unusual": 20}}
