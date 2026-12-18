# Evaluation and optimization

Contents: Evaluation coverage gaps; Deriving evaluations from business processes; LLM-as-judge design and bias; Experimental design for comparing configurations; Isolating root causes from logs and traces; Cost and latency optimization; Model version migration.

## Evaluation coverage gaps

An eval is a test suite for a system whose answers vary. It has three parts: cases (the questions), a grader (what decides right or wrong) and a score. A green suite proves only what its graders look at. If no grader checks whether the source exists, a made-up citation passes every time. So suppose something fails in production while the suite was green. Don't ask "which case did we miss?" Ask "which grader would have seen this?" Often that grader was never built. It may be one for cost, safety, security or groundedness, which means that each claim is backed by a source.

**Decide.** Name the failure in one sentence, then ask which grader would have turned red. If none would, add the metric. If one should have, fix its target.

**Do.** Turn every production failure into a permanent case.

**Avoid.** Adding more cases of the kind that already pass.

**Facts (December 2026).**
- A task is one test, a trial is one attempt, a grader scores it. The transcript is the record and the outcome is the final state of the environment. [evals]
- Test both directions. A suite that only checks "searches when it should" rewards an agent that always searches. [audit]
- When cases have both a positive and a negative answer, report precision and recall and not only accuracy. [buildeval]
- Grade what was produced, not the exact path taken. Rigid step checks fail valid solutions. [evals]
- A suite near 100% has no signal left for improvement. It can still guard against regressions. [evals]

## Deriving evaluations from business processes

A good eval is a small copy of the business. First ask what decision it must support, because that decides its form. "May we release?" needs cases that must never fail. "Is the new model better?" needs hard cases that leave room to improve. Then take the measure of success from the process itself: the right amount was refunded, not "the answer was friendly". Last, choose the mix. If you copy live traffic exactly, the rare and risky cases almost disappear. So give them a minimum number, report each group separately, and don't let one average hide them.

**Decide.** Release gate: the regression suite plus safety cases. Model change: the full suite on both models. Prompt change: the affected slice plus regressions.

**Do.** Phrase the criterion as the business would: "refund issued for the right amount", not "response is helpful".

**Avoid.** Using thumbs-up rate as a release gate. It arrives after release, is sparse and leans toward strong opinions.

**Facts (December 2026).**
- Start with 20 to 50 simple tasks drawn from real failures. Early changes have large effects, so small sets still show them. [evals]
- Best source order for inputs: production logs, then complaints and tickets, then hand-written cases, then synthetic ones. Check retention and personal data before you store any. [buildeval]
- Regression suites should sit near 100%. Capability suites should start low. They answer different questions. [evals]
- No single method is enough. Combine automated evals before release, monitoring after it, A/B tests on real outcomes and regular human review of transcripts. [evals]
- Match the mix to traffic, then report each slice. An average can hide a segment that always fails. [audit]

## LLM-as-judge design and bias

Many answers can't be checked by code, for instance whether a summary is clear. So you ask a second model to judge. A model judge is fast, but it has habits that have nothing to do with quality. Position bias: it prefers the answer it reads first, or last. Verbosity bias: it prefers the longer one. Self-preference: it prefers text that sounds like its own. Drift: it slowly stops agreeing with people. You find a habit by changing only the thing that shouldn't matter and watching the verdict. A bias is not bad luck, so asking more often doesn't remove it.

**Decide.** Swap the order: if verdicts flip, position. Pad the loser: if it wins, verbosity. Change the judge: if its favorite changes, self-preference. Re-run old labelled cases: if agreement fell, drift.

**Do.** Pin the judge's model and prompt, and version them like code.

**Avoid.** Raising the number of judge calls to fix a bias. Averaging removes noise, not bias.

**Facts (December 2026).**
- Position bias: randomize the order for each case, or score both orders and average. [audit]
- Use the cheapest grader that measures what matters: a check in code, then a comparison of two answers, then a rubric, then a person. A rubric is a short list of criteria that the judge scores. [buildeval]
- Show people a handful of graded cases before you trust a rubric. If they would have scored even one differently, it isn't ready. [buildeval]
- Verbosity bias: tell the judge not to reward length. Self-preference: don't let the model under test judge itself. [audit]
- Also hide labels such as "baseline" or "human". Judges defer to them. [audit]
- Calibrate on a few dozen cases that people labelled independently. Well under 90% agreement on clear cases means the judge isn't ready. [audit]
- Grade one dimension per call and allow "unknown" as an answer. [evals]

## Experimental design for comparing configurations

Ask a model the same thing twice and you can get two different results. So two scores can differ even if nothing changed. The size of that natural wobble is called the noise floor. An improvement smaller than the noise can't be told apart from luck, however nice the chart looks. The noise shrinks when you run more, but slowly: to halve it you need four times as many runs. That is why you decide beforehand what difference matters to you, and work out whether your budget can see it. Using the same cases for both versions helps as well, because hard and easy cases then cancel out.

**Decide.** Need a smaller detectable difference? More trials first, then more cases, then a pairwise or continuous metric in place of pass or fail.

**Do.** Change one thing at a time and fix the sample size in advance.

**Avoid.** Running one trial per case and declaring a 3-point win.

**Facts (December 2026).**
- For a pass rate, the noise floor is roughly 1 ÷ √(cases × trials). 25 cases × 2 trials gives about ±14 points, 100 × 2 about ±7. [audit]
- Compare that floor with the smallest gain you would act on before you spend anything. [audit]
- Pair the runs: same cases for both, so case difficulty cancels out. [audit]
- pass@k is the chance of at least one success in k tries. pass^k is the chance that all k succeed. At 75% per try, pass^3 is about 42%. [evals]

## Isolating root causes from logs and traces

A wrong answer is a symptom, and the same symptom can have different causes. The trace shows the path from question to answer: what was searched, what came back, which tools ran and what the model then said. Walk it from the beginning and stop at the first thing that went wrong, because everything after it may just be a result of that. Did the right document come back? Did a tool fail? Was the fact there and ignored? Would a stronger model have managed with the same text? Each answer points to another repair. Rewriting the prompt is tempting because it is easy, but it can't repair a search that found nothing.

**Decide.** Walk the trace in order. Was the right fact retrieved? If not, retrieval. Did a tool fail or return the wrong thing? Tool. Was the fact in context and ignored or contradicted? Hallucination or prompt. Did a stronger model on the same context pass? Model mismatch.

**Do.** Change one layer and replay the same input.

**Avoid.** Rewriting the prompt first because it is the easiest thing to edit.

**Facts (December 2026).**
- Read transcripts before trusting scores. Some failures are unfair tests. [evals]
- A failed tool should return `is_error: true` with a useful message, so the model can adapt and the trace shows it. [tools]
- Check `stop_reason` first. `max_tokens` means a cut-off answer and `refusal` means a declined one. Neither is a reasoning error. [tools]

## Cost and latency optimization

Optimizing starts with looking up where the money or the time goes, and the averages hide that. Split it by route, which means by kind of request, and by type of token. Then work on the largest piece. Some changes are free, because they don't touch the answer: caching, removing waste from the input, and sending work that nobody is waiting for in a batch at half price. Others are a trade, such as a smaller model or less thinking. Do the free ones first. For the rest you need a quality floor: a minimum score that an optimization may not go below, however much it saves.

**Decide.** Group spend by route and token type. Work on the largest cell. Reject anything that drops quality below the floor.

**Do.** Report dollars, seconds and quality side by side for each change. [latency]

**Avoid.** Moving an interactive route to batch to save money.

**Facts (December 2026).**
- Work in order: caching, trimming input, loop hygiene, shorter output, batching. Then budgets, effort and model choice. [cost]
- The Batches API halves the price of work nobody is waiting for. [cost]
- A low hit rate often has a dull cause: a timestamp, unsorted JSON, or traffic split across workspaces, which don't share caches on the Claude API. [cache]
- Adding caching, batching and trimming savings together overstates the result when they act on the same tokens. [cost]

## Model version migration

Models don't last forever. An old version is first deprecated, which means it has an end date, and then retired, which means calls to it fail. Moving to a new version can break in two ways. Loudly: the API refuses a setting that no longer exists. Quietly: everything works, but the tone, length or use of tools is a little different, or a default has changed. This is called behavioral drift. So you run both versions on the same tests. When a score drops, look closer. Sometimes the new answer is just as good, and the expected answer was simply written by the old model.

**Decide.** Date near and regressions small: re-tune and move. Date far and regressions large: pin, with an owner and a deadline. Scores fell but people prefer the new output: the baseline is stale.

**Do.** Run both versions on the same suite, then shift traffic in steps with a way back.

**Avoid.** Deferring without a date, or swapping the model string and calling it done.

**Facts (December 2026).**
- Retired models stop working: requests fail. Deprecated ones still work until their date. [models]
- A migration can break at the API level (removed parameters return 400) and at the behavior level (tone, length, tool use). Check both. [migrate]
- Defaults change too. Opus 5.5 defaults to `medium` effort where Opus 5 used `high`, so an unset value quietly changes quality and cost. [models]
- If the expected answers came from the old model, the old model wins by construction. Re-baseline with human-checked answers. [audit]

## Sources

Marks such as [evals] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [evals] Demystifying evals for AI agents: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- [audit] Eval health checklist: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/evals/eval-audit.md
- [buildeval] Building an eval: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/evals/build-eval.md
- [tools] Tool use concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/tool-use-concepts.md
- [latency] Latency optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/latency-optimization.md
- [cost] Cost optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/cost-optimization.md
- [cache] Prompt caching: design and optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-caching.md
- [models] Claude model catalog: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/models.md
- [migrate] Model migration guide: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/model-migration.md
