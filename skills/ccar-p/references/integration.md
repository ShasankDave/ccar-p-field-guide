# Integration

Contents: Least-privilege tool configuration; Authentication and authorization posture; Relieving the binding performance constraint; Instrumentation and monitoring gaps; Selecting a retrieval architecture; Selecting a connection mechanism; Progressive discovery or monolithic context; Production reliability controls.

## Least-privilege tool configuration

Least privilege means that each part gets only the access it needs for its own job. For an agent, every tool is a thing it can do by mistake or be tricked into doing. A tool it never uses gives no benefit and still adds that risk. Extra tools also make the agent worse at its work, because it has more similar options to choose from. The best evidence is the trace, a record of what the agent really called. Compare that with what it is allowed to call, and remove the difference. Start with the tools that can change, send or delete something.

**Decide.** For each tool ask: used in the last 30 days of traces? needed by this agent or only by another? can its scope shrink to read-only or to one resource? Remove, then narrow, then replace.

**Do.** Give each subagent its own list. Never let it inherit the lead's tools by default.

**Avoid.** Keeping a write tool and adding "only use this when asked" to the prompt. A prompt isn't a permission.

**Facts (December 2026).**
- Bloated tool sets with overlapping purposes are a common failure. If a person can't say which tool applies, the agent can't either. [ctx]
- A shell gives wide reach but hands your harness one opaque string. A dedicated tool has typed arguments you can gate, log and validate. [design]
- Managed Agents supports an allowlist: switch a toolset off by default, then enable tools by name. [cmatools]
- A read-only worker should get read, search and fetch tools only. Anthropic's own example researcher is set up this way. [cmamulti]

## Authentication and authorization posture

Authentication asks who you are. Authorization asks what you may do. Integrations go wrong when a system checks the first and forgets the second. Most systems show identity with a token, a kind of digital pass. A pass has an issuer, an audience (the system it was made for) and a scope (the actions it allows). A server must refuse a pass that was made for another system, even if it is real. Passing on a user's token to the next service is like lending out your own key card: the log shows the wrong person, and the next door opens further than it should.

**Decide.** Follow the token: who issued it, for which audience, with what scope, where it is stored and who can read it. Each weak answer is a finding with its own fix.

**Do.** Check authorization on the server for every call, even when the token carries the scope.

**Avoid.** An API key in the system prompt, an environment variable the agent's shell can print, or one admin token shared by all users.

**Facts (December 2026).**
- Token passthrough is forbidden in MCP: a server must not accept a token issued for someone else and forward it downstream. It must check that the token was issued for itself. [mcpsec]
- Confused deputy: an MCP proxy with one static client ID can let an attacker reuse a user's earlier consent. The fix is consent per client, checked before the third-party flow. [mcpsec]
- Start with a small scope set and step up when a privileged operation is first attempted. Wildcard scopes widen the damage of any leak. [mcpsec]
- Managed Agents vaults inject credentials outside the sandbox, so code the agent runs can't read them, even after a prompt injection. [cmatools]
- Use one credential per end user. The audit trail then shows who the agent acted for. [operate]
- For jobs with no person present, such as CI and servers, Anthropic points to Workload Identity Federation. The job proves who it is, so there is no fixed API key to leak. [cli]

## Relieving the binding performance constraint

A bottleneck is the one part that sets the pace. Speeding up anything else changes almost nothing, just as a faster car doesn't help in a traffic jam. So measure before you choose. For time, split the wait into parts: waiting for the first token, writing the output, and work outside the model. For accuracy, split the errors: was the right document missing, or was it there and misread? Then change only the biggest part. This is also why one piece of advice, such as "add caching", is right for one system and useless for the next.

**Decide.** Break the time or the errors into parts. Change only the largest part. If accuracy is limited by missing documents, a bigger model won't find them.

**Do.** Compare before and after in the same run, because latency shifts with load and time of day. [latency]

**Avoid.** Upgrading the model as a reflex, or stacking three changes so nobody knows which one worked.

**Facts (December 2026).**
- Latency has five levers: fewer calls, shorter time to first token, fewer output tokens, faster output, less time outside the model. [latency]
- Caching mostly shortens time to first token, so it does little for a job dominated by output. [latency]
- Reranking is a cheap accuracy lever: in Anthropic's tests it took retrieval failures from 2.9% to 1.9% on top of contextual retrieval. [rag]
- Parallel tool calls and subagents cut research time by up to 90% in one system. That only helps independent work. [multi]

## Instrumentation and monitoring gaps

Ordinary monitoring asks whether the system is up. With agents that isn't enough, because an agent can be up, fast, polite and wrong. It can report that a job is done when the tool behind it failed. So you need signals at four levels: did the requests work, did the tools work, did the real result happen, and what did it cost? The third is the one most teams miss. A trace ties it together. It is the full record of one run, with each model call and tool call in order. When a failure went unnoticed, ask two questions: was the signal recorded, and did anybody get an alert?

**Decide.** Ask what signal changed when the failure began. If none was recorded, that is the gap. If it was recorded but nobody looked, the gap is the alert.

**Do.** Monitor four layers: request health, tool success, business outcome, cost.

**Avoid.** Treating HTTP 200 and low latency as proof of quality.

**Facts (December 2026).**
- What the agent says and what happened can differ. Check the outcome, such as the row in the database, not the closing message. [evals]
- The Claude SDKs and the API can both emit OpenTelemetry spans, and together they nest in one trace. [otel]
- Spans carry metadata only by default. You need full content to see why a run failed, and then the tracing backend's access and retention rules apply to your prompts. [otel]
- Cache regressions are silent. Requests still succeed and only the bill changes, so alert on the usage fields. [cache]
- You can watch decision patterns and how agents interact without reading private conversations. [multi]

## Selecting a retrieval architecture

The model can't answer from a document that it doesn't see. Retrieval is how you get the right text in front of it, and there are three ways. Full context: put everything in the prompt, which is simple and works for a small collection. An index, often called RAG: cut the documents into chunks, store them so they can be searched, and fetch the best few for each question. Agentic search: let the model look around with search tools, step by step, like a person in an archive. An index is fast but has to be built and kept up to date. Agentic search is always current but slower.

**Decide.** Small and stable: full context with caching. Large, stable, many similar questions: index. Changing fast or needing several hops: agentic search. Mixed: a hybrid.

**Do.** Define the fallback: what happens when the top score is low. Widen the search, ask, or say "not found".

**Avoid.** Building a vector database for a 60-page handbook.

**Facts (December 2026).**
- Anthropic's published threshold for skipping RAG is about 200,000 tokens, roughly 500 pages: put it all in a cached prompt. Larger windows exist now, but recall still drops as context grows. [rag] [ctx]
- Contextual retrieval adds 50 to 100 tokens of context to each chunk before indexing. Failures in the top 20 fell from 5.7% to 3.7%, to 2.9% with contextual BM25, and to 1.9% with reranking. [rag]
- BM25 earns its place on exact terms such as error codes and part numbers, where embeddings blur. [rag]
- Agentic search keeps light references and loads data when needed. It stays fresh but is slower than a prepared index. [ctx]

## Selecting a connection mechanism

There are three ways to let Claude reach something else, and they differ in how much stands between the two. A direct call to an API or a command is the shortest path: fast, simple and made for one application. MCP, the Model Context Protocol, is a standard plug. You build the connection once and many applications can use it, at the price of one more hop and one more place to secure. A handoff to another agent is for work that needs its own judgment, instructions and memory, and it is the slowest. The question is not which is most modern, but how many will use it, how fast it must be, and whether it has to think.

**Decide.** One app, one endpoint, tight latency: direct call. Many clients, one capability: MCP. A task with its own judgment and context: another agent.

**Do.** Count the hops. Each one adds latency, an auth boundary and a place to lose errors.

**Avoid.** Wrapping a single internal function in an MCP server that has one caller.

**Facts (December 2026).**
- MCP suits a capability shared by many clients. A rule of thumb from Anthropic's cookbook: reachable over the internet with a bearer token, use MCP; only reachable inside your network, use a custom tool that your own application runs. [operate]
- Since the 2026-07-28 specification, MCP is stateless: no handshake and no protocol sessions. A server that needs state hands out an explicit handle, passed as a normal argument. [mcpspec]
- Handles can be stolen or guessed, so bind them to the user and check them each time. [mcpsec]
- Agent-to-agent handoff fits work that needs its own context, model and tools. Anthropic's threads each keep their own history. [cmamulti]

## Progressive discovery or monolithic context

Every tool comes with a description that the model has to read. With five tools that is nothing. With a hundred, the descriptions fill a large part of the context before the first question arrives, and you pay for them on every turn. Progressive discovery turns it around. The model gets a search tool and a short index, and loads the full description only when it needs it. That saves space but costs an extra step each time. So it is a trade, and frequency decides it: what nearly every conversation needs should be there from the start, and what is rarely needed should wait.

**Decide.** Multiply tokens by the share of requests that use them. High share: load it up front and cache it. Low share: discover it.

**Do.** Write descriptions that say when to use the item. Discovery finds only what the description reveals.

**Avoid.** Pushing everything behind search, including the three tools used on every request.

**Facts (December 2026).**
- The tool search tool loads schemas on demand. In Anthropic's example, definitions for 50+ MCP tools took about 72K tokens up front, and search preserved far more of the window. [advtool]
- Discovered schemas are appended, so the cached prefix survives. Adding or removing tools directly rebuilds it. [tools]
- Skills work the same way: a short description always, the full file when needed. [design]
- Progressive discovery costs extra turns. Content that nearly every request uses should be loaded up front. [ctx]

## Production reliability controls

In production, calls fail, and the first reflex is to try again. Whether that is right depends on the failure. If the server was busy, wait and retry, and wait longer each time (this is called backoff). If the request itself was wrong, it will be wrong again. The dangerous case is a timeout, because you don't know whether the action happened. Repeating a search is harmless, and repeating a payment may charge someone twice. The solution is an idempotency key: a label that means "this is the same action". The server remembers it, and returns the first result instead of acting again.

**Decide.** Read the code and the timing. Bursts of 429: shape traffic. 529: back off, then fall back. Duplicates: idempotency key made once per intent, not per attempt.

**Do.** Derive the key from the business operation, such as invoice and amount, before the first attempt.

**Avoid.** A retry around a payment call with a fresh UUID each time. Every attempt looks new to the server.

**Facts (December 2026).**
- Retry 429, 500 and 529 with exponential backoff. Don't retry 400, 401, 403, 404 or 413: the same request will fail again. [errors]
- One 429 is different. Hitting the monthly spend cap carries no `retry-after`, and retries keep failing until access resumes. [errors]
- The official SDKs already retry 429 and 5xx twice. Your own wrapper on top multiplies attempts. [errors]
- A timeout doesn't tell you whether the action happened. Side-effecting tools need an idempotency key. [guide]
- Fallback routing has two causes. For a declined request, the `fallbacks` parameter (beta, not on Bedrock) re-runs it on another model. For overload, your own router switches model or queues the work. [migrate]
- MCP's `idempotentHint` is only a hint. Don't base decisions on it when the server isn't trusted. [mcpschema]

## Sources

Marks such as [ctx] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [ctx] Effective context engineering for AI agents: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- [design] Agent design patterns: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/agent-design.md
- [cmatools] Managed Agents: tools and vaults: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-tools.md
- [cmamulti] Managed Agents: multiagent sessions: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-multiagent.md
- [mcpsec] MCP security best practices: https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices
- [operate] Cookbook: operate in production: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_operate_in_production.ipynb
- [cli] Anthropic CLI: authentication: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/anthropic-cli.md
- [latency] Latency optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/latency-optimization.md
- [rag] Contextual retrieval: https://www.anthropic.com/engineering/contextual-retrieval
- [multi] How we built our multi-agent research system: https://www.anthropic.com/research/multi-agent-research-system
- [evals] Demystifying evals for AI agents: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- [otel] OpenTelemetry tracing: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/opentelemetry.md
- [cache] Prompt caching: design and optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-caching.md
- [mcpspec] MCP 2026-07-28 changelog: https://modelcontextprotocol.io/specification/2026-07-28/changelog
- [advtool] Advanced tool use on the Claude Developer Platform: https://anthropic.com/engineering/advanced-tool-use
- [tools] Tool use concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/tool-use-concepts.md
- [errors] HTTP error codes: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/error-codes.md
- [guide] CCAR-P Exam Guide v1.1: https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946420/Claude_Certified_Architect_-_Professional_Exam_Guide_Updated_Dec_7.pdf
- [migrate] Model migration guide: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/model-migration.md
- [mcpschema] MCP schema: ToolAnnotations: https://modelcontextprotocol.io/specification/2026-07-28/schema
