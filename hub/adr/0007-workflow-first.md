# ADR 0007: Run refunds as a workflow, and send the odd cases to an agent

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: flow

## Context

Refund cases follow six steps. About one in five is different: a split payment, a closed account, a missing order. A prototype runs one agent for everything. It's flexible, but slow and hard to explain.

## What matters

- Standard cases must run the same way every time.
- Unusual cases shouldn't all land on a person.
- We must be able to say why a refund was paid.

## Options

| Option | Handled right, % | Thousand tokens | Calls in a row |
| --- | --- | --- | --- |
| Fixed workflow | 77.6 | 18 | 6 |
| One agent, checked steps | 96.3 | 61.1 | 9.9 |
| Workflow, checked agent for the rest | 95.7 | 34.7 | 8.5 |
| Lead with 3 workers | 71.6 | 46.4 | 4.5 |

## Decision

Code runs the six steps. A router sends cases that don't fit to one agent, and code checks each of its steps.

The agent alone scored about the same but used far more tokens, and it would put the model in charge of cases that need no judgement.

## Consequences

- Good: four in five refunds no longer depend on a model's plan.
- Bad: we maintain two paths.
- Bad: a case that the router sorts wrongly fails on the standard path. We watch that number.

## How we'll check

- Label 200 cases as standard or unusual and test the router.
- Compare agent step success each month. Below 95%, add checks or tools.

## Evidence to keep

- The path each case took, and why.
- State before and after each step that moves money.

## Revisit when

- More than a third of cases go to the agent. The workflow then needs a new branch.
- A new model passes 99% of steps without checks.
