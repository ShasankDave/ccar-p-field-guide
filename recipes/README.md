# The 39 recipes

Each picture shows what its recipe proves. Moving ones play once. The code is behind the file name.

## Domain 1: Solution Design and Architecture

### 1.1 Who owns each step of a refund

![Who owns each step of a refund](../figures/recipe-1-1.svg)

**The rules pick an owner for each step. Accuracy is not one of the rules.** Each row is one step. Its box sits under the party that owns it and names the accountable person.

Code: [`r1_1_delegation.py`](r1_1_delegation.py)

### 1.2 Which component fails first at 400 requests a minute

![Which component fails first at 400 requests a minute](../figures/recipe-1-2.svg)

**Input tokens fail first. Caching the stable prefix brings every part under its limit.** Bars show demand as a share of each limit. Rose is over the limit. The dashed outline is the same load without caching.

Code: [`r1_2_first_failure.py`](r1_2_first_failure.py)

### 1.3 Four questions pick the simplest pattern

![Four questions pick the simplest pattern](../figures/recipe-1-3.svg)

**Only open-ended work that is recoverable and worth it becomes an agent.** Read top to bottom and stop at the first yes. The note says who decides what.

Code: [`r1_3_pattern_picker.py`](r1_3_pattern_picker.py)

### 1.4 A worker fails and only its task runs again

![A worker fails and only its task runs again](../figures/recipe-1-4.svg)

**Finished work is stored, so a retry repeats only the task that failed.** The lead sends three contracts. One worker times out, synthesis refuses, and the second run fills the gap.

Code: [`r1_4_orchestrator.py`](r1_4_orchestrator.py)

### 1.5 Ceilings remove options, then value ranks the rest

![Ceilings remove options, then value ranks the rest](../figures/recipe-1-5.svg)

**Option B wins. The cheapest tokens are not the cheapest task.** Read left to right. A rose value breaks a ceiling, so that option is out however valuable it is.

Code: [`r1_5_value.py`](r1_5_value.py)

### 1.6 Hard constraints leave few places to run

![Hard constraints leave few places to run](../figures/recipe-1-6.svg)

**One extra requirement can leave no surface at all. Then renegotiate a constraint.** Green stays possible. Dashed is ruled out by the constraint on the left. Copied from the official pages in December 2026.

Code: [`r1_6_surface.py`](r1_6_surface.py)

## Domain 2: Claude Models, Prompting, and Context Engineering

### 2.1 Contract analysis removes three of four tiers

![Contract analysis removes three of four tiers](../figures/recipe-2-1.svg)

**Pick a tier by elimination. Each constraint removes models until one is left.** Each model meets four checks for a zero-retention contract analysis and stops at the first it fails. Accuracy and latency are invented.

Code: [`r2_1_tier.py`](r2_1_tier.py)

### 2.2 Four gaps in a one-line system prompt

![Four gaps in a one-line system prompt](../figures/recipe-2-2.svg)

**Inconsistent answers come from what the prompt leaves out, so name the gap and fill only that.** Left is the first prompt, right the revision. Dashed boxes were never written.

Code: [`r2_2_prompt_lint.py`](r2_2_prompt_lint.py)

### 2.3 Each failure has its own cheapest fix

![Each failure has its own cheapest fix](../figures/recipe-2-3.svg)

**Match the technique to the failure you saw. Then let code check what a schema cannot.** Top: failure to fix. Bottom: both answers are valid JSON, and only the sum finds the missed page.

Code: [`r2_3_technique.py`](r2_3_technique.py)

### 2.4 Twenty turns, each one re-sending the ones before

![Twenty turns, each one re-sending the ones before](../figures/recipe-2-4.svg)

**Old tool results are the biggest cost in this loop. The system prompt is the smallest.** Each column is one turn. Left sends everything again. Right keeps 3 results and 8 of 60 tool schemas.

Code: [`r2_4_token_ledger.py`](r2_4_token_ledger.py)

### 2.5 Where the cache marker sits decides the bill

![Where the cache marker sits decides the bill](../figures/recipe-2-5.svg)

**The marker belongs where the prompt stops repeating. A misplaced one costs more than no cache.** One request from each setup. Teal was read from cache, amber was written to it, grey was billed at full price.

Code: [`r2_5_cache.py`](r2_5_cache.py)

### 2.6 What 40 turns leave behind

![What 40 turns leave behind](../figures/recipe-2-6.svg)

**Clearing old results keeps the context small. Only memory survives to the next day.** Lines show tokens in context, turn by turn. The right column is what a new session starts with.

Code: [`r2_6_lifecycle.py`](r2_6_lifecycle.py)

## Domain 3: Integration

### 3.1 Seven tools granted, four ever used

![Seven tools granted, four ever used](../figures/recipe-3-1.svg)

**Compare the grant with the trace. Unused tools with side effects go first.** Solid arrows are real calls, with the count on the right. Dashed boxes were never called.

Code: [`r3_1_least_privilege.py`](r3_1_least_privilege.py)

### 3.2 Six requests meet four checks in one MCP server

![Six requests meet four checks in one MCP server](../figures/recipe-3-2.svg)

**A valid token is not enough. The server also checks audience, scope and who the user manages.** Each request runs left to right and stops at the first check that refuses it.

Code: [`r3_2_token_audit.py`](r3_2_token_audit.py)

### 3.3 The same four levers on two different waits

![The same four levers on two different waits](../figures/recipe-3-3.svg)

**Split the wait first. The best lever for one system barely helps the other.** Widths are seconds. The lever under each bar works on its widest part.

Code: [`r3_3_bottleneck.py`](r3_3_bottleneck.py)

### 3.4 Four monitors watch the same silent failure

![Four monitors watch the same silent failure](../figures/recipe-3-4.svg)

**Only the check that compares claims with outcomes notices. The rest stay green for ten days.** Days run left to right. From day 4 the CRM rejects updates, but the tool reports success.

Code: [`r3_4_monitoring_gap.py`](r3_4_monitoring_gap.py)

### 3.5 One context line makes a chunk findable

![One context line makes a chunk findable](../figures/recipe-3-5.svg)

**A bare chunk has lost which machine it describes. One added line brings it back.** The same search on both sides. The teal line is added before indexing.

Code: [`r3_5_retrieval.py`](r3_5_retrieval.py)

### 3.6 Three questions pick how to connect

![Three questions pick how to connect](../figures/recipe-3-6.svg)

**MCP pays off when several clients share a tool and can wait for it.** Read top to bottom and stop at the first yes. The note names the example from the recipe.

Code: [`r3_6_connection.py`](r3_6_connection.py)

### 3.7 Which tools load up front, and which wait behind search

![Which tools load up front, and which wait behind search](../figures/recipe-3-7.svg)

**Load a tool up front when it is used more often than its break-even share.** The dot is how often the tool is used. Past the amber line, loading it up front is cheaper.

Code: [`r3_7_discovery.py`](r3_7_discovery.py)

### 3.8 A lost reply, three clients and one payment server

![A lost reply, three clients and one payment server](../figures/recipe-3-8.svg)

**Only a key tied to the invoice makes a retry safe. A new key for each try does nothing.** Each client pays one invoice, loses the reply and tries again. Right: totals for 200 invoices in the recipe.

Code: [`r3_8_reliability.py`](r3_8_reliability.py)

## Domain 4: Evaluation, Testing, and Optimization

### 4.1 The grader that the green suite was missing

![The grader that the green suite was missing](../figures/recipe-4-1.svg)

**A suite is only as good as its graders. This one passed an answer that cites a clause nobody wrote.** Rows are answers, columns are graders. Dashed graders do not exist yet.

Code: [`r4_1_coverage.py`](r4_1_coverage.py)

### 4.2 One hundred test cases, spent two ways

![One hundred test cases, spent two ways](../figures/recipe-4-2.svg)

**Give the risky slice a floor, or five cases will have to speak for it.** Each square is one test case. The ± is the noise on that slice.

Code: [`r4_2_test_mix.py`](r4_2_test_mix.py)

### 4.3 Swap the order and see whether the verdict moves

![Swap the order and see whether the verdict moves](../figures/recipe-4-3.svg)

**Change one thing that should not matter. If the verdict follows it, the judge is biased.** Top: the same two answers, judged twice. Bottom: how often each probe changed a verdict of a judge with that bias.

Code: [`r4_3_judge_bias.py`](r4_3_judge_bias.py)

### 4.4 How wide the noise is for four test designs

![How wide the noise is for four test designs](../figures/recipe-4-4.svg)

**A 4-point gain means nothing until the noise floor is smaller than 4 points.** Amber is the noise floor. Right: how often two identical configs showed a 4-point win.

Code: [`r4_4_experiment.py`](r4_4_experiment.py)

### 4.5 Six traces, each stopped at its first broken layer

![Six traces, each stopped at its first broken layer](../figures/recipe-4-5.svg)

**Walk the trace from the top and fix the first layer that broke. Later faults may vanish.** Each trace falls down the line on the left until it meets its broken layer.

Code: [`r4_5_root_cause.py`](r4_5_root_cause.py)

### 4.6 Two routes, two levers that keep and one that fails

![Two routes, two levers that keep and one that fails](../figures/recipe-4-6.svg)

**Pull the free levers first. The smaller model is cheaper, but it breaks the quality floor.** Dollars a day for each route, left to right. The last step was tried and rejected.

Code: [`r4_6_optimize.py`](r4_6_optimize.py)

### 4.7 An old request, ready for Opus 5.5

![An old request, ready for Opus 5.5](../figures/recipe-4-7.svg)

**Three settings now return an error. The fourth changes behavior and says nothing.** Left is the old request, right the new one. Amber is the silent change.

Code: [`r4_7_migration.py`](r4_7_migration.py)

## Domain 5: Governance, Safety, and Risk Management

### 5.1 Three places for one control

![Three places for one control](../figures/recipe-5-1.svg)

**Put the control where the harm happens. Before it you guess, and after it the money is gone.** The request runs left to right. Each card scores a control in that place on 2 attacks and 3 real requests.

Code: [`r5_1_guardrail.py`](r5_1_guardrail.py)

### 5.2 After one untrusted email, the same call has to wait

![After one untrusted email, the same call has to wait](../figures/recipe-5-2.svg)

**The harness remembers that outside text was read. From then on, side effects need a person.** Time runs down. The amber bar marks the time after an untrusted read.

Code: [`r5_2_injection.py`](r5_2_injection.py)

### 5.3 One control changes the order of every risk

![One control changes the order of every risk](../figures/recipe-5-3.svg)

**Rank by exposure, fix the top risk, then rank again. The next one is now first.** The list re-sorts after the MCP server is pinned and production credentials are removed.

Code: [`r5_3_risk.py`](r5_3_risk.py)

### 5.4 The life of one approval

![The life of one approval](../figures/recipe-5-4.svg)

**An approval covers one exact call, once, for 900 seconds. Anything else waits again.** Follow the solid path to publish. Every dashed path leads back to waiting.

Code: [`r5_4_approval_gate.py`](r5_4_approval_gate.py)

### 5.5 One design, two agreements

![One design, two agreements](../figures/recipe-5-5.svg)

**ZDR and HIPAA allow different features, so check the design against each one.** A study aid copied in December 2026, not compliance advice. Your signed agreement decides.

Code: [`r5_5_compliance.py`](r5_5_compliance.py)

### 5.6 Three tests trace a gap to its cause

![Three tests trace a gap to its cause](../figures/recipe-5-6.svg)

**Find the cause before you fix the gap. Each cause needs a different repair.** Read top to bottom and stop at the first yes. Percentages come from the planted fault in each run.

Code: [`r5_6_bias_probe.py`](r5_6_bias_probe.py)

## Domain 6: Stakeholder Communication and Lifecycle Management

### 6.1 Promises the design cannot keep

![Promises the design cannot keep](../figures/recipe-6-1.svg)

**Replace each absolute promise with a number someone can check.** Left is the draft, the label says why it fails, and right is what to sign instead.

Code: [`r6_1_sla_lint.py`](r6_1_sla_lint.py)

### 6.2 A decision record before and after review

![A decision record before and after review](../figures/recipe-6-2.svg)

**A good record shows what was given up and who owns the risk that is left.** The same seven sections on both sides. Dashed sections were missing, and rose is a claim nobody can keep.

Code: [`r6_2_adr_check.py`](r6_2_adr_check.py)

### 6.3 Four incidents tested against the handoff package

![Four incidents tested against the handoff package](../figures/recipe-6-3.svg)

**Play incidents against the package. It looked complete and still blocked three of four.** Each row lists what the new team needs. Rose items were missing and turn green when they are added.

Code: [`r6_3_handoff.py`](r6_3_handoff.py)

## Domain 7: Developer Productivity and Operational Enablement

### 7.1 What the organization, the platform team and each team decide

![What the organization, the platform team and each team decide](../figures/recipe-7-1.svg)

**Managed settings decide what may run. Review decides what is in it.** Read top to bottom. The label on the left says who decides.

Code: [`r7_1_plugin.py`](r7_1_plugin.py)

### 7.2 What the exit code of a hook really does

![What the exit code of a hook really does](../figures/recipe-7-2.svg)

**Only exit code 2 blocks. A hook that crashes lets the command through.** Each command on the left goes through the same hook. The right side says what happens next.

Code: [`r7_2_claude_code.py`](r7_2_claude_code.py)

### 7.3 Five pull requests at the merge gate

![Five pull requests at the merge gate](../figures/recipe-7-3.svg)

**Green checks and an AI review do not add up to an owner.** Each pull request stops at the first rule it breaks. Only the last one can merge.

Code: [`r7_3_ownership.py`](r7_3_ownership.py)
