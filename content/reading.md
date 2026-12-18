# Further reading

One line each: objective, title, address, what it adds. `F` marks a Foundations statement, `shape-` an agent architecture. Official pages only.
P = platform.claude.com/docs/en, C = code.claude.com/docs/en, B = claude-cookbooks, A = www.anthropic.com, R = claude.com/resources/articles, M = modelcontextprotocol.io

1.1 | Permission policies | P/managed-agents/permission-policies | How to let safe tools run and pause on the rest.
1.1 | Handle approvals and user input | C/agent-sdk/user-input | The approval callback, if you run the agent yourself.
1.2 | Scaling Managed Agents | A/research/managed-agents | Why Anthropic separates the model, the loop and the sandbox.
1.2 | Securely deploying AI agents | C/agent-sdk/secure-deployment | Isolation, credentials and network limits around an agent.
1.3 | Cookbook: basic workflows | B/patterns/agents/basic_workflows.ipynb | Chaining, routing and parallel calls in short code.
1.3 | Cookbook: evaluator and optimizer | B/patterns/agents/evaluator_optimizer.ipynb | The loop to use when you can state clear criteria.
1.4 | Cookbook: orchestrator and workers | B/patterns/agents/orchestrator_workers.ipynb | A lead that decides the subtasks at run time.
1.4 | Harness design for long-running apps | A/engineering/harness-design-long-running-apps | A planner, a generator and an evaluator at work.
1.5 | Optimizing for cost and intelligence | P/about-claude/models/optimizing-for-cost-and-intelligence | How to weigh quality against spend.
1.5 | Cookbook: plan big, execute small | B/managed_agents/CMA_plan_big_execute_small.ipynb | A large model plans and small ones do the volume.
1.6 | Features overview | P/build-with-claude/overview | Which feature works on which cloud, in one table.
1.6 | Hosting the Agent SDK | C/agent-sdk/hosting | What you must run yourself: containers, sessions, scaling.
2.1 | Models overview | P/about-claude/models/overview | Current models, limits and prices.
2.1 | Cookbook: consult an advisor | B/managed_agents/CMA_consult_an_advisor.ipynb | A cheaper model that asks a stronger one for help.
2.2 | Prompting best practices | P/build-with-claude/prompt-engineering/claude-prompting-best-practices | The main prompting reference. Read all of it once.
2.2 | Modifying system prompts | C/agent-sdk/modifying-system-prompts | Append to the default prompt or replace it.
2.3 | Structured outputs | P/build-with-claude/structured-outputs | Schemas, strict tools and their limits.
2.3 | Thinking | P/build-with-claude/thinking | How reasoning works on current models.
2.4 | Context windows | P/build-with-claude/context-windows | What counts and what happens at the limit.
2.4 | Token counting | P/build-with-claude/token-counting | Measure a prompt before you send it.
2.5 | Cache diagnostics | P/build-with-claude/cache-diagnostics | Find out why a cache read missed.
2.5 | Agent Skills overview | P/agents-and-tools/agent-skills/overview | How Skills load in stages.
2.6 | Effort | P/build-with-claude/effort | What each level trades.
2.6 | Cookbook: memory, compaction or tool clearing | B/tool_use/context_engineering/context_engineering_tools.ipynb | The three compared on one task.
3.1 | Configure permissions | C/permissions | Allow, ask and deny rules, and which wins.
3.1 | Writing effective tools for agents | A/research/writing-tools-for-agents | Fewer, clearer tools, tested with agents.
3.2 | MCP authorization | M/specification/2026-07-28/basic/authorization | Audience checks and why tokens are never passed through.
3.2 | Managed Agents vaults | P/managed-agents/vaults | Credentials the model never sees.
3.3 | Rate limits | P/api/rate-limits | Which limit you hit, and how caching changes it.
3.3 | Reducing latency | P/test-and-evaluate/strengthen-guardrails/reduce-latency | The order in which to try fixes.
3.4 | Managed Agents observability | P/managed-agents/observability | What is recorded for each session.
3.4 | Cookbook: OpenTelemetry tracing | B/observability/opentelemetry_tracing.ipynb | Spans from a real run.
3.5 | Cookbook: retrieval augmented generation | B/capabilities/retrieval_augmented_generation/guide.ipynb | Measures retrieval and answers separately.
3.5 | Cookbook: contextual embeddings | B/capabilities/contextual-embeddings/guide.ipynb | Builds contextual retrieval step by step.
3.6 | MCP architecture | M/docs/2026-07-28/learn/architecture | Hosts, clients, servers and what each owns.
3.6 | MCP connector | P/agents-and-tools/mcp-connector | Call remote servers straight from the API.
3.7 | Tool search tool | P/agents-and-tools/tool-use/tool-search-tool | Load tool definitions only when needed.
3.7 | Programmatic tool calling | P/agents-and-tools/tool-use/programmatic-tool-calling | Keep bulky results out of context.
3.8 | Refusals and fallback | P/build-with-claude/refusals-and-fallback | Fallback routing after a declined request.
3.8 | API errors | P/api/errors | Every error type, with its cause.
4.1 | Define success criteria and build evaluations | P/test-and-evaluate/develop-tests | Turn "good" into something you can measure.
4.1 | Cookbook: tool evaluation | B/tool_evaluation/tool_evaluation.ipynb | Tests whether agents use your tools well.
4.2 | Cookbook: building evals | B/misc/building_evals.ipynb | Code, human and model grading side by side.
4.2 | Cookbook: generate test cases | B/misc/generate_test_cases.ipynb | Fill gaps when real cases are few.
4.3 | Define outcomes | P/managed-agents/define-outcomes | Rubrics graded by a separate grader.
4.3 | Cookbook: verify with an outcome grader | B/managed_agents/CMA_verify_with_outcome_grader.ipynb | A grader sends weak work back.
4.4 | Infrastructure noise in agentic evals | A/engineering/infrastructure-noise | Why the same model can score differently.
4.4 | Cookbook: agentic search benchmarks | B/evals/agentic_search/reproduce_agentic_search_benchmarks.ipynb | A full, repeatable comparison.
4.5 | Cookbook: incident response agent | B/managed_agents/sre_incident_responder.ipynb | From an alert to a cause and a fix.
4.5 | Reduce hallucinations | P/test-and-evaluate/strengthen-guardrails/reduce-hallucinations | Fixes when retrieval was fine and the answer wasn't.
4.6 | Batch processing | P/build-with-claude/batch-processing | Half price for work that can wait.
4.6 | Cookbook: cost optimization | B/cost_optimization/cost_optimization.ipynb | The levers applied one by one.
4.7 | Migration guide | P/about-claude/models/migration-guide | What breaks between versions.
4.7 | Release notes | P/release-notes/overview | Check for changes the week you sit the exam.
5.1 | Automate actions with hooks | C/hooks-guide | Guardrails in code, with working examples.
5.1 | Cookbook: moderation filter | B/misc/building_moderation_filter.ipynb | Screen input before the main model.
5.2 | Choose a sandbox environment | C/sandbox-environments | Limit the damage when an injection works.
5.2 | Self-hosted sandbox security | P/managed-agents/self-hosted-sandboxes-security | What is yours to protect if you host it.
5.3 | Cookbook: agent security review | B/managed_agents/CMA_agent_security_review.ipynb | Finds actions outside what you meant to allow.
5.3 | Claude Code security | C/security | Which risks are handled and which are left to you.
5.4 | Cookbook: human in the loop | B/managed_agents/CMA_gate_human_in_the_loop.ipynb | A run that pauses for a decision and resumes.
5.4 | Webhooks | P/managed-agents/webhooks | Tell the approver without polling.
5.5 | Compliance API | P/manage-claude/compliance-api | The audit feed and who can read it.
5.5 | Cookbook: pin the inference region | B/managed_agents/CMA_pin_inference_geo.ipynb | Data residency set on the agent itself.
5.6 | Cookbook: classification | B/capabilities/classification/guide.ipynb | Scores by class, which is where a skew shows.
5.6 | Define success criteria and build evaluations | P/test-and-evaluate/develop-tests | Set a fairness measure before you test.
6.1 | Pricing | P/about-claude/pricing | The numbers behind any cost promise.
6.1 | Usage and Cost API | P/manage-claude/usage-cost-api | Check a forecast against real spend.
6.2 | Building effective agents | A/research/building-effective-agents | The trade-offs a decision record should name.
6.2 | Scaling Managed Agents | A/research/managed-agents | Design assumptions written down, then revisited.
6.3 | Cookbook: operate in production | B/managed_agents/CMA_operate_in_production.ipynb | What the next team has to run.
6.3 | Manage Claude Code costs | C/costs | Limits and tracking to hand over.
7.1 | Create a marketplace | C/plugins/create-marketplace | Share plugins across a team.
7.1 | Plugins for your organization | C/plugins/org | Require, allow or block them centrally.
7.2 | How the agent loop works | C/agent-sdk/agent-loop | Turns, results and limits in the SDK.
7.2 | Claude Code GitHub Actions | C/github-actions | A working CI setup.
7.3 | Code Review | C/code-review | Automated review before a person signs off.
7.3 | Best practices for Claude Code | C/best-practices | Give Claude a way to check its own work.

F1.1 | Handling stop reasons | P/build-with-claude/handling-stop-reasons
F1.1 | How the agent loop works | C/agent-sdk/agent-loop
F1.2 | Subagents in the SDK | C/agent-sdk/subagents
F1.3 | Parallel tool use | P/agents-and-tools/tool-use/parallel-tool-use
F1.3 | Create custom subagents | C/sub-agents
F1.4 | Cookbook: customer service agent | B/tool_use/customer_service_agent.ipynb
F1.5 | Hooks in the Agent SDK | C/agent-sdk/hooks
F1.6 | Cookbook: basic workflows | B/patterns/agents/basic_workflows.ipynb
F1.7 | Sessions in the SDK | C/agent-sdk/sessions
F2.1 | Define tools | P/agents-and-tools/tool-use/define-tools
F2.2 | MCP tools: error handling | M/specification/2026-07-28/server/tools
F2.3 | Cookbook: tool choice | B/tool_use/tool_choice.ipynb
F2.4 | Connect Claude Code to tools via MCP | C/mcp
F2.4 | MCP resources | M/specification/2026-07-28/server/resources
F2.5 | Common workflows | C/common-workflows
F3.1 | How Claude remembers your project | C/memory
F3.2 | Extend Claude with skills | C/skills
F3.3 | Claude Code in a large codebase | C/large-codebases
F3.4 | Choose a permission mode | C/permission-modes
F3.5 | Best practices for Claude Code | C/best-practices
F3.6 | Run Claude Code programmatically | C/headless
F3.6 | Claude Code GitHub Actions | C/github-actions
F4.1 | Prompting best practices | P/build-with-claude/prompt-engineering/claude-prompting-best-practices
F4.2 | Prompting best practices | P/build-with-claude/prompt-engineering/claude-prompting-best-practices
F4.3 | Structured outputs | P/build-with-claude/structured-outputs
F4.3 | Cookbook: extract structured JSON | B/tool_use/extracting_structured_json.ipynb
F4.4 | Cookbook: tool use with Pydantic | B/tool_use/tool_use_with_pydantic.ipynb
F4.5 | Batch processing | P/build-with-claude/batch-processing
F4.6 | Review locally with /code-review | C/code-review-local
F5.1 | Cookbook: session memory compaction | B/misc/session_memory_compaction.ipynb
F5.1 | Effective context engineering | A/research/effective-context-engineering-for-ai-agents
F5.2 | Cookbook: customer service agent | B/tool_use/customer_service_agent.ipynb
F5.3 | How we built our multi-agent research system | A/research/multi-agent-research-system
F5.4 | Effective harnesses for long-running agents | A/engineering/effective-harnesses-for-long-running-agents
F5.4 | Explore the context window | C/context-window
F5.5 | Define success criteria and build evaluations | P/test-and-evaluate/develop-tests
F5.6 | Citations | P/build-with-claude/citations

shape-augmented | Tool use with Claude | P/agents-and-tools/tool-use/overview | How one request offers tools and reads their results.
shape-augmented | Cookbook: retrieval augmented generation | B/capabilities/retrieval_augmented_generation/guide.ipynb | Build retrieval, then measure and improve it.
shape-augmented | Cookbook: context editing and memory | B/tool_use/memory_cookbook.ipynb | Keep facts between sessions and clear old results.
shape-chain | Chain complex prompts | P/build-with-claude/prompt-engineering/claude-prompting-best-practices#chain-complex-prompts | When separate calls still beat one call that thinks.
shape-chain | Common workflow patterns | R/common-workflow-patterns-for-ai-agents-and-when-to-use-them | Sequential, parallel and evaluator workflows, with when to avoid each.
shape-route | Ticket routing | P/about-claude/use-case-guides/ticket-routing | A full guide: categories, prompt, model choice and evaluation.
shape-route | Cookbook: classification | B/capabilities/classification/guide.ipynb | Raise a ticket classifier from 70% to over 95% accuracy.
shape-parallel | Parallel tool use | P/agents-and-tools/tool-use/parallel-tool-use | Several tool calls in one turn, and how to return the results.
shape-parallel | Common workflow patterns | R/common-workflow-patterns-for-ai-agents-and-when-to-use-them | When independent work is worth running at once, and when not.
shape-orchestrator | Multi-agent coordination patterns | R/multi-agent-coordination-patterns | Five ways to coordinate agents, including teams, a message bus and shared state.
shape-orchestrator | When to fold subagents into one loop | R/building-agents-when-to-fold-subagents-into-your-main-agent-loop | Signs that you need several agents, and signs that you don't.
shape-orchestrator | Cookbook: coordinate a specialist team | B/managed_agents/CMA_coordinate_specialist_team.ipynb | A coordinator and its specialists in Managed Agents.
shape-orchestrator | Prompt of a research lead | B/patterns/agents/prompts/research_lead_agent.md | How Anthropic tells a lead to plan and delegate.
shape-evaluator | Define outcomes | P/managed-agents/define-outcomes | Give an agent a rubric that a separate grader applies.
shape-evaluator | Cookbook: agents that verify their work | B/managed_agents/CMA_verify_with_outcome_grader.ipynb | The same loop with a grader that Managed Agents runs.
shape-agent | Build a tool-using agent | P/agents-and-tools/tool-use/build-a-tool-using-agent | From one tool call to a production loop, step by step.
shape-agent | How the agent loop works | C/agent-sdk/agent-loop | Turns, limits and results in the Agent SDK.
shape-agent | Cookbook: fix failing tests | B/managed_agents/CMA_iterate_fix_failing_tests.ipynb | The example above as a real agent you can run.
shape-agent | Harnesses for long-running agents | A/engineering/effective-harnesses-for-long-running-agents | Keep an agent on track across many sessions.
