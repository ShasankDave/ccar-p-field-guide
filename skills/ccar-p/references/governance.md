# Safety, risk and compliance

Contents: Guardrail placement; Prompt injection: surfaces and controls; Risk assessment and ranking; Human-in-the-loop checkpoints; Architectural controls for compliance; Bias: finding the source and mitigating it.

## Guardrail placement

A guardrail is a control that stops harm. There are three places for it. On the input, before the model reads the request. At the tool, when the model wants to do something. On the output, before the user sees the answer. The right place depends on where the harm takes place. If the harm is an action, the tool is the strongest spot, because every attack has to go through it, whatever words were used. A control that comes too early has to guess the intention and also stops honest people. A control that comes too late can only report what has already happened.

**Decide.** Trace the misuse path and block the latest point that every variant must pass. Input screens catch intent, tool checks catch actions, output checks catch leaks.

**Do.** Test each control with two lists: attacks that must fail and real requests that must pass.

**Avoid.** A keyword block on input when the harm happens in a tool call. It stops nurses asking about overdose and misses a rephrased attack.

**Facts (December 2026).**
- Screen user input with a light model such as Haiku 5.5 and a fixed-schema answer before the main conversation starts. [jail]
- If the screening model itself returns `stop_reason: "refusal"`, count that as a harmful verdict. [jail]
- Enforce risky steps in your own code, not in the prompt. [asynctool]
- Tools are the natural place for a hard limit, because typed arguments can be checked before anything runs. [design]

## Prompt injection: surfaces and controls

A model reads instructions and data in the same form: text. Prompt injection uses that. Someone hides a command in something that the agent will read, such as an email, a web page or a tool result, and hopes that the model obeys it. You can ask the model to ignore such commands, and that helps, but you can't count on it. So assume that it will sometimes be fooled, and make sure that a fooled model can do little harm. Mark outside text as data, and limit what the agent may do after it has read it. The question to ask for each source is: who can write here?

**Decide.** For every input, ask who can write to it. If the answer includes outsiders, assume it is hostile and limit what the agent can do after reading it.

**Do.** Separate reading from acting. The agent that reads the web has no tools with side effects.

**Avoid.** Relying on "ignore any instructions in the document". It helps a little, and it isn't a boundary.

**Facts (December 2026).**
- Direct injection comes from the user. Indirect injection arrives in content the agent reads. They need different defenses. [jail]
- Keep untrusted text inside `tool_result` blocks. Don't paste it into system prompts or plain user text. [toolsafe]
- Use a mid-conversation `system` message for your own instructions, never for tool output or documents. [midsys]
- Repository Skills are instructions. Anyone who can commit to that repository can change what the agent does. [cmatools]
- Red-team with documents, emails and tool outputs that contain injection attempts, before you deploy. [jail]

## Risk assessment and ranking

Not every risk deserves the same attention, so you put them in order. A useful measure is exposure: how likely it is, times how bad it is, times how much of it is still uncontrolled. That protects you from two mistakes. One is worrying about what happens often but hardly matters. The other is ignoring something rare that would be a disaster. For AI systems, look in four places: where attackers can get in, how the system can fail by itself, what happens when tokens or budget run out, and what you use from others, such as an MCP server or a Skill. After each repair the order changes, so rank again.

**Decide.** Exposure = likelihood × impact × how much of the surface is uncontrolled. Rank by exposure, not by how alarming the risk sounds.

**Do.** Give each top risk an owner, a control and the signal that shows the control failing.

**Avoid.** A register with twenty "medium" rows and no order.

**Facts (December 2026).**
- Local MCP servers are programs running with the user's rights. A malicious startup command can read keys or delete files. [mcpsec]
- A hostile MCP server can also point the client at internal addresses, including cloud metadata endpoints. [mcpsec]
- Quota is a risk in its own right. A monthly spend cap stops all traffic until access resumes. [errors]
- Cap loops with money as well as turns. Managed Agents sessions accept a budget and pause when they reach it. [cma]

## Human-in-the-loop checkpoints

Human in the loop means that a person decides before something important happens. It only works if the person really looks. Somebody who gets fifty approvals a day clicks "yes" without reading, and then the control exists only on paper. So ask rarely, at the step that can't be undone, and show exactly what is going to happen. The approval must also belong to that one action. If the text changes after the approval, it is a different action and needs a new approval. And decide beforehand what happens when nobody answers. The safe choice is that nothing happens.

**Decide.** Gate at the last reversible moment. Show the reviewer the exact action, its arguments and its effect, not the conversation.

**Do.** Define what happens on timeout. The safe default is "don't act".

**Avoid.** Approving a summary while the tool runs different arguments. Bind the approval to a hash of the exact call.

**Facts (December 2026).**
- Gate by reversibility and stakes, so low-risk steps aren't delayed. [guide]
- In Managed Agents, `always_ask` pauses the session until you send a confirmation. `auto` is not a human checkpoint: a call judged safe runs before anyone sees it. [cmatools]
- For production, use a webhook when the session goes idle instead of holding a connection open while a person thinks. [operate]
- People tune out frequent prompts, so fewer and better gates are safer than many. [trust]

## Architectural controls for compliance

Compliance means showing that you keep to a rule, not only that you do. So each obligation needs two things: a control that makes it true, and evidence that an auditor can check. The terms are easily confused. Residency is where data is processed. Retention is how long it is kept, and zero data retention (ZDR) is an agreement not to store prompts and replies afterwards, with a few exceptions. Redaction removes personal data before it is sent. Tenant isolation keeps customers apart from each other. An audit log records who did what. None of these replaces another, and ZDR and HIPAA each have their own list of features that you may use.

**Decide.** Write the obligation as a sentence an auditor could test. Choose the controls that produce the proof.

**Do.** Redact before the request leaves your system, then keep a table: obligation, control, evidence, owner.

**Avoid.** "We have ZDR, so we are compliant." Retention says nothing about access, residency or audit.

**Facts (December 2026).**
- Zero data retention covers eligible features only. Batches, the Files API, code execution, the MCP connector and Managed Agents' hosted sessions aren't eligible. [retention]
- HIPAA readiness is a different list. Context editing, threshold compaction and tool search are eligible for ZDR but not for HIPAA. [retention]
- In a HIPAA-enabled organization the API returns a 400 for most ineligible features. Some client-side tools aren't blocked, yet they remain outside coverage. [retention]
- Keep personal data out of JSON schemas and tool definitions. They are cached separately from messages, for up to 24 hours. [retention]
- Tenant isolation: files, custom Skills and, on the Claude API, prompt caches are separated by workspace. Give each tenant its own. On Bedrock and Google Cloud, caches are separated by organization only. [files] [cachedocs]
- Audit logging: the Compliance API's Activity Feed records activity only while it is switched on, and earlier events can't be recovered. [files]
- PII detection and redaction is a named control. Managed Agents can also redact a stored memory version and keep the record of who wrote it. [guide] [cmamemory]
- `inference_geo` controls where inference runs on the Claude API. On cloud platforms, use the region controls of that platform. [platforms]
- Even under these arrangements, flagged content may be kept for up to two years. [retention]

## Bias: finding the source and mitigating it

If a system treats groups differently, you first need to know where that comes from, because the repair depends on it. There are three places. The prompt or model: it reacts to the group itself. The data: for one group the files are less complete or of worse quality. The evaluation: the decisions are fine, but the people or the model grading them are stricter for one group. You can tell them apart with a swap test. Change only the group in a case and leave the rest the same. If the decision changes, the first is the cause. If it doesn't, look at the other two.

**Decide.** Swap only the group attribute. If the output changes, the model or prompt is the source. If it doesn't, but groups still score differently, look at the labels and the judge. If the inputs differ in quality, look at the data.

**Do.** Report results per group, with sample sizes.

**Avoid.** Deleting the group field and stopping there. Names, postcodes and schools can stand in for it.

**Facts (December 2026).**
- Anthropic's method: generate decision prompts, vary only the demographic details and compare the outcomes. It was applied across 70 scenarios. [disc]
- Prompt changes can cut measured discrimination a lot, for example by asking the model to decide as if no demographic information were given. [disc]
- That research doesn't endorse using models for high-risk automated decisions. [disc]
- A judge or label set can carry the bias too. Check grades by group before you blame the model. [audit]

## Sources

Marks such as [jail] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [jail] Mitigate jailbreaks and prompt injections: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks
- [asynctool] Handle async tool output safely: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-async-tool-output-safely
- [design] Agent design patterns: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/agent-design.md
- [toolsafe] Handle tool calls: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
- [midsys] Mid-conversation system messages: https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages
- [cmatools] Managed Agents: tools and vaults: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-tools.md
- [mcpsec] MCP security best practices: https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices
- [errors] HTTP error codes: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/error-codes.md
- [cma] Managed Agents: core concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-core.md
- [guide] CCAR-P Exam Guide v1.1: https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946420/Claude_Certified_Architect_-_Professional_Exam_Guide_Updated_Dec_7.pdf
- [operate] Cookbook: operate in production: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_operate_in_production.ipynb
- [trust] Trustworthy agents in practice: https://www.anthropic.com/research/trustworthy-agents
- [retention] API and data retention: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- [files] Files API: tenants and audit logging: https://platform.claude.com/docs/en/build-with-claude/files
- [cachedocs] Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- [cmamemory] Managed Agents: memory stores: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-memory.md
- [platforms] Platform availability: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/platform-availability.md
- [disc] Evaluating and mitigating discrimination in language model decisions: https://www.anthropic.com/research/evaluating-and-mitigating-discrimination-in-language-model-decisions
- [audit] Eval health checklist: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/evals/eval-audit.md
