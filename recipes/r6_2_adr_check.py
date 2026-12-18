"""6.2 Check a decision record for ignored constraints and false certainty."""
import re

from _kit import check, table

SECTIONS = ["Context", "Constraints", "Options", "Decision", "Consequences", "Residual risks", "Review"]
STAKEHOLDERS = {"Legal": "residency", "Operations": "on-call", "Finance": "cost"}
OVERCLAIMS = r"\b(won't hallucinate|will never|guarantees? (correct|accurate)|eliminates? (errors|risk)|always correct)\b"

DRAFT = """## Context
We need a claims assistant this quarter.
## Decision
Use a cloud surface. Claude won't hallucinate because we use RAG.
"""

FINAL = """## Context
Claims staff spend 11 minutes finding the right clause. Measured on 14 December 2026.
## Constraints
Legal: EU residency for claim files. Operations: no new on-call rota. Finance: cost under 0.08 per claim.
## Options
A. Managed Agents: rejected, sessions are stored by the vendor.
B. Messages API loop in our service: chosen.
C. Full-corpus context: rejected, 2 million tokens do not fit.
## Decision
Option B with claude-sonnet-5-5, contextual index, citations required.
## Consequences
We own the loop, retries and upgrades. The claims platform team carries the pager it already has.
## Residual risks
Unsupported claims: 3% on 200 cases x 2 trials, noise about 5 points. Control: citation check. Owner: claims lead.
Model retirement: owner: platform lead.
## Review
When the model is deprecated, or on 1 June 2027.
"""


def review(text):
    found = [f"missing section: {s}" for s in SECTIONS if f"## {s}" not in text]
    found += [f"{who} is ignored: nothing on {topic}" for who, topic in STAKEHOLDERS.items() if topic not in text.lower()]
    found += [f"overclaim: \"{m[0]}\"" for m in re.finditer(OVERCLAIMS, text, re.I)]
    risks = text.partition("## Residual risks")[2].partition("## ")[0]
    if risks and "owner" not in risks.lower():
        found.append("a residual risk has no owner")
    return found


table(("finding in the draft",), [(f,) for f in review(DRAFT)])
check(len(review(DRAFT)) == 9, "five sections, three stakeholders and one overclaim")
check(review(FINAL) == [], "the revision passes")
check("noise" in FINAL, "the revision says how uncertain its own number is")
print("\n" + FINAL)
