# ADR 0004: One key per payment, checks in code, people for the unusual

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: tools

## Context

The agent may pay supplier invoices. The payment API sometimes times out after it has paid. A retry wrapper was added in August, and duplicates started in September.

## What matters

- No payment twice, even when a reply is lost.
- Wrong or injected payments stopped before money moves.
- Reviewers see few enough cases to read them.

## Options

| Option | Harmful per 10,000 | Valid paid, % | Review minutes per 1,000 |
| --- | --- | --- | --- |
| Retry twice | {{tools|Retry twice|harm}} | {{tools|Retry twice|done}} | {{tools|Retry twice|human}} |
| Retry twice, one key | {{tools|Retry twice, one key|harm}} | {{tools|Retry twice, one key|done}} | {{tools|Retry twice, one key|human}} |
| Key + lookup + argument check | {{tools|Key + lookup + argument check|harm}} | {{tools|Key + lookup + argument check|done}} | {{tools|Key + lookup + argument check|human}} |
| All checks, person on top 20% | {{tools|All checks, person on top 20%|harm}} | {{tools|All checks, person on top 20%|done}} | {{tools|All checks, person on top 20%|human}} |
| Person on every call, no code checks | {{tools|Person on every call, no code checks|harm}} | {{tools|Person on every call, no code checks|done}} | {{tools|Person on every call, no code checks|human}} |

## Decision

Each invoice gets one idempotency key, made from the invoice number and amount before the first attempt. Code compares payee and amount with the invoice. If the outcome is unclear, the agent reads the status.

A person approves the largest 20%, plus every payment to a new payee. Size alone doesn't find injected payments, as the small step in the table shows.

## Consequences

- Good: a retry can't pay twice.
- Good: the model never decides whether a check applies.
- Bad: some wrong small payments to known payees will pass. A weekly sample looks for them.

## How we'll check

- A test that drops the reply after payment and expects one charge.
- An injection test with a hostile invoice, on every release.
- Reviewers get known-bad cases mixed in, to see if they still read.

## Evidence to keep

- Key, attempts, status and arguments for each payment.
- What the approver saw, the decision and the time.
- Incident reports that DORA Article 17 may ask for, if we are in scope.

## Revisit when

- The payment API changes its key rules.
- Reviewers approve more than 99% for a month.
