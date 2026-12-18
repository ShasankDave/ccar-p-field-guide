title: Agent tool calls
nav: Tool calls
pick: All checks, person on top 20%
question: What may the agent do, and what happens when a call goes wrong?
stance: The model proposes and code decides. Every call that changes something needs a key, a check and a way to find out what happened.
finding: Adding retries alone raised harmful payments from {{tools|One attempt|harm}} to {{tools|Retry twice|harm}} per 10,000. One key per payment removed the duplicates, and an argument check cut harm to {{tools|Key + lookup + argument check|harm}}. A person on every call without those controls still let {{tools|Person on every call, no code checks|harm}} through.
kind: Simulated
method: 200,000 payments for each policy. 4% of attempts fail before acting and 3% act but lose the reply. The agent gets 2% of amounts or payees wrong, and 0.5% of requests come from injected text. The argument check catches 70% of wrong calls. A person catches 90% of wrong calls and 95% of injected ones, at two minutes each.
limits: All rates are assumptions. Replace them with yours in `lab_tools.py`. Tired reviewers catch far less than these do.
portable: Tool schemas move between providers with small edits. Forced tool choice, parallel calls and strict schemas don't behave the same everywhere, so never rely on them for safety.

### Start with
- Tools per agent | under 20 | more are needed: group them in Skills
- Tries per call | 3, with growing random waits | the action has no key: 1
- Person approves | new payees and the top 20% by amount | approvals are always yes for a month
- Timeout | the slowest 1% of normal calls | the service changes

### Which tools does it get?
Choose: The fewest that cover the job, each with one purpose and a description that says when not to use it. One provider suggests staying under 20 active tools. [together] [toolwrite]
Switch: Give write tools to a separate agent or step, so that the part that reads untrusted text can't act.
Avoid: A general shell or SQL tool in production. OWASP traces excessive agency to too much function, permission or autonomy. [agency]
Evidence: The tool list per agent, with the scope of each credential.

### How do you make retries safe?
Choose: One idempotency key per business intent, created before the first attempt and reused on every retry. [stripe] [awsidem]
Switch: If the API has no keys, read the status before you try again.
Avoid: A new random key for each attempt. That's the same as no key.
Evidence: Key, attempt number and final status in the log.

### Who approves?
Choose: Code checks on every call. A person for the few that are large, unusual or can't be undone.
Switch: Widen automatic approval only for action types with a clean record, and keep sampling.
Avoid: Approval for everything. People stop reading, and it doesn't prevent a duplicate.
Evidence: What the approver saw, who decided and when. High-risk systems in the EU need effective human oversight. [aiact]

### What does a failed call say?
Choose: What failed, whether a retry could help and what to do instead. The model can correct itself with that. [mcptools]
Switch: Stop the loop and hand over after a set number of failures.
Avoid: An empty list when the search broke. The agent reads it as "nothing found".
Evidence: Error categories over time, and handovers per task.

### Practices
- Back off with jitter and cap the total retries. | Retry at every layer and multiply the load.
- Check arguments against a system of record. | Ask the model if it's sure.
- Put limits on spend, steps and time. | Let the loop run until it says it's done.
sources: awsretry awsidem stripe owasp agency mcptools gemini together toolwrite aiact
