# Commitments, decision records, handoff and Claude Code

Contents: Commitments the architecture can't support; Architecture decision records; Operational handoff; Packaging and distributing Claude Code workflows; Configuring the Agent SDK and Claude Code; Accountability for AI-generated code.

## Commitments the architecture can't support

Sales conversations are full of words like "always", "never" and "immediately". A system with a language model can't promise those, because its answers vary and because it depends on limits and services that others control. Your job is to find such sentences before they end up in a contract, and to offer something better. A good promise can be measured, is within your control, and is backed by a part of the design. So replace the absolute word with a number, say how it is measured, and agree on what happens if it isn't met. Don't quietly delete it, because the customer still expects it.

**Decide.** For each promise ask: is it measurable, do we control it, does the design have a part that delivers it? One "no" means rewrite it or change the design.

**Do.** Replace absolutes with a number, a test set, a window and what happens on a miss.

**Avoid.** Deleting the promise quietly. The customer still expects it.

**Facts (December 2026).**
- Model output varies between runs, so "always" and "100% accurate" can't be promised. State a pass rate on an agreed test set instead. [evals]
- Availability depends on limits you don't control: rate limits, overload responses and spend caps. [errors]
- "Nothing is ever stored" fails if the design uses Batches, the Files API or Managed Agents, and flagged content may be kept anyway. [retention]
- "We'll stay on this model version" has an end date. Models are deprecated and then retired. [models]

## Architecture decision records

An architecture decision record, or ADR, is a short document that explains why something was built this way. It isn't for today, when everybody still knows. It is for the person who wants to change it in a year. That is why the rejected options matter as much as the chosen one, with the reason that each one lost. Look for two weaknesses. The first is a stakeholder who was forgotten: legal, operations or finance had a condition that isn't in the text. The second is false certainty: a sentence that presents an expectation about the model as a fact, without a measurement or a margin.

**Decide.** A complete record has context, each stakeholder's constraint, options with the reason each lost, the decision, its consequences, residual risks with owners, and a date or trigger to review it.

**Do.** Write the strongest case against your own choice, and answer it.

**Avoid.** "Claude won't hallucinate because we use RAG." Retrieval lowers the risk. It doesn't remove it.

**Facts (December 2026).**
- Say what you measured and how precisely: cases, trials and noise, not "the model performs well". [audit]
- Record the date and version of anything that changes: model ID, prices, feature availability. [models]
- Claims about savings or speed are proposals until your own eval shows quality held. [latency]

## Operational handoff

A handoff has worked when the new team can solve a problem without calling you. The documents often look complete: an architecture diagram, code, dashboards. What is missing is the knowledge that is so normal for the builders that nobody writes it down. Which limit is ours, and who can raise it? How do we go back to the previous prompt? What does a normal day cost? You find the gaps by practising. Take a likely incident, give someone the package, and see where they get stuck. An assumption is the most dangerous gap, because it only shows up when it turns out to be wrong.

**Decide.** Give the package to someone who wasn't there and have them run one incident from it. The first question they ask is the gap.

**Do.** Include what normal looks like: usual cost per day, hit rate, pass rate and latency.

**Avoid.** A handoff of diagrams and code, with no eval set and no owner for the model's retirement date.

**Facts (December 2026).**
- Prompts need versions and a way back. Pin production to an explicit version and review the change of that number. [version]
- Keep the last known good set together: model ID, prompt version, tool schemas, eval results. Any one of them can cause a regression. [migrate]
- The new owner needs to know which 429 means "wait" and which means "someone must raise the spend cap". [errors]
- Long-running agents may be mid-task during a release, so say how versions overlap. [multi]

## Packaging and distributing Claude Code workflows

One team has a good way of working with Claude Code, and now forty teams want it. If everybody copies the files, you soon have forty versions. A plugin solves that. It is a package with skills, agents, hooks and connections, with a version number. A marketplace is the catalog from which teams install it. Managed settings are rules from the organization that individual users can't change. The design question is who decides what. What protects the organization, such as which sources are trusted, is set centrally. What is a matter of taste or belongs to one project stays with the team.

**Decide.** Central: anything that protects the organization, such as marketplace sources, bypass mode, hooks and MCP servers. Local: anything about style or project habits.

**Do.** Release plugin versions through review, and pin them by commit.

**Avoid.** A wiki page with setup steps, or copying one team's `.claude` folder into forty repositories.

**Facts (December 2026).**
- A plugin can hold skills, commands, agents, hooks and an `.mcp.json`, described by `.claude-plugin/plugin.json`. [pluginsrepo]
- A marketplace is a catalog file listing plugins and their sources. Entries can be pinned to a commit. [marketplace]
- Managed-only keys include `strictKnownMarketplaces` (allowlist of sources), `blockedMarketplaces`, `allowManagedHooksOnly`, `allowManagedPermissionRulesOnly` and `allowManagedMcpServersOnly`. [settings]
- An empty `strictKnownMarketplaces` list blocks every marketplace. [strict]
- Plugin subagents ignore `hooks`, `mcpServers` and `permissionMode` in their frontmatter, for security. [subagents]

## Configuring the Agent SDK and Claude Code

Claude Code can change files and run commands, so you have to decide how far it may go by itself. The permission mode sets the general behavior: ask first, plan only, or run what was approved beforehand. Permission rules allow or forbid specific commands. A hook is your own script that runs at a fixed moment, for instance just before a command, and can stop it. Headless means that it runs without a person, as in CI, the system that tests and builds code automatically. That is the key question in every case: is somebody watching? If not, nobody can answer a question, so everything it may do must be listed beforehand.

**Decide.** Is someone watching? Then `default`, `acceptEdits` or `plan`. Nobody there: `dontAsk` plus an allowlist. Throwaway container: bypass can be acceptable.

**Do.** Set `permissions.disableBypassPermissionsMode` to `"disable"` in managed settings. [modes]

**Avoid.** `--dangerously-skip-permissions` on a CI runner that holds deployment keys.

**Facts (December 2026).**
- `default` asks before edits and commands. `acceptEdits` also allows file edits and common file commands. `plan` explores first. `auto` lets a classifier review actions. `dontAsk` denies anything not approved in advance. `bypassPermissions` runs nearly everything and belongs only in isolated containers. [modes]
- Deny rules hold in every mode. Allow rules have no effect in `bypassPermissions`. [modes]
- For locked-down CI, use `claude -p` with `--permission-mode dontAsk` and an explicit `--allowedTools` list. [modes]
- A hook that exits 2 blocks the call and passes stderr to Claude as the reason. Any other non-zero code lets the call proceed unless `onFailure` is set to `block`. [hooks]
- The docs say to enforce allow and deny with permissions, not with hooks alone, because hook filters are best-effort. [hooks]
- A subagent is a Markdown file in `.claude/agents/` with `name` and `description`, plus optional `tools`, `model`, `permissionMode` and `maxTurns`. If you leave out `tools`, it inherits what the parent has. [subagents]
- `claude -p` runs a project's hooks and MCP servers even in a folder you never trusted. Add `--bare` to skip them. [headless]
- For CI, `--output-format json` with `--json-schema` returns checked output, and `is_error` shows whether the run failed. [headless]
- The SDK also caps a run with `max_turns` and `max_budget_usd`. [sdk]

## Accountability for AI-generated code

Claude can write code faster than people can read it. The risk is not only that there are mistakes in it, but that nobody feels responsible for them any more. Ownership means that a named person understands the change, can explain it, and will be called when it breaks. A test can't do that, and neither can an AI review. Those are filters: useful, because they catch mistakes early, but they don't answer for anything. So look for the moment at which a person takes responsibility, and make sure that the system enforces it. To keep that feasible, changes have to be small enough to really read.

**Decide.** Find the moment a named person takes responsibility. If it is missing, or the same agent wrote and approved the change, that is the gap.

**Do.** Require a human approver who can explain the change, enforced by branch protection and not by custom.

**Avoid.** Counting an AI review as the second approval.

**Facts (December 2026).**
- Automated review is a filter, not an owner. Anthropic's code-review plugin runs four agents in parallel and reports only findings scored 80 or higher. [codereview]
- Automated checks can layer: patterns on each edit, a model review of the diff, then a deeper review at commit. [secguide]
- When writing speeds up, review becomes the bottleneck, so reviewers need smaller changes and proof such as a failing test that now passes. [prreview]

## Sources

Marks such as [evals] point to these pages. Lines without a mark are design judgment, not statements by Anthropic.

- [evals] Demystifying evals for AI agents: https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- [errors] HTTP error codes: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/error-codes.md
- [retention] API and data retention: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention
- [models] Claude model catalog: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/models.md
- [audit] Eval health checklist: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/evals/eval-audit.md
- [latency] Latency optimization: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/latency-optimization.md
- [version] Cookbook: prompt versioning and rollback: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_prompt_versioning_and_rollback.ipynb
- [migrate] Model migration guide: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/model-migration.md
- [multi] How we built our multi-agent research system: https://www.anthropic.com/research/multi-agent-research-system
- [pluginsrepo] Claude Code plugins: https://github.com/anthropics/claude-code/blob/main/plugins/README.md
- [marketplace] Official plugin marketplace file: https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json
- [settings] All settings: https://code.claude.com/docs/en/settings-reference
- [strict] Example settings files: https://github.com/anthropics/claude-code/tree/main/examples/settings
- [subagents] Create custom subagents: https://code.claude.com/docs/en/sub-agents
- [modes] Choose a permission mode: https://code.claude.com/docs/en/permission-modes
- [hooks] Hooks reference: https://code.claude.com/docs/en/hooks
- [headless] Run Claude Code programmatically: https://code.claude.com/docs/en/headless
- [sdk] Claude Agent SDK types: https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/types.py
- [codereview] Code review plugin: https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-review/README.md
- [secguide] Security guidance plugin: https://github.com/anthropics/claude-plugins-official/blob/main/plugins/security-guidance/README.md
- [prreview] Cookbook: review pull requests: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_review_pull_requests.ipynb
