"""4.5 Walk a trace layer by layer and stop at the first broken one."""
from _kit import check, table


def classify(t):
    if t.get("stop_reason") in ("max_tokens", "refusal"):
        return "not a reasoning failure", f"handle stop_reason {t['stop_reason']} first"
    if t.get("tool_error") or t.get("subagent_failed"):
        return "tool or subagent error", "fix the tool, return is_error, retry if safe"
    if t.get("needs_fact") and not t.get("fact_retrieved"):
        return "retrieval failure", "fix chunking, hybrid search or the query"
    if t.get("needs_fact") and not t.get("fact_in_context"):
        return "retrieval failure", "found but cut: rerank or pass more chunks"
    if t.get("claim_unsupported"):
        return "hallucination", "require a source per claim, allow 'not found'"
    if t.get("stronger_model_passes"):
        return "model mismatch", "raise effort, then the tier, for this route"
    return "prompt failure", "name the missing instruction and add only that"


TRACES = {
    "policy page at rank 14, top 5 passed on": dict(needs_fact=True, fact_retrieved=True, fact_in_context=False),
    "CRM returned 500": dict(tool_error=True),
    "quotes a clause not in any source": dict(needs_fact=True, fact_retrieved=True, fact_in_context=True, claim_unsupported=True),
    "facts present, wrong multi-step tax": dict(needs_fact=True, fact_retrieved=True, fact_in_context=True, stronger_model_passes=True),
    "right facts, answered in the wrong language": dict(needs_fact=True, fact_retrieved=True, fact_in_context=True),
    "JSON cut off in the middle": dict(stop_reason="max_tokens"),
}
found = {name: classify(t) for name, t in TRACES.items()}
table(("trace", "class", "action"), [(n, *r) for n, r in found.items()])
check([r[0] for r in found.values()] == ["retrieval failure", "tool or subagent error", "hallucination", "model mismatch",
                                         "prompt failure", "not a reasoning failure"], "six traces, six different layers")
both = dict(tool_error=True, claim_unsupported=True)
check(classify(both)[0] == "tool or subagent error", "with two faults, fix the earlier layer and replay")
