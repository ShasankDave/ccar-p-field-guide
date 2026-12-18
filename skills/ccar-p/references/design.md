# Solution design

Contents: Delegating work between Claude and people; Evaluating an end-to-end architecture; Choosing the architectural pattern; Orchestrator and subagent decomposition; Deciding by business value; Deployment surface and agent runtime.

## Delegating work between Claude and people

Giving work to Claude is like giving work to a new colleague. You don't ask "can they do it?" but "what happens if they get it wrong, and who answers for that?" Three things decide. Reversibility: can you undo the step? Stakes: how much harm can one mistake do? Accountability: whose name is on the result? A step that is easy to undo can run alone, even if it sometimes fails. A step that can't be undone needs a person just before it, even if Claude is nearly always right. Between those two lies shared work: Claude prepares and a person checks a sample or signs.

**Decide.** Reversible and low stakes: Claude acts. Reversible but ambiguous: Claude drafts, a person samples. Irreversible or high stakes: Claude prepares, a named person commits.

**Do.** Write the accountable person's name next to every shared step.

**Avoid.** Splitting work by what the model is able to do. Ability says nothing about who answers for a mistake.

**Facts (December 2026).**
- Reversibility is the practical test for gating. Actions that are hard to undo, such as external calls, sent messages and deletions, belong behind a confirmation. [design]
- Calibrate escalation. An agent that escalates everything wears people out, and one that never escalates is dangerous. [gate]
- Approving a plan once can beat approving dozens of single actions, because repeated prompts get tuned out. [trust]

## Evaluating an end-to-end architecture

An architecture is a chain: input comes in, Claude and other systems process it, output goes out, and feedback comes back. A chain breaks at its weakest link, and that link is often not the model. It can be a rate limit, which is the number of requests or tokens you may send each minute. It can be a database, or a ticket system that accepts only a few writes. To find the weak link, divide what you need by what each part can handle. Then ask a second question: what if somebody hostile writes the input? The part that fails first under attack is usually a different one from the part that fails under load.

**Decide.** Put numbers on each component: demand ÷ capacity. The highest ratio fails first. Then repeat the exercise with "attacker controls this input" in place of load.

**Do.** Draw the feedback loop. If production failures don't return as test cases, the design is incomplete.

**Avoid.** Answering "scale the model tier" when the constraint is tokens per minute or a downstream system.

**Facts (December 2026).**
- Rate limits are measured separately as requests, input tokens and output tokens per minute, so any one of them can be the first to bind. [errors]
- On most models, cache reads don't count toward input-token limits on the Claude API, so caching raises throughput as well as cutting cost. [cache]
- Task time is roughly calls × time to first token, plus output tokens ÷ output speed, plus everything outside the model. [latency]
- Access control is part of the review. Workspaces separate API keys, members and limits, so one leaked key doesn't open every environment. [workspaces]
- Maintainability is part of it too. The code around a model often works around something an older model couldn't do. Those assumptions go stale, so write them down and test them again with each new model. [harness]
- Text inside tool results is untrusted. Under a hostile-content condition, the first failure is often the component that lets that text reach a privileged tool. [toolsafe]

## Choosing the architectural pattern

A pattern answers one question: who decides what happens next? In an augmented LLM there is hardly a next step, because one well-equipped call gives the answer. In a workflow your code decides, and the model only fills in each step. In an agent the model decides, and your code sets the limits. A Skill is different. It is a package of instructions that any of these can load, so it solves reuse and not control. More freedom for the model means it can handle surprises. It also means higher cost and behavior that is harder to predict and audit. So you take the least freedom that still does the job.

**Decide.** Known steps: workflow. Unknown steps and recoverable errors: agent. One answer from known sources: augmented LLM. The same know-how needed by many teams: Skill.

**Do.** State the boundary in one line: "code decides X, the model decides Y".

**Avoid.** Choosing an agent because the task sounds sophisticated. Predictable steps with an audit need point to a workflow.

**Facts (December 2026).**
- In a workflow, code decides the path. In an agent, the model directs its own process and tool use. [agents]
- The augmented LLM (one model with retrieval, tools and memory) is the building block, and a single well-equipped call is often enough. [agents]
- Five workflow shapes: prompt chaining for fixed steps, routing for distinct categories, parallelization for speed or votes, orchestrator-workers when subtasks can't be predicted, evaluator-optimizer when criteria are clear and iteration helps. [agents]
- Skills package instructions and files. Only the description stays in context, and the full file loads when the task calls for it. [design]
- Four tests before building an agent: is the task complex, valuable, within the model's ability, and are errors recoverable? One "no" means stay simpler. [api]

## Orchestrator and subagent decomposition

An orchestrator is a lead agent that splits a task and hands the pieces to subagents. Each subagent starts with an empty context window, so it knows only what the lead writes down for it. That is the strength: every piece gets fresh attention and they can run side by side. It is also the weakness, because whatever the lead forgets to say is lost. These systems break in three places. At the boundary, two subagents do the same work or leave a gap. In the control flow, one fails and nobody notices. In the synthesis, the lead joins results that don't fit together.

**Decide.** Draw the dependency graph first. Independent branches can be subagents. A chain of dependent steps should stay in one context.

**Do.** Give every subagent a trace ID, a budget and a return schema.

**Avoid.** Splitting by job title ("researcher", "writer", "critic") when each needs the full output of the one before.

**Facts (December 2026).**
- Multi-agent fits breadth-first, parallel, high-value work that outgrows one context window. It fits badly when agents must share context or tasks depend on each other. [multi]
- Cost: agents use about 4 times the tokens of a chat, and multi-agent systems about 15 times. [multi]
- Every delegation needs an objective, an output format, guidance on tools and sources, and clear boundaries. Vague ones cause duplicate work and gaps. [multi]
- Let subagents write results to storage and return a reference, so the lead doesn't lose detail by relaying it. [multi]
- Resume from checkpoints after a failure instead of restarting, and tell the agent when a tool failed so it can adapt. [multi]

## Deciding by business value

Teams like to compare models by the price of a token, but nobody buys tokens. They buy finished work. A cheap model that fails three times in ten has a hidden price: somebody has to find and repair those failures. So you count the cost of a completed task, with failures included. Ceilings come before that. A ceiling is a limit that may not be crossed, such as a response time promised in an SLA (a service level agreement). It works like a door: an option fits through or it doesn't, and being excellent elsewhere changes nothing. Among the options that fit, you choose the one with the most value left after its cost. Value comes in kinds: the same work with less effort (efficiency), more work per person (productivity), or something that wasn't possible before (transformation). Ask which one the customer is paying for.

**Decide.** Drop every option that breaks a hard ceiling. Rank the rest by value minus cost per completed task.

**Do.** Put failures in the cost: attempts ÷ success rate × price, plus the cost of each escaped error.

**Avoid.** A weighted score that lets a high "innovation" mark buy back a broken SLA. Ceilings are filters, not weights.

**Facts (December 2026).**
- Measure cost per completed task, not per token. A cheaper model that fails still bills its tokens, then the retry, then the downstream damage. [cost]
- Five kinds of value: efficiency, transformation, productivity, solution cost and performance SLAs. [guide]
- Free wins come first: caching, trimming input, fixing loops and batching cut spend without cutting quality. Effort and model changes trade quality for cost, so they come later. [cost]
- Agentic designs trade latency and cost for better task performance. Make that trade only when the gain is worth it. [agents]

## Deployment surface and agent runtime

Two choices look alike and aren't. The surface is where you reach Claude: Anthropic's own API, or a cloud such as Amazon Bedrock, Google Vertex AI or Microsoft Foundry. It decides who processes your data, which features exist and which contract applies. The runtime is who runs the loop around the model: the code that calls tools, keeps the session and restarts after a crash. That code is also called the harness. You can write it yourself, use the Agent SDK on your own servers, or let Anthropic run it as Managed Agents. The less you run, the less you control. Hard rules such as data location come first, because no feature can make up for breaking them.

**Decide.** Constraint order: residency and attestations, then required features, then model availability, then who you want on call for the loop.

**Do.** Write down the feature you give up with the surface you pick.

**Avoid.** Picking Managed Agents for a workload under a zero-retention contract, or a cloud surface without checking the feature table.

**Facts (December 2026).**
- Two separate questions decide the runtime: who supplies the harness, and who hosts it. A manual loop: you and you. Agent SDK: the SDK and you. Managed Agents: Anthropic and Anthropic. [api]
- Managed Agents keeps session history on the server. It isn't eligible for HIPAA coverage, and only the self-hosted form can fall under legacy zero data retention (ZDR). [retention]
- Who processes the data differs. On Amazon Bedrock and Google-managed Google Cloud, the cloud provider is the processor. On the Claude API, Claude Platform on AWS and Foundry, Anthropic is. [retention]
- Features differ by surface. Message Batches and `inference_geo` are missing on Bedrock, Vertex AI and Foundry. Bedrock and Vertex AI also lack the Files API and the MCP connector. [platforms]
- Managed Agents is in beta on the Claude API, Claude Platform on AWS and Bedrock. Vertex AI and Foundry don't offer it. [platforms]
- The sandbox and session state come with the runtime. If you run the loop or the Agent SDK, isolation, storage and uptime are yours. Managed Agents takes them on. [api]
- Name what you trade: latency, available features, hosting, session state, sandboxing and who holds the data. [guide]
- Model retirement dates on Bedrock and Google-managed Google Cloud are set by those platforms, not by Anthropic's own schedule. [models]

## Sources

Marks such as [design] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [design] Agent design patterns: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/agent-design.md
- [gate] Cookbook: human in the loop: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_gate_human_in_the_loop.ipynb
- [trust] Trustworthy agents in practice: https://www.anthropic.com/research/trustworthy-agents
- [errors] HTTP error codes: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/error-codes.md
- [cache] Prompt caching: design and optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-caching.md
- [latency] Latency optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/latency-optimization.md
- [workspaces] Workspaces: https://platform.claude.com/docs/en/manage-claude/workspaces
- [harness] Harness audit: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/harness-audit.md
- [toolsafe] Handle tool calls: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
- [agents] Building effective agents: https://www.anthropic.com/research/building-effective-agents
- [api] Claude API skill: https://github.com/anthropics/skills/blob/main/skills/claude-api/SKILL.md
- [multi] How we built our multi-agent research system: https://www.anthropic.com/research/multi-agent-research-system
- [cost] Cost optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/cost-optimization.md
- [guide] CCAR-P Exam Guide v1.1: https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946420/Claude_Certified_Architect_-_Professional_Exam_Guide_Updated_Dec_7.pdf
- [retention] API and data retention: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- [platforms] Platform availability: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/platform-availability.md
- [models] Claude model catalog: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/models.md
