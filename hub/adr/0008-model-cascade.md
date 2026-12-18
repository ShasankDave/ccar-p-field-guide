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
| Always medium | 85.4 | 5 | 1 |
| Always large | 96.2 | 20 | 1 |
| Router, cut at 0.4 | 86.6 | 10.37 | 1 |
| Small, then large, code check | 95.3 | 9.48 | 1.42 |
| All three in turn, code check | 96.1 | 5.71 | 1.55 |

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
