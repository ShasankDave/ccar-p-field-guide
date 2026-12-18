# ADR 0001: Gate releases on 200 paired cases, three trials each

- Status: example, for a made-up payment company
- Date: 2026-12-18
- Area: evals

## Context

The support agent changes every week: prompt, model or tools. We ship on a demo and a score from 60 cases. Two regressions reached customers in October.

## What matters

- Catch a 5-point drop before release, most of the time.
- Finish within a release window.
- Show an auditor why a version was allowed out.

## Options

| Option | Chance to catch a 5-point drop, % | Model calls |
| --- | --- | --- |
| Code check, 50 × 1 | {{evals|Code check, 50 × 1|catch}} | {{evals|Code check, 50 × 1|calls}} |
| Code check, 200 × 3 | {{evals|Code check, 200 × 3|catch}} | {{evals|Code check, 200 × 3|calls}} |
| Code check, 400 × 3 | {{evals|Code check, 400 × 3|catch}} | {{evals|Code check, 400 × 3|calls}} |
| Calibrated judge, 200 × 3 | {{evals|Calibrated judge, 200 × 3|catch}} | {{evals|Calibrated judge, 200 × 3|calls}} |

## Decision

We run 200 cases three times on both versions and compare case by case. Code grades everything that can be checked. A calibrated judge scores tone and completeness, and it can only send a release to a person, never pass one.

400 cases would catch more, but for twice the calls. We start at 200 and add every production failure.

## Consequences

- Good: a pass now means something, and the rule is fixed before the run.
- Bad: about one real 5-point drop in five still gets through. Live monitoring has to catch it.
- Bad: each release costs {{evals|Code check, 200 × 3|calls}} agent runs.

## How we'll check

- Once a month, ship a version with a planted fault to the gate and see if it stops.
- Compare the judge with 100 fresh human labels every quarter.

## Evidence to keep

- Decision rule, case set version and grader versions.
- Result per case, linked to the release.
- Judge agreement table.

## Revisit when

- The pass rate moves above 95%, because the test then needs harder cases.
- A run takes longer than the release window.
