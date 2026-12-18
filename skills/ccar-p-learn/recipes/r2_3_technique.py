"""2.3 Match a technique to the failure you observed, then build the request."""
import json

from _kit import check, live, table

FIXES = {
    "wrong shape": "structured output",
    "wrong tone or boundary": "few-shot examples",
    "wrong multi-step logic": "thinking with higher effort",
    "missing facts": "retrieval",
    "none": "zero-shot",
}

INVOICE = "Invoice 118. Page 1: widgets 240.00. Page 2: shipping 12.50, tax 50.50."
SCHEMA = {
    "type": "object",
    "properties": {"lines": {"type": "array", "items": {"type": "number"}}, "total": {"type": "number"}},
    "required": ["lines", "total"],
    "additionalProperties": False,  # required on every object
}


def build(failure):
    request = {"model": "claude-sonnet-5-5", "max_tokens": 2000,
               "messages": [{"role": "user", "content": f"Extract every line amount and the total.\n\n{INVOICE}"}]}
    config = {}
    if failure in ("wrong shape", "wrong multi-step logic"):
        config["format"] = {"type": "json_schema", "schema": SCHEMA}
    if failure == "wrong multi-step logic":
        request["thinking"] = {"type": "adaptive"}
        config["effort"] = "high"
    if config:
        request["output_config"] = config
    return request


def verify(answer):
    """The schema guarantees the shape. Only code can confirm the arithmetic."""
    return abs(sum(answer["lines"]) - answer["total"]) < 0.005


table(("observed failure", "cheapest fix"), FIXES.items())
request = build("wrong multi-step logic")
print(json.dumps(request["output_config"], indent=2)[:160], "...\n")
check("budget_tokens" not in json.dumps(request), "no fixed thinking budget: current models reject it")
check("tool_choice" not in request, "no forced tool call just to get JSON")
check(not verify({"lines": [240.0, 12.5], "total": 303.0}), "valid JSON with a missed page is caught by the sum")
check(verify({"lines": [240.0, 12.5, 50.5], "total": 303.0}), "the correct extraction passes")
response = live(request)
if response is not None:
    text = next(b.text for b in response.content if b.type == "text")
    check(verify(json.loads(text)), "the live answer adds up")
