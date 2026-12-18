# Foundations primer

The Professional exam treats the Foundations scope as known. These are its 30 task statements, from the Foundations guide v1.1 (November 2026), each cut down to what you must be able to recall.

## Agents and orchestration

### 1.1 Agentic loops
Send the request, read `stop_reason`, run the tools, append the results, repeat. `tool_use` continues and `end_turn` ends. [found]
**Trap.** Looking for words like "done" in the reply, or using a turn limit as the normal way to stop.

### 1.2 Coordinator and subagents
The coordinator routes, handles errors and combines. Subagents have their own context and don't see the coordinator's history. [found]
**Trap.** Assuming that a subagent knows what the user said earlier.

### 1.3 Passing context to subagents
Put full findings in the task prompt, with sources kept apart from content. Several subagent calls in one response run in parallel. The guide calls the tool `Task`, and it must be in `allowedTools`. [found]
**Trap.** Splitting so narrowly that nobody covers the space between the pieces.

### 1.4 Enforcement and handoffs
Use a hook or a prerequisite gate when a rule must always hold, such as no refund before the customer is verified. A handoff carries customer ID, cause, amounts and a recommended action. [found]
**Trap.** Relying on a prompt for a guarantee. Prompts fail some of the time.

### 1.5 Agent SDK hooks
`PostToolUse` can turn mixed date and status formats into one before the model sees them. A hook before the call can block it and send it to escalation. [found]
**Trap.** Asking the model to convert formats on every turn.

### 1.6 Decomposition
Fixed passes suit predictable reviews: each file, then one pass across files. Adaptive plans suit open investigations. [found]
**Trap.** One giant pass over forty files.

### 1.7 Sessions
Resume when the old context still holds, and tell Claude which files changed. `fork_session` branches from a shared start. [found]
**Trap.** Resuming with stale tool results. Start fresh with a structured summary.

## Tools and MCP

### 2.1 Tool descriptions
The description is the main signal for choosing a tool. State input formats, examples, edge cases and where the tool's job ends. [found]
**Trap.** Two tools called `analyze_content` and `analyze_document`.

### 2.2 Structured errors
Set `isError` and say the category (transient, validation, business, permission), whether a retry helps and what went wrong. [found]
**Trap.** "Operation failed", or returning an empty list when the search actually broke.

### 2.3 Tool distribution and tool choice
Give each agent the four or five tools its role needs. `auto` may answer in text, `any` forces some tool, and a named choice forces that tool. [found]
**Trap.** The newest models, including Opus 5.5 and Sonnet 5.5, reject `any` and named choices with a 400. Know the theory, then use structured outputs or `strict` tools there. [tools]

### 2.4 MCP configuration
Shared servers go in `.mcp.json` with secrets as `${VAR}`. Personal ones go in `~/.claude.json`. Resources expose catalogs without exploratory tool calls. [found]
**Trap.** Committing a token to `.mcp.json`.

### 2.5 Built-in tools
Grep searches content, Glob matches paths, Read and Write handle whole files and Edit changes a unique match. If the match isn't unique, use Read and then Write. [found]
**Trap.** Reading every file up front, when you could Grep for entry points and follow the imports.

## Claude Code

### 3.1 CLAUDE.md
Files load from managed policy, user, project and local levels, and they add up rather than replace each other. Keep each under 200 lines. Imports with `@` nest up to four levels. [memory]
**Trap.** Treating it as enforcement. It is context, so use hooks or permissions for hard rules.

### 3.2 Commands and Skills
Project commands live in `.claude/commands/`, personal ones in `~/.claude/commands/`. Skill frontmatter can set `context: fork`, `allowed-tools` and `argument-hint`. [found]
**Trap.** Putting a rarely used procedure in CLAUDE.md, which loads every time.

### 3.3 Path-specific rules
A file in `.claude/rules/` with a `paths` pattern loads only when Claude touches a matching file. [memory]
**Trap.** Copying the same test rules into a CLAUDE.md in every folder.

### 3.4 Plan mode or direct work
Plan first for large, multi-file or architectural changes. Work directly on small, clear ones. The Explore subagent keeps search output out of your context. [found]
**Trap.** A full plan for a one-line fix.

### 3.5 Iterating
Show two or three input and output pairs when words are ambiguous. Share failing tests. Let Claude interview you before a big design. [found]
**Trap.** Reporting problems that affect each other one at a time.

### 3.6 Claude Code in CI
`-p` runs without prompts. `--output-format json` with `--json-schema` gives output a script can parse. [headless]
**Trap.** Having the session that wrote the code review it. Use a fresh one.

## Prompts and structured output

### 4.1 Explicit criteria
Write rules that can be checked, such as "flag a comment only if it contradicts the code". Define severity with examples. [found]
**Trap.** "Be conservative". It doesn't improve precision.

### 4.2 Few-shot examples
Use two to four examples aimed at the unclear cases, with the reason for each. Include acceptable patterns, to cut false alarms. [found]
**Trap.** Ten examples of the easy case.

### 4.3 Schemas
A schema removes syntax errors, not wrong values. For open lists, add "other" with a detail field. [found]
**Trap.** Trusting a total because the JSON is valid.

### 4.4 Validate and retry
Send the specific error back with the retry. Make fields nullable when the source may lack them. Ask for both the stated and the calculated total. [found]
**Trap.** Retrying when the information isn't in the document at all.

### 4.5 Batches
Half price, results within 24 hours, no latency promise, no tool loop inside a request. Match results by `custom_id` and resend only the failures. [found]
**Trap.** Batching a check that blocks a merge.

### 4.6 Independent review
A model questions its own work less in the same session. Use a separate instance, one pass per file and one across files. [found]
**Trap.** Adding "now double-check yourself" and calling it a review.

## Context and reliability

### 5.1 Keeping facts
Hold amounts, dates and IDs in a "case facts" block outside the summarized history. Put key findings first, and trim tool output to the fields you need. [found]
**Trap.** Summarizing a summary until the numbers blur.

### 5.2 Escalation
Escalate at once when a person asks for a human, when policy is silent and when no progress is possible. If several customers match, ask for another identifier. [found]
**Trap.** Escalating on mood, or on the model's own confidence score.

### 5.3 Passing errors up
Report the failure type, what was tried, partial results and alternatives. An access failure isn't the same as an empty result. [found]
**Trap.** Stopping the whole workflow because one source failed.

### 5.4 Large codebases
Keep findings in a scratchpad file, send exploration to subagents and save state so a crash doesn't start you over. [found]
**Trap.** Answers about "typical patterns" in place of real file names. That is a sign of worn-out context.

### 5.5 Confidence and human review
Measure accuracy by document type and by field. Calibrate confidence on labelled data, send weak fields to people, and still sample the confident ones. [found]
**Trap.** 97% overall, hiding one field that is wrong half the time.

### 5.6 Provenance
Carry source, excerpt and date with every claim through to the final answer. Show conflicting figures with both sources. [found]
**Trap.** Reading two figures from different years as a contradiction.

## Sources

Marks such as [found] point to these pages. Explanations, decision rules and examples are original study material.

- [found] CCAR-F Exam Guide v1.1: https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf
- [tools] Tool use concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/tool-use-concepts.md
- [memory] How Claude remembers your project: https://code.claude.com/docs/en/memory
- [headless] Run Claude Code programmatically: https://code.claude.com/docs/en/headless
