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
| Retry twice | 546 | 96.86 | 0 |
| Retry twice, one key | 245.6 | 99.96 | 0 |
| Key + lookup + argument check | 105.2 | 99.99 | 0 |
| All checks, person on top 20% | 85.2 | 99.99 | 394 |
| Person on every call, no code checks | 317.6 | 96.9 | 2,000 |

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
