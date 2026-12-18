# ADR 0008: Try the small model first, and move up when a check fails

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: models

## Context

Invoice reading runs on our largest model. It's accurate, and it's most of the bill. Totals, tax and supplier number can all be checked against other records.

## What matters

- At least 95% right.
- Cut the cost per invoice.
- No single vendor may stop the process.

## Options

| Option | Right, % | Cost, small = 1 | Calls in a row |
| --- | --- | --- | --- |
| Always medium | {{models|Always medium|right}} | {{models|Always medium|cost}} | {{models|Always medium|calls}} |
| Always large | {{models|Always large|right}} | {{models|Always large|cost}} | {{models|Always large|calls}} |
| Router, cut at 0.4 | {{models|Router, cut at 0.4|right}} | {{models|Router, cut at 0.4|cost}} | {{models|Router, cut at 0.4|calls}} |
| Small, then large, code check | {{models|Small, then large, code check|right}} | {{models|Small, then large, code check|cost}} | {{models|Small, then large, code check|calls}} |
| All three in turn, code check | {{models|All three in turn, code check|right}} | {{models|All three in turn, code check|cost}} | {{models|All three in turn, code check|calls}} |

## Decision

Every invoice starts on the small model. Code checks the total, the tax and the supplier. If a check fails, it moves to the medium model, then the large one.

We turned down a router. It has to guess the difficulty, and in this comparison the medium model alone did nearly as well for half the cost.

## Consequences

- Good: most invoices never reach the large model.
- Bad: hard invoices take three calls, so they're slower.
- Bad: a wrong answer that passes the checks stays. We sample for those.

## How we'll check

- 300 labelled invoices for each model, before any version change.
- A swap rehearsal to the second vendor, twice a year.

## Evidence to keep

- Model and exact version for each answer.
- Which check failed and where the invoice went next.
- Retirement dates, with an owner.

## Revisit when

- More than 60% of invoices move up. About 42% did in this comparison.
- Prices or retirement dates change.
