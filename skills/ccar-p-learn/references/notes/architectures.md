# Agent architectures

## Augmented LLM

One model with retrieval, tools and memory. It is the building block of every other shape. [agents]

**How it works.** A bare model knows only its training and what you put in the prompt. This shape gives it three extras. Retrieval finds text that it has never seen. Tools let it look something up or change something. Memory keeps facts for later. The model chooses when to use each one, writes its own search queries, and then answers. [agents] For your own tools, the model only asks. Your code runs the tool, and the result goes back into the conversation. Anthropic runs a few tools for you, such as web search. [tools]

**Example.** Answer a policy question with the right clause cited.

**Use it when.** One well-equipped call is enough. Often it is, with retrieval and a few examples in the prompt. [agents]

**Choose another when.** One call has to do several different jobs, and tests show that it drops some of them.

**How it breaks.** The right passage was never retrieved, or a vague tool description led to the wrong call. Fix the interface first, because the model only knows what it says. [agents]

**Who decides the path.** Your code

**What you pay.** One answer, plus a call for each tool round

**Go deeper.**
- Tool use with Claude: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview. How one request offers tools and reads their results.
- Cookbook: retrieval augmented generation: https://github.com/anthropics/claude-cookbooks/blob/main/capabilities/retrieval_augmented_generation/guide.ipynb. Build retrieval, then measure and improve it.
- Cookbook: context editing and memory: https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/memory_cookbook.ipynb. Keep facts between sessions and clear old results.

## Prompt chaining

A fixed order of calls. Each one works on the result of the one before, and code can check the result in between. [agents]

**How it works.** You split the job into steps and give each step its own call with a short prompt. The output of one call is the input of the next. Between two calls, ordinary code can look at the result and decide whether to go on. That check is called a gate. [agents] The order is written in your code, so every run takes the same route and you can log each step.

**Example.** Pull numbers out of a report, convert, sort and format them as a table. [workflows]

**Use it when.** The task always splits into the same steps. You pay with latency and get accuracy back. [agents]

**Choose another when.** The steps depend on the input, or the steps don't need each other.

**How it breaks.** An early mistake travels to the end and looks well formatted there. Put a gate in code after the step that fails most.

**Who decides the path.** Your code

**What you pay.** One call for each step, one after another

**Go deeper.**
- Chain complex prompts: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#chain-complex-prompts. When separate calls still beat one call that thinks.
- Common workflow patterns: https://claude.com/resources/articles/common-workflow-patterns-for-ai-agents-and-when-to-use-them. Sequential, parallel and evaluator workflows, with when to avoid each.

## Routing

One call, or a plain classifier, labels the input and sends it to a prompt or model made for that kind. [agents]

**How it works.** The first call doesn't answer anything. It only decides what kind of input this is and returns one label. Your code reads the label and sends the input to the prompt, tools or model for that kind. The classifier can be a model or a traditional one. [agents]

**Example.** Support tickets go to billing, technical, account or product. [workflows]

**Use it when.** The categories are distinct and you can classify them accurately. It also lets easy questions go to a smaller model. [agents]

**Choose another when.** Most inputs belong to two categories at once.

**How it breaks.** A wrong label means a confident answer from the wrong specialist. Measure the classifier on its own, and add a route for "unsure".

**Who decides the path.** Your code

**What you pay.** Two calls, and the first can be small

**Go deeper.**
- Ticket routing: https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing. A full guide: categories, prompt, model choice and evaluation.
- Cookbook: classification: https://github.com/anthropics/claude-cookbooks/blob/main/capabilities/classification/guide.ipynb. Raise a ticket classifier from 70% to over 95% accuracy.

## Parallelization

Several calls at the same time, then code combines them. Sectioning gives each call a different part. Voting gives them all the same question. [agents]

**How it works.** Your code starts several calls together and waits for all of them. In sectioning, the work is cut into parts and each call gets one part. In voting, every call gets the same task, and code counts the answers against a threshold that you set. [agents] The calls can't see each other, so each one needs everything it must know in its own prompt.

**Example.** Four stakeholder analyses at once, or three reviews of one code change. [workflows] [agents]

**Use it when.** Speed matters and the parts are independent, or several opinions make the answer safer. [agents]

**Choose another when.** One part needs the result of another. Then it is a chain.

**How it breaks.** The parts use different definitions, so the joined result contradicts itself. For voting, the threshold trades missed cases against false alarms. [agents]

**Who decides the path.** Your code

**What you pay.** All calls are paid for, and you wait only for the slowest

**Go deeper.**
- Parallel tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use. Several tool calls in one turn, and how to return the results.
- Common workflow patterns: https://claude.com/resources/articles/common-workflow-patterns-for-ai-agents-and-when-to-use-them. When independent work is worth running at once, and when not.

## Orchestrator and workers

A lead breaks the task down at run time, gives the parts to workers and combines what they return. With agents as workers, this is a multi-agent system. [agents] [multi]

**How it works.** It looks like parallelization, with one difference: nobody lists the parts beforehand. A lead model reads the request, decides what has to be done and writes a task for each worker. [agents] Each worker starts with an empty context and knows only what the lead wrote. [found] It does its work and returns a result. The lead reads the results, asks for more if something is missing, and writes the final answer. [multi]

**Example.** Research across many sources, or a change that touches files nobody can list in advance. [agents]

**Use it when.** You can't predict the subtasks, they are independent, and the result is worth the price. [agents] [multi]

**Choose another when.** You can list the subtasks beforehand. Parallelization is simpler. [orchestrators]

**How it breaks.** Vague delegation causes double work and gaps. The lead starts 50 workers for a simple question, or waits for one slow worker. Give each worker an objective, an output format, tools and a boundary. [multi]

**Who decides the path.** The lead model, within your structure

**What you pay.** About 15 times the tokens of a chat as a multi-agent system

**Go deeper.**
- Multi-agent coordination patterns: https://claude.com/resources/articles/multi-agent-coordination-patterns. Five ways to coordinate agents, including teams, a message bus and shared state.
- When to fold subagents into one loop: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop. Signs that you need several agents, and signs that you don't.
- Cookbook: coordinate a specialist team: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_coordinate_specialist_team.ipynb. A coordinator and its specialists in Managed Agents.
- Prompt of a research lead: https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/prompts/research_lead_agent.md. How Anthropic tells a lead to plan and delegate.

## Evaluator and optimizer

One call writes, another judges it against criteria, and the feedback goes back until it passes. [agents]

**How it works.** Two roles share the work. The generator writes a draft. The evaluator compares it with the criteria and returns a verdict with reasons. If the verdict isn't a pass, your code sends the reasons back, and the generator tries again with its earlier attempts in view. [evaluators]

**Example.** Code that must meet a speed requirement, or a literary translation. [evaluators] [agents]

**Use it when.** You can state the criteria, and feedback measurably improves the result. [agents]

**Choose another when.** The first draft already passes, or nobody can say what "better" means.

**How it breaks.** It loops forever on taste, or the judge approves its own style. Limit the rounds and compare the judge with human labels.

**Who decides the path.** Your code

**What you pay.** Two calls for each round

**Go deeper.**
- Define outcomes: https://platform.claude.com/docs/en/managed-agents/define-outcomes. Give an agent a rubric that a separate grader applies.
- Cookbook: agents that verify their work: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_verify_with_outcome_grader.ipynb. The same loop with a grader that Managed Agents runs.

## Autonomous agent

The model directs its own steps. It calls a tool, reads the real result, decides what comes next, and stops when the goal is met. [agents]

**How it works.** You give a goal and a set of tools, but no steps. The model picks an action, your code carries it out, and the result goes back to the model, which picks the next action. In the API you see this as `stop_reason`: `tool_use` means run the tool and continue, and `end_turn` means the model is finished. [found] Your code still decides which tools exist, what needs approval and when the loop must stop.

**Example.** Fix a failing test: look, edit, run, look again. [agents]

**Use it when.** Nobody can predict the number of steps, you can check progress against real results, and you trust the model's decisions in that environment. [agents]

**Choose another when.** The steps are known, the process needs a fixed audit trail, or an error can't be undone.

**How it breaks.** Small errors compound over many steps, and cost grows with each turn. Test in a sandbox, set a limit on turns, and ask a person before anything irreversible. [agents]

**Who decides the path.** The model

**What you pay.** About 4 times the tokens of a chat, and open-ended

**Go deeper.**
- Build a tool-using agent: https://platform.claude.com/docs/en/agents-and-tools/tool-use/build-a-tool-using-agent. From one tool call to a production loop, step by step.
- How the agent loop works: https://code.claude.com/docs/en/agent-sdk/agent-loop. Turns, limits and results in the Agent SDK.
- Cookbook: fix failing tests: https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_iterate_fix_failing_tests.ipynb. The example above as a real agent you can run.
- Harnesses for long-running agents: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents. Keep an agent on track across many sessions.

## Sources

Marks such as [agents] point to these pages. Explanations, decision rules and examples are original study material.

- [agents] Building effective agents: https://www.anthropic.com/research/building-effective-agents
- [tools] Tool use concepts: https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/tool-use-concepts.md
- [workflows] Cookbook: basic workflows: https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/basic_workflows.ipynb
- [multi] How we built our multi-agent research system: https://www.anthropic.com/research/multi-agent-research-system
- [found] CCAR-F Exam Guide v1.1: https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf
- [orchestrators] Cookbook: orchestrator and workers: https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/orchestrator_workers.ipynb
- [evaluators] Cookbook: evaluator and optimizer: https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/evaluator_optimizer.ipynb
