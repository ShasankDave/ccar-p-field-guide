# ADR 0010: Start each release with 10% of traffic for four hours

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: ops

## Context

Prompt changes go live for everyone at once. In November a change broke refunds in one language. Customers told us the next day.

## What matters

- Limit how many customers see a bad version.
- Ship a good version the same day.
- Undo without waiting for a person.

## Options

| Option | Extra failures | Hours to full release | Good releases rolled back, % |
| --- | --- | --- | --- |
| All at once, wait for complaints | {{ops|All at once, wait for complaints|harm}} | {{ops|All at once, wait for complaints|hours}} | {{ops|All at once, wait for complaints|false}} |
| All at once, automatic rollback | {{ops|All at once, automatic rollback|harm}} | {{ops|All at once, automatic rollback|hours}} | {{ops|All at once, automatic rollback|false}} |
| 1% for 4 h | {{ops|1% for 4 h|harm}} | {{ops|1% for 4 h|hours}} | {{ops|1% for 4 h|false}} |
| 10% for 4 h | {{ops|10% for 4 h|harm}} | {{ops|10% for 4 h|hours}} | {{ops|10% for 4 h|false}} |
| 25% for 24 h | {{ops|25% for 24 h|harm}} | {{ops|25% for 24 h|hours}} | {{ops|25% for 24 h|false}} |

## Decision

A release goes to 10% of traffic for four hours. We grade a fifth of live answers. If they look clearly worse than normal, traffic switches back by itself.

Longer and larger first steps saved few failures and cost most of a day. One percent was too little traffic to show a problem.

## Consequences

- Good: no one has to be awake for a rollback.
- Bad: some good releases get rolled back by chance. We rerun those once.
- Bad: at night there's less traffic, so we release in the morning.

## How we'll check

- Release a version with a known fault every quarter and time the rollback.
- Compare live grades with human labels each month.

## Evidence to keep

- Bundle version, start, share and end of each step.
- Alarms, rollbacks and their cause.
- The timeline that an incident report under DORA would need, if we are in scope.

## Revisit when

- Traffic halves or doubles.
- More than one good release in ten is rolled back.
