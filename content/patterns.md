# Architecture: best practices and anti-patterns

Each pair names a design you will meet in a review, why it fails and what replaces it. The numbers point to the exam objectives it belongs to.

## Shape of the system

### An agent for a fixed process
**Anti-pattern.** A model decides the order of five steps that never change. Each run costs more and behaves a little differently.
**Best practice.** Put the order in code and let the model do the content of each step. Use an agent only where the steps can't be known in advance and errors can be caught. [agents] [api]
**Objectives.** 1.3, 1.5

### A committee of subagents
**Anti-pattern.** Researcher, writer and critic agents pass the full text along a chain. Tokens multiply and nobody holds the whole picture.
**Best practice.** Split only independent work. Give each subagent an objective, an output format, tools and a boundary, and have it return a short result with a reference to the full one. [multi] [ctx]
**Objectives.** 1.4, 3.6

### A surface chosen by habit
**Anti-pattern.** The team picks its usual cloud, then finds that a required feature isn't offered there.
**Best practice.** Check residency, then features, then model availability, then ownership, against the published tables. Record what you give up. [platforms] [retention]
**Objectives.** 1.6, 5.5

## Context and prompts

### A living system prompt
**Anti-pattern.** The date, the user's name and feature flags are inserted at the top. Every request misses the cache.
**Best practice.** Freeze tools and system text. Add changing facts later in the messages. Assert cache reads in a test. [cache]
**Objectives.** 2.2, 2.5

### Everything in the window
**Anti-pattern.** All manuals, all tools and all history go in, because the window is large enough.
**Best practice.** Load what most requests need, discover the rest, and clear stale tool results. Recall falls as context grows. [ctx] [tools]
**Objectives.** 2.4, 2.6, 3.7

### A summary used as a database
**Anti-pattern.** The team trusts compaction to remember customer facts across days.
**Best practice.** Keep durable facts in memory files or your own store. Use compaction only within a session. [design]
**Objectives.** 2.6

## Tools and integration

### The all-purpose shell
**Anti-pattern.** One shell tool does everything, including deletes and deploys. The harness sees only a string.
**Best practice.** Start broad for exploration, then promote risky actions to dedicated tools you can gate, validate and log. [design]
**Objectives.** 3.1, 5.1

### The forwarded token
**Anti-pattern.** An MCP server accepts the user's token and sends it on to another API.
**Best practice.** Check that the token was issued for your server, then use a separate, narrow credential downstream. [mcpsec]
**Objectives.** 3.2

### The hopeful retry
**Anti-pattern.** A timeout on a payment leads to another attempt with a new request ID.
**Best practice.** One idempotency key per business intent, created before the first attempt. Back off on 429, 500 and 529 only. [errors] [guide]
**Objectives.** 3.8

### A vector store by default
**Anti-pattern.** A 60-page handbook gets chunking, embeddings and a reranker.
**Best practice.** Small and stable goes in a cached prompt. Large goes in a contextual index with BM25 and reranking. Fast-changing data goes to agentic search. [rag] [ctx]
**Objectives.** 3.5

## Evaluation and operations

### Green dashboards, wrong outcomes
**Anti-pattern.** Monitoring covers uptime and latency. The agent reports success while the write failed.
**Best practice.** Check the end state in the real system, and return tool errors as errors. [evals] [tools]
**Objectives.** 3.4, 4.1

### One run, one winner
**Anti-pattern.** A prompt ships because it scored three points higher on 50 cases, once.
**Best practice.** Work out the noise floor first, pair the runs and fix the trial count in advance. [audit]
**Objectives.** 4.4

### The uncalibrated judge
**Anti-pattern.** A model grades itself, sees which answer is new and prefers the longer one.
**Best practice.** Blind and shuffle the pairs, use a different judge and check its agreement with people. [audit]
**Objectives.** 4.3

### A model string on autopilot
**Anti-pattern.** The team changes the model ID and deploys.
**Best practice.** Scan for removed parameters and changed defaults, run both versions on the same suite, shift in steps. [migrate]
**Objectives.** 4.7, 6.3

## Safety and ownership

### The polite guardrail
**Anti-pattern.** The prompt says "never send money without approval", and the tool sends it anyway.
**Best practice.** Enforce it in code at the action, with approval tied to the exact call. [asynctool] [cmatools]
**Objectives.** 5.1, 5.4

### Reading and acting in one agent
**Anti-pattern.** The agent that opens strangers' email can also forward it.
**Best practice.** Keep untrusted text in tool results, separate reading from acting, and hold side effects after an untrusted read. [toolsafe] [jail]
**Objectives.** 5.2

### Approval by reflex
**Anti-pattern.** A person confirms every step and soon stops reading.
**Best practice.** Gate the last reversible moment only, and show the exact effect. [trust] [gate]
**Objectives.** 1.1, 5.4

### Nobody's code
**Anti-pattern.** An agent writes it, an agent approves it and CI merges it.
**Best practice.** Automated review filters. A named code owner approves and can explain the change. [codereview] [prreview]
**Objectives.** 7.3

## Ten questions for any architecture review

1. Which steps can't be undone, and who approves them? (1.1, 5.4)
2. Could a workflow or a single call do this? (1.3)
3. Which limit binds first at peak? (1.2, 3.3)
4. Who can write to each thing the model reads? (5.2)
5. Which tools would you miss if they were removed? (3.1)
6. Where does each token come from, and who is it for? (3.2)
7. What happens on the second attempt of every side effect? (3.8)
8. Which check compares claims with the real end state? (3.4, 4.1)
9. Which obligation has no evidence behind it? (5.5)
10. What would the next team ask first? (6.3)
