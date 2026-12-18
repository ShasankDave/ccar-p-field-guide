"""2.2 Lint a system prompt for the gaps that cause inconsistent output.

A keyword linter is a first pass, not a judge. Confirm each finding against real failures.
"""
import re

from _kit import check, table

RULES = [
    ("no scope", lambda p: not re.search(r"\b(only|scope|handle|responsible for)\b", p, re.I), "Say what is in and out of scope"),
    ("no output format", lambda p: not re.search(r"\b(json|format|sentences|bullet|table|schema)\b", p, re.I), "State the shape of the answer"),
    ("no fallback", lambda p: not re.search(r"\b(if (you are |you're )?(unsure|unclear|missing)|don't know|hand off|escalate)\b", p, re.I), "Say what to do when unsure"),
    ("breaks the cache", lambda p: bool(re.search(r"\{(now|date|time|user|name|session)[^}]*\}|20\d\d-\d\d-\d\d", p, re.I)), "Move per-request values into messages"),
    ("shouting", lambda p: len(re.findall(r"\b(NEVER|ALWAYS|IMPORTANT|MUST)\b", p)) > 3, "Replace stacked rules with one reason and an example"),
]


def lint(prompt):
    return [(name, fix) for name, broken, fix in RULES if broken(prompt)]


BEFORE = "Today is {date}. You are a support bot. Be helpful and answer the user's question."
AFTER = """You are the order-support assistant for an online shop.

Scope: handle order status, returns and delivery only. Hand off billing questions by
setting "route" to "billing".

Use only facts from the order record in the conversation. If a fact is missing, say which
one and ask for it. Choose your own wording: friendly, plain, at most three sentences.

Return JSON with the keys "route" and "reply"."""

table(("finding in the first prompt", "fix"), lint(BEFORE))
check({n for n, _ in lint(BEFORE)} == {"no scope", "no output format", "no fallback", "breaks the cache"}, "four gaps found")
check(lint(AFTER) == [], "the revision closes all of them")
check("Choose your own wording" in AFTER, "the revision still leaves room for valid variation")
