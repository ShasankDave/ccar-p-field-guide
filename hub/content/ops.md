title: Running it in production
nav: Production
pick: 10% for 4 h
question: How do you notice trouble, and how fast can you undo it?
stance: A release is a test on real people. Keep it small at first, grade live answers and make undo a switch.
finding: With no live grading, a bad release caused {{ops|All at once, wait for complaints|harm}} extra failures. Grading a fifth of answers with an automatic rollback cut that to {{ops|All at once, automatic rollback|harm}}. Starting with 10% for four hours cut it to {{ops|10% for 4 h|harm}}. A 1% canary for four hours didn't help, because it saw too little to judge.
kind: Simulated
method: 3,000 bad releases for each plan, at 500 requests an hour with a normal failure rate of 5%. Four in five bad releases fail 10% of the time and one in five fails 50%. An alarm fires when live grades look clearly worse than normal.
limits: It assumes that grades are right and arrive within the hour. With less traffic you need a larger first step or more time. Hours and shares won't carry over, but the pattern will.
portable: Trace names are converging on OpenTelemetry, though the AI part is still marked as in development. [otelspan] Record your own version labels as well.

### Start with
- First step | 10% for 4 hours | fewer than 20 graded answers an hour: larger
- Roll back when | 2.6 standard errors worse than normal | too many false alarms: 3
- Rollback time | under 5 minutes, practised | a drill takes longer
- Keep full traces | all failures and money moves, 5% of the rest | an incident can't be explained

### What do you record?
Choose: One trace per task, with every model call, tool call and retrieval, the versions used, tokens, cost and how it ended. [otelspan]
Switch: Sample normal traffic when volume is high. Keep everything that failed or moved money.
Avoid: Logging only the final answer. You can't find the cause from that.
Evidence: A trace for any customer complaint, found within minutes. EU rules ask high-risk systems to log events automatically. [aiact]

### How do you release a change?
Choose: Offline evals first, then about 10% of traffic, then everyone. Treat a new prompt like new code.
Switch: Use shadow traffic, where the new version answers but nobody sees it, for changes that act on the world.
Avoid: A canary so small that it can't show a problem. Work out how many graded answers you need.
Evidence: What was released, to whom, when and on which eval result.

### How do you undo it?
Choose: Prompt, model, tools and index as one versioned bundle, with a switch that goes back in minutes.
Switch: Roll back by hand when the alarm often cries wolf, but time how long that takes.
Avoid: Rolling back the prompt while the new tool schema stays live.
Evidence: The date and duration of the last rollback drill.

### What do you watch?
Choose: Task success, cost per successful task, handovers to people and the share of refused or empty answers. Split each one by customer type and route.
Switch: Add a drift check on inputs when the business changes often.
Avoid: Uptime and speed alone. A fluent wrong answer is fast and returns 200.
Evidence: Thresholds, who gets the alert and what they did.

### What keeps the bill in check?
Choose: Limits per task, per customer and per day, enforced at the gateway.
Switch: Let a task go over its limit only with a logged approval.
Avoid: Finding a runaway loop on the monthly invoice.
Evidence: The largest task cost each week, and why.

### Practices
- Write the runbook before the launch. | Write it during the first incident.
- Turn each incident into an eval case. | Close the ticket after the fix.
- Check the trace before you blame the model. A cheaper model can make the whole task slower. [elastic] | Swap the model and hope.
sources: otelspan elastic langfuse lfci aiact dora
