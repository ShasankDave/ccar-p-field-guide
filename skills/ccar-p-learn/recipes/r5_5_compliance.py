"""5.5 Check a design against the official eligibility table.

Rows copied from "API and data retention" (read December 2026). Your signed
agreement decides. This recipe is a study aid, not compliance advice.
"""
import re

from _kit import check, table

ELIGIBLE = {  # feature: (zero data retention, HIPAA)
    "messages": (True, True), "prompt caching": (True, True), "structured outputs": (True, True),
    "adaptive thinking": (True, True), "memory tool": (True, True), "inference_geo": (True, True),
    "context editing": (True, False), "threshold compaction": (True, False), "tool search": (True, False),
    "batches": (False, False), "files api": (False, False), "code execution": (False, False),
    "mcp connector": (False, False), "agent skills (api)": (False, False), "managed agents": (False, False),
}


def review(features, regime):
    column = {"ZDR": 0, "HIPAA": 1}[regime]
    return [f for f in features if not ELIGIBLE[f][column]]


DESIGN = ["messages", "prompt caching", "structured outputs", "threshold compaction", "tool search", "batches"]
table(("feature", "ZDR", "HIPAA"), [(f, *("yes" if e else "NO" for e in ELIGIBLE[f])) for f in DESIGN])
check(review(DESIGN, "ZDR") == ["batches"], "under ZDR only batches must go")
check(review(DESIGN, "HIPAA") == ["threshold compaction", "tool search", "batches"], "HIPAA removes two more: the lists differ")

EVIDENCE = [
    ("Inference stays in the US", "inference_geo on every request", "request logs show the value", "Platform"),
    ("No prompts kept after the response", "ZDR, eligible features only", "contract, feature scan in CI", "Legal"),
    ("Only authorized staff see records", "per-tenant keys and access checks", "access log, denied-request test", "Security"),
    ("Personal data is minimized", "redact before the request", "redaction test results", "Data protection"),
]
table(("obligation", "control", "evidence", "owner"), EVIDENCE)
check(all(all(row) for row in EVIDENCE), "every obligation has a control, evidence and an owner")


def schema_is_clean(schema, personal_terms):
    """Schemas are cached apart from messages, so they must not hold personal data."""
    text = str(schema).lower()
    return not any(term in text for term in personal_terms)


check(not schema_is_clean({"enum": ["Jan Jansen", "other"]}, ["jan jansen"]), "a patient name in an enum is caught")


# Redact before the request, isolate tenants in code, and log without the content.
PATTERNS = {"email": r"[\w.+-]+@[\w-]+\.[\w.]+", "phone": r"\+\d[\d ]{7,}\d", "record": r"\bMRN-\d+\b"}
RECORDS = {"clinic-a": ["MRN-1001 called from +31 20 555 0100"], "clinic-b": ["MRN-2002 wrote from kim@example.org"]}
AUDIT = []


def redact(text):
    found = []
    for name, pattern in PATTERNS.items():
        text, n = re.subn(pattern, f"[{name}]", text)
        found += [name] * n
    return text, found


def read_records(signed_in_tenant, requested_tenant):
    """The tenant comes from the session, never from the model's arguments."""
    allowed = signed_in_tenant == requested_tenant
    AUDIT.append((signed_in_tenant, f"read {requested_tenant}", "ok" if allowed else "DENIED"))
    return [redact(r)[0] for r in RECORDS[requested_tenant]] if allowed else []


safe = read_records("clinic-a", "clinic-a")
blocked = read_records("clinic-a", "clinic-b")
print()
table(("tenant", "action", "result"), AUDIT)
check(safe == ["[record] called from [phone]"], "personal data is replaced before any request is built")
check(blocked == [] and AUDIT[-1][2] == "DENIED", "a tenant can't read another tenant, and the attempt is logged")
check(not any(re.search(p, str(AUDIT)) for p in PATTERNS.values()), "the audit log itself holds no personal data")
