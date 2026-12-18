# ADR 0009: Split reading from paying, and add three more layers

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: security

## Context

The invoice agent reads PDFs from suppliers and can start payments. A supplier's file could contain instructions. In a test, one line of white text changed the bank account.

## What matters

- Injected text must never change who gets paid.
- Honest suppliers shouldn't wait for days.
- The design must hold when we change the model.

## Options

| Option | Adaptive attacks through, % | Honest tasks blocked, % | Review minutes per 1,000 |
| --- | --- | --- | --- |
| Prompt rule + Filter | {{security|Prompt rule + Filter|attack}} | {{security|Prompt rule + Filter|blocked}} | {{security|Prompt rule + Filter|minutes}} |
| Split agent | {{security|Split agent|attack}} | {{security|Split agent|blocked}} | {{security|Split agent|minutes}} |
| Prompt rule + Code policy + Approval | {{security|Prompt rule + Code policy + Approval|attack}} | {{security|Prompt rule + Code policy + Approval|blocked}} | {{security|Prompt rule + Code policy + Approval|minutes}} |
| Prompt rule + Code policy + Split agent + Approval | {{security|Prompt rule + Code policy + Split agent + Approval|attack}} | {{security|Prompt rule + Code policy + Split agent + Approval|blocked}} | {{security|Prompt rule + Code policy + Split agent + Approval|minutes}} |

The rates behind this table are assumptions. They rank the designs and don't estimate our real risk.

## Decision

One agent reads the file and returns typed fields, with no other tools. Code checks the bank account against the supplier record. A second agent prepares the payment and never sees the file. A person approves new or changed accounts.

Blocked honest invoices go to a person, so nothing is lost. We leave out the input filter, because it blocks more honest files than it adds protection.

## Consequences

- Good: the part that reads hostile text can't act.
- Bad: about one honest invoice in 14 needs a person.
- Bad: free-text notes from suppliers no longer reach the second agent.

## How we'll check

- 50 hostile invoices on every release, some written with this design in hand.
- A yearly test by an outside team.

## Evidence to keep

- A table of agents, data and actions.
- Test results with the number of attempts.
- Each blocked invoice and who released it.

## Revisit when

- Any hostile invoice gets through in a test.
- More than 10% of honest invoices are blocked.
