title: Eval stack
nav: Evals
pick: Code check, 200 × 3
question: How will you know that a change made it better?
stance: Build this before you optimize anything. Every other choice in this hub is a guess until you can measure it, and a small eval mostly measures luck.
finding: With 100 cases run once, a real 5-point drop was caught {{evals|Code check, 100 × 1|catch}}% of the time. 200 cases run three times caught it {{evals|Code check, 200 × 3|catch}}%. A judge that likes the new style missed almost every drop, and 800 cases didn't help.
kind: Simulated
method: 4,000 comparisons for each design. The current version passes 85% of cases and the new one 80%. Both run on the same cases, and the test allows 5% false alarms. The calibrated judge agrees with the truth 90% of the time. The biased one passes a quarter of the new version's failures.
limits: Real cases are lumpier than these. Use your own pass rate and judge accuracy before you settle on a size.
portable: Keep cases, graders and traces outside any provider's console. Swapping the model should change one line, and the test set should not notice.

### Start with
- Cases | 200 | you need to see drops under 5 points: 400 or more
- Trials per case | 3 | answers hardly vary: 1
- Human labels to check a judge | 100 per criterion | classes are uneven: more of the rare one
- Live answers graded | 20% | volume is high: less, but at least 20 an hour

### What grades the answer?
Choose: Code wherever the answer can be checked: totals, schemas, tool calls, final state. [agentevals]
Switch: Use a model as judge for tone, completeness or reasoning, after checking it against human labels. Use people for new failure types and for the labels themselves.
Avoid: One judge score for "quality". It hides which part got worse.
Evidence: Grader versions, and agreement with human labels for each criterion.

### How many cases and trials?
Choose: Decide the smallest drop you care about, then size the test for it. Compare versions on the same cases, pair by pair. [bars]
Switch: Add trials when answers vary from run to run. Add cases when you need wider coverage.
Avoid: Shipping because 52 beats 49 out of 60.
Evidence: The decision rule, written down before the run, with the size of drop it can detect.

### Can you trust the judge?
Choose: One criterion per judge, a pass or fail answer and a second run with the order swapped. Judges have known position and verbosity biases. [judge]
Switch: Replace the judge with code when its verdicts turn out to follow a simple rule.
Avoid: Reading consistency as correctness. A judge can repeat itself perfectly and still be biased. [judge26]
Evidence: A confusion table against at least 100 human labels, refreshed when the judge model changes.

### Where do evals run?
Choose: A fast set on every pull request, the full set before release and sampled live traffic after it. [lfci]
Switch: Add shadow traffic when offline scores stop predicting what users report.
Avoid: A test set that never grows. Add each production failure as a case.
Evidence: The run linked to each release, with the version of prompt, model, tools and data.

### Practices
- Read 50 transcripts before you write a metric. | Start from a list of metrics that a tool offers.
- Report the score with its uncertainty and its cost. | Report one number to two decimals.
- Keep a holdout set that nobody tunes against. | Tune the prompt on the same cases you report.
sources: agentevals bars judge judge26 langfuse lfci
