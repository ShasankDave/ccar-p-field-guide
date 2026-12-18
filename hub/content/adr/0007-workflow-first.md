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
| Fixed workflow | {{flow|Fixed workflow|right}} | {{flow|Fixed workflow|tokens}} | {{flow|Fixed workflow|calls}} |
| One agent, checked steps | {{flow|One agent, checked steps|right}} | {{flow|One agent, checked steps|tokens}} | {{flow|One agent, checked steps|calls}} |
| Workflow, checked agent for the rest | {{flow|Workflow, checked agent for the rest|right}} | {{flow|Workflow, checked agent for the rest|tokens}} | {{flow|Workflow, checked agent for the rest|calls}} |
| Lead with 3 workers | {{flow|Lead with 3 workers|right}} | {{flow|Lead with 3 workers|tokens}} | {{flow|Lead with 3 workers|calls}} |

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
