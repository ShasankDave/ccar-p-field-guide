title: Security and guardrails
nav: Security
pick: Prompt rule + Code policy + Split agent + Approval
question: What can go wrong when someone wants it to?
stance: Assume that a hostile instruction will reach the model. Design so that it can't do much when it does.
finding: A prompt rule plus an input filter still let through {{security|Prompt rule + Filter|attack}}% of attacks by someone who adapts. Splitting the agent alone cut that to {{security|Split agent|attack}}%. The design in the example record leaves {{security|Prompt rule + Code policy + Split agent + Approval|attack}}%, but stops {{security|Prompt rule + Code policy + Split agent + Approval|blocked}}% of honest tasks too.
kind: Simulated
method: All 32 combinations of five controls. Each control has an assumed stop rate for an attacker who adapts, an assumed share of honest tasks that it blocks, and review time where a person is involved.
limits: The rates are assumptions, and the arithmetic treats controls as independent. Real ones often fail together, so true risk is higher. Use this to compare designs, never as a risk figure in an audit.
portable: Models differ in how well they resist injected text, and that changes with each version. Controls outside the model don't change when you swap it.

### Start with
- Abilities per agent | two of: reads strangers' text, sees private data, acts | all three are needed: put a person between
- Fields passed on | typed and checked by pattern | free text is needed: show it to a person only
- Hostile test cases | 50 per release, half written against your design | one gets through: stop the release
- Log retention | as short as your audit duty allows | rules change

### Where do the controls go?
Choose: Around the model: permissions, limits and checks in code. Once an agent has read untrusted text, it shouldn't be able to trigger anything harmful. [patterns]
Switch: Add filters and prompt rules as an extra layer. They're cheap and stop the lazy attacks.
Avoid: Relying on a filter. A study of 12 published defences found that adaptive attackers got past them. [attacker]
Evidence: Each control, what it stops and the test that shows it.

### How much may one agent combine?
Choose: At most two of three: reads untrusted text, sees private data, can change things or send them out. This is called the Rule of Two. [attacker]
Switch: If a job needs all three, put a person between reading and acting.
Avoid: One agent that reads email, searches customer files and sends replies.
Evidence: A table of agents against the three abilities.

### How do you protect personal data?
Choose: Remove it before the call when the task doesn't need it. Filter retrieval by the user's rights before the search.
Switch: Use a region-bound or self-hosted model when the data may not leave.
Avoid: Full prompts in logs that more people can read than the data itself.
Evidence: What was sent where, how long it's kept and who can see the logs.

### How do you keep customers apart?
Choose: Take the tenant from the login, never from the model's arguments. Separate indexes, caches and keys for each tenant where you can.
Switch: Share an index with enforced filters when tenants are many and small, and test it for leaks.
Avoid: An instruction that says "only use this customer's data".
Evidence: A test that asks for another tenant's data on every release.

### How do you test it?
Choose: Attack it yourself on every release, with your own tools and data in play. Include attackers who know your defences.
Switch: Bring in outside testers before launch and after a large change.
Avoid: A fixed list of known jailbreaks. Passing it says little about the next one.
Evidence: Attacks tried, success rate with uncertainty and fixes made.

### Practices
- Write down what the worst possible action is, then make it impossible. | Write a longer system prompt.
- Show the approver the real action and target. | Show the agent's own summary.
- Treat tool results, files and memory as untrusted. | Trust anything from an internal system.
sources: patterns attacker owasp goalhijack agency mcpsec
