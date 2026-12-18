# Example of a finished ADR

A fictional company with invented figures. Use it for the level of detail, not for its facts.

---

# ADR-0007: Run the claims assistant as our own loop on Vertex AI

- Status: accepted
- Date: 2026-12-18
- Decision owner: M. Jansen, claims platform
- Consulted: Legal, Operations, Finance, Claims

## Context

Claims staff need 11 minutes on average to find the policy clause that applies (measured on 200 claims, November 2026). We want an assistant that finds the clause, drafts the reasoning and proposes a payout. There are about 3,000 claims a day, with a peak of 600 an hour.

## Constraints

| Stakeholder | Constraint | Hard or preference |
|---|---|---|
| Legal | Google Cloud is the data processor for claim files | Hard |
| Legal | Personal data is not used in prompts unless it is needed | Hard |
| Claims | A person approves each payout | Hard |
| Finance | Model spend of at most $0.20 per claim | Hard |
| Operations | No new on-call rota | Preference |

## Options

| Option | Meets every hard constraint? | Cost per completed task | p95 latency | Why it won or lost |
|---|---|---|---|---|
| A. Claude Managed Agents | No | not calculated | not measured | Lost: not offered on Vertex AI |
| B. Own loop on Vertex AI, claude-opus-5-5 | Yes | $0.23 | 7 s | Won: lowest cost with rework included |
| C. Own loop on Vertex AI, claude-sonnet-5-5 | Yes | $0.30 | 4 s | Lost: cheaper calls, but more wrong claims to repair |

Cost per completed task is model spend plus the failure rate times $4 of rework. B: 0.15 + 2% x 4. C: 0.06 + 6% x 4.

## Decision

Option B. The processor requirement removed A, and cost per completed task decided between B and C. We use claude-opus-5-5 on Vertex AI, a contextual index over the policy documents, and a payout tool that only runs after a named claims handler approves the exact amount and account.

## Consequences

We gain control over the loop, the approval step and the logs. We give up hosted sessions and sandboxing, so we build retries, storage and isolation ourselves. The claims platform team runs it and adds it to the rota that it already has, which meets the preference of Operations.

## Evidence

B passed 98% and C passed 94% on 200 agreed claims x 2 trials. The noise floor is about 5 points, so the 4-point difference is not yet proven. We will add trials before launch: about 4 per claim are needed. Behavior at peak load has not been measured.

## Residual risks

| Risk | Size | Control | Owner | Signal that the control is failing |
|---|---|---|---|---|
| A cited clause does not support the answer | 3% of 200 claims | Citation check in code, handler reads the clause | Claims lead | Weekly sample above 5% |
| Instructions hidden in an uploaded document | Not measured | The payout tool ignores text from documents and needs approval | Security lead | A payout request without a matching claim |
| The model version is retired | Certain, date unknown | Regression suite and an upgrade plan | Platform lead | Deprecation notice |

## Strongest argument against

C answers almost twice as fast and costs less than half per call. If rework turns out to cost under about $2.25 a claim, C becomes the cheaper option. Finance confirmed $4 from last year's corrections, so B stays, and we check that figure again at the review.

## Review

On 1 June 2027, or earlier when the model is deprecated, prices change, rework falls below $2.50 a claim, or volume passes 6,000 claims a day.
