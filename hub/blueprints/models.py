"""Names live in one place. Small model first, large one only when a check fails."""
MODELS = {  # the only file that knows a vendor's model name
    "reader-small": {"id": "vendor-a/small-2026-10", "retires": "2027-10-01", "backup": "vendor-b/mini-3"},
    "reader-large": {"id": "vendor-a/large-2026-11", "retires": "2027-11-01", "backup": "vendor-b/pro-3"},
}

def check(invoice, record):
    """Things a person would look up. No model needed."""
    problems = []
    if round(sum(invoice["lines"]) + invoice["tax"], 2) != invoice["total"]:
        problems.append("lines and tax don't add up to the total")
    if invoice["supplier"] not in record:
        problems.append("unknown supplier")
    return problems

def read_invoice(document, record, call):
    problems = []
    for alias in ("reader-small", "reader-large"):
        answer = call(MODELS[alias]["id"], document, problems)  # the next model sees what was wrong
        problems = check(answer, record)
        if not problems:
            return {**answer, "answered_by": MODELS[alias]["id"]}
    return {"needs_person": True, "problems": problems}

def fake(model, document, problems):
    good = {"lines": [100.0, 50.0], "tax": 31.5, "total": 181.5, "supplier": "S-1"}
    return good if "large" in model else {**good, "total": 180.0}

assert read_invoice("pdf", {"S-1"}, fake)["answered_by"] == "vendor-a/large-2026-11"
assert read_invoice("pdf", {"S-9"}, fake)["needs_person"]
