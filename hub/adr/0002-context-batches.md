# ADR 0002: Pin case facts and cut history in batches

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: context

## Context

Support sessions run to 60 turns with long tool results. We drop the oldest turn on each call. Agents forget the refund amount, and the bill went up when we turned the window on.

## What matters

- Never lose an amount, date or ID.
- Keep the prompt prefix stable, so that caching works.
- Stay well under the context limit.

## Options

| Option | Facts kept, % | Billed, thousand tokens | Peak, thousand tokens |
| --- | --- | --- | --- |
| Full history | 100 | 549 | 138 |
| Last 10 turns | 11.5 | 1,159 | 30.2 |
| Summarize at 50k | 79.4 | 301 | 51.5 |
| Case facts + batches, keep 10 | 96.2 | 404 | 50.8 |

## Decision

We keep a typed case-facts block after the system prompt. Code writes it from tool results. History may grow to 20 turns, then we cut it to 10 and update the block at the same moment.

Full history keeps every fact, but costs more and carries almost three times the context.

## Consequences

- Good: facts no longer depend on a summary.
- Good: the cache breaks once in ten turns, not on each call.
- Bad: a fact that code doesn't recognize is lost at the next cut.

## How we'll check

- Planted-fact test: 40 facts in a 60-turn session, on every release.
- Alert when the share of cached tokens falls below its usual level.

## Evidence to keep

- The case-facts block at each decision, with the source turn of each fact.
- Cached and uncached tokens per call.

## Revisit when

- The provider changes its cache price or lifetime.
- More than 5% of sessions need a fact that was cut.
