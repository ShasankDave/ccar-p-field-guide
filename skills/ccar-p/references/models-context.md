# Models, prompts and context

Contents: Selecting a model tier; Diagnosing and revising a system prompt; Choosing a prompting technique; Context composition and token economics; Cache breakpoints and reusable packaging; Reasoning effort and the context lifecycle.

## Selecting a model tier

A tier is a size of model: small, fast and cheap at one end, large, slow and expensive at the other. The question is not which model is best, but which models are ruled out. Write down every hard limit: maximum response time, maximum cost, minimum accuracy, rules about stored data. Each limit removes some models. If one is left, you are done. If several are left, take the cheapest per finished task. If none is left, a limit has to change, and that is a useful thing to tell the customer. Always name the limit that a tier breaks.

**Decide.** List binding constraints, strike each tier that breaks one and name the constraint. If several survive, take the cheapest per completed task.

**Do.** Test the stronger model at lower effort before building a cascade of models.

**Avoid.** "Start with the biggest and optimize later" when a latency or retention limit already rules it out.

**Facts (December 2026).**
- The current line, in input / output dollars per million tokens: Haiku 5.5 at 0.10 / 0.50 for prompts up to 100K tokens (0.50 / 2.50 above), Sonnet 5.5 at 2 / 10, Opus 5.5 at 4 / 20, Fable 5.2 at 8 / 40. [models]
- All four have a 1M-token context window and up to 128K output tokens, so window size rarely separates them now. [models]
- Fable 5.2 needs 30-day data retention. Without special authorization it fails a zero-retention requirement whatever its quality. [retention]
- Don't memorize limits for code. The Models API reports each model's context window and supported features at run time. [models]

## Diagnosing and revising a system prompt

A system prompt is the standing instruction that comes before every conversation. Weak prompts rarely fail because they say something wrong. They fail because they leave something out, and the model fills the gap with a guess that can differ each time. The usual gaps are scope (what it should and shouldn't handle), the format of the answer, and what to do when it isn't sure. The opposite mistake is a prompt so full of rules that they contradict each other. You want the middle: say what matters, explain why, and leave the wording free.

**Decide.** Trace each bad output to one missing instruction: role, scope, input meaning, output format, or what to do when unsure. Change that one thing.

**Do.** Say what to do in the uncertain case. Silence there is the commonest cause of invented answers.

**Avoid.** Adding "IMPORTANT: never..." lines after each incident until rules conflict.

**Facts (December 2026).**
- Aim for the right altitude: specific enough to steer, loose enough to allow judgment. Both hard-coded if-else rules and vague advice fail. [ctx]
- Start minimal, then add instructions or examples in response to failures you have seen. Minimal doesn't have to mean short. [ctx]
- A few varied, typical examples beat a long list of edge-case rules. [ctx]
- Keep dates, names and modes out of the system prompt. They break the cache for everything after them. [cache]

## Choosing a prompting technique

A technique is a treatment, so you need a diagnosis first. Zero-shot means that you only ask. Few-shot means that you add some examples, which teaches style and borderline cases that are hard to describe. Thinking lets the model reason before it answers, which helps with several steps that depend on each other. Structured output forces the reply into a fixed shape, such as JSON with named fields, so your code can read it. Each one repairs a different failure and each one costs something. None of them repairs a missing fact. For that the model needs the document, not a better instruction.

**Decide.** Wrong shape: structured output. Wrong style or boundary: few-shot. Wrong multi-step logic: thinking, then more effort. Missing facts: retrieval, not prompting.

**Do.** Start zero-shot and add one technique per observed failure.

**Avoid.** Asking for "step by step" in the visible answer on a model that already thinks. You pay for the reasoning twice.

**Facts (December 2026).**
- Structured outputs guarantee the shape through a JSON schema. They don't guarantee that the content is true. A refusal or a `max_tokens` stop can still break the shape. [tools]
- On current models, thinking is adaptive: Claude decides when and how much, and you steer it with effort. Fixed `budget_tokens` values return a 400 on these models. [api]
- Forcing a tool call to get JSON returns a 400 on several current models, including Opus 5.5 and Sonnet 5.5. Use structured outputs or `auto` with `strict` tools. [tools]
- Examples teach format and judgment best when they are few, diverse and typical. [ctx]

## Context composition and token economics

The model reads its whole context again on every call: instructions, tool descriptions, documents and the conversation so far. In a loop of twenty turns, something added in turn two is paid for eighteen more times. That is why the largest cost is often something nobody looks at, such as old tool results or descriptions of tools that are never used. Too much context also hurts quality, because the important line has to compete with everything around it. So treat context as a budget. Multiply the size of each block by how often it is sent, and start cutting at the top of that list.

**Decide.** Rank blocks by tokens × calls. Cut in this order: unused tools, stale tool results, duplicated documents, then instructions.

**Do.** Measure with the token-counting endpoint before and after. [api]

**Avoid.** Trimming the system prompt by 300 tokens while 40K tokens of old tool output ride along on every turn.

**Facts (December 2026).**
- As context fills, recall gets worse. Treat context as finite even when the window isn't full. [ctx]
- An agent loop re-sends the whole conversation each turn, so cost grows with roughly the square of the number of turns. [cost]
- Total prompt size is `input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`. `input_tokens` alone is only the uncached rest. [cache]
- Tool definitions can be a large hidden cost: one measured set of 50+ MCP tools took about 72K tokens before any work began. [advtool]

## Cache breakpoints and reusable packaging

Prompt caching lets the API remember the beginning of your prompt, so that the next request pays a small fraction for that part. It works on a prefix, which means everything from the first character up to a marker that you place, called a breakpoint. The match must be exact. One changed character near the top makes everything after it new again. So the order matters more than anything else: what never changes goes first, what changes in each request goes last, and the marker sits on the border between them. Saving to the cache costs a little extra, so a marker in the wrong place is worse than none.

**Decide.** Put a breakpoint where stability changes: after tools and system, after shared documents, after the latest turn. Pick the 1-hour lifetime only when requests start 5 to 60 minutes apart.

**Do.** Add a test that sends the same request twice and asserts `cache_read_input_tokens > 0`.

**Avoid.** A timestamp, user name or unsorted JSON near the top of the prompt.

**Facts (December 2026).**
- A cache hit needs an identical prefix. The render order is tools, then system, then messages, and one changed byte loses everything after it. [cache]
- You get up to 4 breakpoints. The default lifetime is 5 minutes, with 1 hour as an option, and each read resets the timer for free. [cache]
- Writes cost 1.25 times the input price (5-minute) or 2 times (1-hour). Reads cost 0.1 times on many models and less on the newest: 0.05 on Opus 5.5 and Sonnet 5.5, 0.025 on Fable 5.2. [cache]
- Prefixes under the model's minimum silently don't cache. The minimum runs from 512 to 4,096 tokens depending on the model. [cache]
- Package repeated know-how as Skills. Only the short description sits in the stable prefix, and the body is added later, when a request needs it. [design]
- To give a new operator instruction mid-conversation, append a `role: "system"` message on models that support it. Don't edit the top-level prompt. [cache]

## Reasoning effort and the context lifecycle

A long-running agent has two problems: how hard to think, and what to remember. Effort is the dial for the first. Higher effort thinks longer, costs more and answers later. For the second there are three tools that are easy to mix up. Context editing throws away old tool results but keeps the conversation. Compaction replaces a long conversation with a summary, like meeting notes in place of a recording. Memory writes chosen facts to a file outside the conversation, so that they are still there next week. Editing and compaction keep one session healthy. Only memory survives it.

**Decide.** Old tool output is the bulk: context editing. The conversation itself is long: compaction. The fact must outlive the session: memory.

**Do.** Combine them. Many long-running agents use all three. [design]

**Avoid.** Using compaction as memory. A summary isn't a record you can query next week.

**Facts (December 2026).**
- Effort runs `low`, `medium`, `high`, `xhigh`, `max`. The default is `high`, except on Opus 5.5 and Haiku 5.5, where it is `medium`. [api]
- Context editing removes stale tool results or thinking. Compaction replaces history with a summary near the limit. Memory keeps facts in files you host, across sessions. [design]
- With compaction, append the whole `response.content`. Keeping only the text silently loses the compaction state. [api]
- Changing effort or thinking invalidates the message cache, so fix it per route. [cache]
- Summaries should favor recall first, then precision: a dropped decision costs more than a spare sentence. [ctx]

## Sources

Marks such as [models] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [models] Claude model catalog: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/models.md
- [retention] API and data retention: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- [ctx] Effective context engineering for AI agents: https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- [cache] Prompt caching: design and optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-caching.md
- [tools] Tool use concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/tool-use-concepts.md
- [api] Claude API skill: https://github.com/anthropics/skills/blob/main/skills/claude-api/SKILL.md
- [cost] Cost optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/cost-optimization.md
- [advtool] Advanced tool use on the Claude Developer Platform: https://anthropic.com/engineering/advanced-tool-use
- [design] Agent design patterns: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/agent-design.md
