# ADR 0006: Don't tune the support agent. Tune the ticket sorter with LoRA

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: tuning

## Context

Two requests came in. The support team wants the agent tuned on our policies. The operations team sorts a very large number of tickets with a big model and wants it cheaper.

## What matters

- Policies change weekly and must be traceable.
- Sorting is narrow, stable and easy to score.
- Don't lose skills the model already has.

## Options

| Option | New task, % | Old task, % | Weights trained |
| --- | --- | --- | --- |
| No training | 9.9 | 96.9 | 0 |
| LoRA, rank 16 | 84.3 | 67.2 | 4,256 |
| Full tuning | 85.9 | 45.4 | 7,210 |
| LoRA, rank 16, + replay | 83.1 | 94 | 4,256 |
| Full tuning + replay | 85.3 | 92.6 | 7,210 |

These figures come from a toy network. They show the pattern to look for, not what a language model will score.

## Decision

The support agent keeps retrieval and isn't tuned. A tuned model would go stale within a week and couldn't cite its source.

For sorting, we tune a small open model with a LoRA adapter and mix in general examples. It ships only if it matches the big model on our cases and loses nothing on the regression set.

## Consequences

- Good: the dataset and the adapter belong to us.
- Bad: we now host a model and have to retrain it.
- Bad: if the base model is retired, we start again.

## How we'll check

- Same gate as ADR 0001, plus the regression set.
- Compare with the newest small model without tuning, every quarter.

## Evidence to keep

- Data origin, licence and removals.
- Base version, adapter hash, settings and scores.

## Revisit when

- Monthly volume falls below the break-even point.
- An untuned small model matches it.
