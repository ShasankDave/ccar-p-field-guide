title: Workflow or agent
nav: Workflow or agent
pick: Workflow, checked agent for the rest
question: Who decides the next step: your code or the model?
stance: Let code decide wherever the path is known. Give the model the steps that can't be written down, and check what it does.
finding: A fixed workflow handled {{flow|Fixed workflow|right}}% of cases, because one in five doesn't fit the path. Sending only those to a checked agent got {{flow|Workflow, checked agent for the rest|right}}% right for {{flow|Workflow, checked agent for the rest|tokens}}k tokens. A checked agent for everything got {{flow|One agent, checked steps|right}}% for {{flow|One agent, checked steps|tokens}}k.
kind: Simulated
method: 100,000 cases with six steps, 20% of them unusual. A coded step goes right 99.5% of the time, an agent step 97.5% and a handoff between agents 97%. A check catches 80% of wrong steps. The router sorts 95% of cases correctly.
limits: These rates favour simple designs, and the work here is one chain of steps. Several agents do better when the work splits into independent parts, such as broad research, and that isn't tested here.
portable: The shape of the flow survives a model change. The share of steps that need checking doesn't, so measure the step success rate again for each model.

### Start with
- Steps before a person takes over | 12 | normal cases come near it
- Spend limit per task | 10 times the usual cost | good tasks hit it
- Failed tries of the same step | 2 | retries often work
- Share of cases for the agent | measure 200 real cases first | over a third: add a branch to the workflow

### Workflow or agent?
Choose: A workflow when you can draw the steps. Add a model call inside a step where it helps. [effagents]
Switch: Use an agent when the number or order of steps depends on what it finds, and mistakes can be caught and undone.
Avoid: An agent for a process that has a flowchart.
Evidence: The share of real cases that fit the standard path.

### One agent or several?
Choose: One, with good tools. Gains from several agents are often small on common benchmarks. [mast]
Switch: Split when parts are independent, need different permissions or would flood one context. Broad research is the best-known case. [multi]
Avoid: Copying your org chart. Each handoff is a place to lose information.
Evidence: The same test set run with one agent and with several, with cost.

### When does it stop?
Choose: At a result that code can check, with hard limits on steps, time and spend behind it.
Switch: Hand over to a person after two failed attempts at the same step.
Avoid: Letting the agent decide alone that it's finished.
Evidence: Why each run ended: done, limit, handover or error.

### Where does state live?
Choose: In your database, saved after every step, so that a crash resumes instead of restarting.
Switch: Keep it in the conversation only for short tasks with no side effects.
Avoid: A transcript as the only record of what was done.
Evidence: The state before and after each step that changes something.

### Practices
- Start with the workflow and count what falls out. | Start with the agent and add rules later.
- Give each agent a goal, an output format and a boundary. | Tell five agents to work together.
- Check the steps that are hard to undo. | Check every step the same way.
sources: effagents mast multi
