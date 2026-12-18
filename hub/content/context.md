title: Context management
nav: Context
pick: Case facts + batches, keep 10
question: What should the model see on the next call?
stance: Treat context as a budget. Keep what the next step needs, and store facts somewhere that a summary can't blur.
finding: Dropping one old turn per call cost more than keeping everything: {{context|Last 10 turns|cost}}k billed tokens against {{context|Full history|cost}}k, because each cut breaks the cache. Cutting in batches and pinning the key facts kept {{context|Case facts + batches, keep 10|facts}}% of them for {{context|Case facts + batches, keep 10|cost}}k.
kind: Simulated
method: 200 sessions of 60 turns with 40 planted facts. Token costs are exact arithmetic for a prefix cache that charges a tenth for reads and full price for the rest. A fact survives each summary 80% of the time, and gets written to notes 95% of the time.
limits: It counts facts that are still present, not whether a model uses them. Long contexts also get harder to use. Your cache prices and summary quality will differ.
portable: Cache rules differ most. Some providers cache by themselves and some need markers, with different minimum sizes, lifetimes and write prices. "Stable things first" helps on all of them.

### Start with
- Recent turns kept | 10 | the agent asks for things it was told
- Cut when history reaches | 20 turns | prompts cost little: later
- Pinned facts | under 600 tokens | facts outlive the session: use a database
- Budget for the whole prompt | 50,000 tokens | recall tests pass at a larger size

### What happens when history grows?
Choose: Keep it all while it fits and the cache is warm. Then cut in batches, not one turn at a time.
Switch: Summarize when early turns matter only in outline. Clear old tool results when they can be fetched again. [ctxeng]
Avoid: A sliding window on every call. You lose the facts and the cache discount together.
Evidence: Cached and uncached tokens per call, and the rule that triggers a cut.

### Where do the facts live?
Choose: A small typed block for amounts, dates, IDs and decisions, outside the history. Update it in code.
Switch: Move it to a database when facts outlive the session or several agents share them.
Avoid: Trusting a summary of a summary with a number.
Evidence: Each fact with its source turn, so that you can explain a decision later.

### What goes where in the prompt?
Choose: Stable first: instructions, tools, reference text. Then history. Then the question. Caches match from the start, so anything that changes early spoils the rest. [oaicache] [acache]
Switch: Put critical rules near the end as well if tests show that they get lost in long contexts. [middle]
Avoid: A timestamp or user name at the top.
Evidence: The assembled prompt with a version for each part.

### One context or several?
Choose: One, while the work fits.
Switch: Use a subagent when a side task would pour in text that you won't need again. Ask it for a short result and a pointer to the full one.
Avoid: Splitting one line of reasoning across agents that can't see each other's work.
Evidence: What each agent received and returned.

### What does it remember between sessions?
Choose: Little, on purpose: stable preferences and open tasks, each with a source and a date. Let the user see and delete them.
Switch: Keep a fuller history when the job depends on it, with an expiry date.
Avoid: Saving whatever the model finds interesting. Hostile text can end up in memory and come back later. [owasp]
Evidence: Who or what wrote each memory, when, and who removed it.

### Practices
- Set a token budget per section and measure it. | Wait for the limit error to tell you.
- Keep big results in files and pass a reference. | Paste a whole log into the conversation.
- Test recall at the length you really run. | Trust the advertised window size.
sources: ctxeng owasp oaicache gcache acache middle dbx
