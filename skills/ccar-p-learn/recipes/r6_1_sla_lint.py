"""6.1 Find promises that the design cannot keep, and offer a replacement."""
import re

from _kit import check, table

DESIGN = {"features": {"batches"}, "max_tool_calls": 8, "seconds_per_call": 1.5, "region_pinned": False}

DRAFT = [
    "The assistant will never give an incorrect answer.",
    "Every request completes within 2 seconds.",
    "No customer data is stored by any vendor at any time.",
    "The service is available 100% of the time.",
    "The system will always use the same model version.",
    "Staff can override any answer from the review screen.",
]


def review(line):
    text = line.lower()
    seconds = re.search(r"within (\d+) seconds", text)
    if re.search(r"never .*(incorrect|wrong)|100% accura", text):
        return "output varies", "at least 95% correct on the agreed 200-case set, unsure cases go to staff"
    if seconds and DESIGN["max_tool_calls"] * DESIGN["seconds_per_call"] > int(seconds[1]):
        return "8 calls x 1.5s is 12s", f"first words within {seconds[1]}s, p95 completion within 15s"
    if "no customer data is stored" in text and DESIGN["features"] & {"batches", "files api", "managed agents"}:
        return "the design uses batches", "drop batches, or state the 29-day batch retention"
    if "100% of the time" in text:
        return "upstream limits exist", "99.5% a month, with a queued mode when the model is unavailable"
    if "same model version" in text:
        return "models retire", "60 days' notice and a regression report before any model change"
    return None


findings = [(line, *review(line)) for line in DRAFT if review(line)]
table(("draft promise", "why it fails", "replacement"), findings)
check(len(findings) == 5, "five of six promises need work")
check(review(DRAFT[-1]) is None, "a promise the design supports is left alone")
check(all(re.search(r"\d", f[2]) for f in findings), "every replacement contains a number someone can check")
