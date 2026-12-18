# Anti-patterns to look for in a review

Compare the design with each pair. Report only those that apply, with the consequence for this system.

## Shape of the system

### An agent for a fixed process
**Anti-pattern.** A model decides the order of five steps that never change. Each run costs more and behaves a little differently.
**Best practice.** Put the order in code and let the model do the content of each step. Use an agent only where the steps can't be known in advance and errors can be caught. [agents] [api]

### A committee of subagents
**Anti-pattern.** Researcher, writer and critic agents pass the full text along a chain. Tokens multiply and nobody holds the whole picture.
**Best practice.** Split only independent work. Give each subagent an objective, an output format, tools and a boundary, and have it return a short result with a reference to the full one. [multi] [ctx]

### A surface chosen by habit
**Anti-pattern.** The team picks its usual cloud, then finds that a required feature isn't offered there.
**Best practice.** Check residency, then features, then model availability, then ownership, against the published tables. Record what you give up. [platforms] [retention]

## Context and prompts

### A living system prompt
**Anti-pattern.** The date, the user's name and feature flags are inserted at the top. Every request misses the cache.
**Best practice.** Freeze tools and system text. Add changing facts later in the messages. Assert cache reads in a test. [cache]

### Everything in the window
**Anti-pattern.** All manuals, all tools and all history go in, because the window is large enough.
**Best practice.** Load what most requests need, discover the rest, and clear stale tool results. Recall falls as context grows. [ctx] [tools]

### A summary used as a database
**Anti-pattern.** The team trusts compaction to remember customer facts across days.
**Best practice.** Keep durable facts in memory files or your own store. Use compaction only within a session. [design]

## Tools and integration

### The all-purpose shell
**Anti-pattern.** One shell tool does everything, including deletes and deploys. The harness sees only a string.
**Best practice.** Start broad for exploration, then promote risky actions to dedicated tools you can gate, validate and log. [design]

### The forwarded token
**Anti-pattern.** An MCP server accepts the user's token and sends it on to another API.
**Best practice.** Check that the token was issued for your server, then use a separate, narrow credential downstream. [mcpsec]

### The hopeful retry
**Anti-pattern.** A timeout on a payment leads to another attempt with a new request ID.
**Best practice.** One idempotency key per business intent, created before the first attempt. Back off on 429, 500 and 529 only. [errors] [guide]

### A vector store by default
**Anti-pattern.** A 60-page handbook gets chunking, embeddings and a reranker.
**Best practice.** Small and stable goes in a cached prompt. Large goes in a contextual index with BM25 and reranking. Fast-changing data goes to agentic search. [rag] [ctx]

## Evaluation and operations

### Green dashboards, wrong outcomes
**Anti-pattern.** Monitoring covers uptime and latency. The agent reports success while the write failed.
**Best practice.** Check the end state in the real system, and return tool errors as errors. [evals] [tools]

### One run, one winner
**Anti-pattern.** A prompt ships because it scored three points higher on 50 cases, once.
**Best practice.** Work out the noise floor first, pair the runs and fix the trial count in advance. [audit]

### The uncalibrated judge
**Anti-pattern.** A model grades itself, sees which answer is new and prefers the longer one.
**Best practice.** Blind and shuffle the pairs, use a different judge and check its agreement with people. [audit]

### A model string on autopilot
**Anti-pattern.** The team changes the model ID and deploys.
**Best practice.** Scan for removed parameters and changed defaults, run both versions on the same suite, shift in steps. [migrate]

## Safety and ownership

### The polite guardrail
**Anti-pattern.** The prompt says "never send money without approval", and the tool sends it anyway.
**Best practice.** Enforce it in code at the action, with approval tied to the exact call. [asynctool] [cmatools]

### Reading and acting in one agent
**Anti-pattern.** The agent that opens strangers' email can also forward it.
**Best practice.** Keep untrusted text in tool results, separate reading from acting, and hold side effects after an untrusted read. [toolsafe] [jail]

### Approval by reflex
**Anti-pattern.** A person confirms every step and soon stops reading.
**Best practice.** Gate the last reversible moment only, and show the exact effect. [trust] [gate]

### Nobody's code
**Anti-pattern.** An agent writes it, an agent approves it and CI merges it.
**Best practice.** Automated review filters. A named code owner approves and can explain the change. [codereview] [prreview]

## Sources

Marks such as [agents] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [agents] Building effective agents: https://www.anthropic.com/research/building-effective-agents
- [api] Claude API skill: https://github.com/anthropics/skills/blob/main/skills/claude-api/SKILL.md
- [multi] How we built our multi-agent research system: https://www.anthropic.com/research/multi-agent-research-system
- [ctx] Effective context engineering for AI agents: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- [platforms] Platform availability: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/platform-availability.md
- [retention] API and data retention: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- [cache] Prompt caching: design and optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-caching.md
- [tools] Tool use concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/tool-use-concepts.md
- [design] Agent design patterns: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/agent-design.md
- [mcpsec] MCP security best practices: https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices
- [errors] HTTP error codes: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/error-codes.md
- [guide] CCAR-P Exam Guide v1.1: https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946420/Claude_Certified_Architect_-_Professional_Exam_Guide_Updated_Dec_7.pdf
- [rag] Contextual retrieval: https://www.anthropic.com/engineering/contextual-retrieval
- [evals] Demystifying evals for AI agents: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- [audit] Eval health checklist: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/evals/eval-audit.md
- [migrate] Model migration guide: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/model-migration.md
- [asynctool] Handle async tool output safely: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-async-tool-output-safely
- [cmatools] Managed Agents: tools and vaults: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-tools.md
- [toolsafe] Handle tool calls: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
- [jail] Mitigate jailbreaks and prompt injections: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks
- [trust] Trustworthy agents in practice: https://www.anthropic.com/research/trustworthy-agents
- [gate] Cookbook: human in the loop: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_gate_human_in_the_loop.ipynb
- [codereview] Code review plugin: https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/README.md
- [prreview] Cookbook: review pull requests: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_review_pull_requests.ipynb
