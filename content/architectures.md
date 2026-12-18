# Agent architectures

Seven shapes, from one model call to a team of agents. In the first, your code controls almost everything. In the last, the model chooses its own steps. Start at the top and move down only when the simpler shape fails a test that you can measure. [agents]

## terms
Model call | One request to the model and one reply. The model remembers nothing between calls, so each call must carry all that it needs. [cost]
Tool | An action the model can ask for, such as a search or a refund. Your code decides whether to run it. A few, such as web search, run at Anthropic. [tools]
Workflow | Model calls in an order that your code controls. [agents]
Agent | A model that chooses its own next step and its tools, in a loop. [agents]
Context window | Everything the model can read in one call: instructions, history and tool results. It is limited, and a full one works less well. [ctx]

## augmented | Augmented LLM
One model with retrieval, tools and memory. It is the building block of every other shape. [agents]
**How it works.** A bare model knows only its training and what you put in the prompt. This shape gives it three extras. Retrieval finds text that it has never seen. Tools let it look something up or change something. Memory keeps facts for later. The model chooses when to use each one, writes its own search queries, and then answers. [agents] For your own tools, the model only asks. Your code runs the tool, and the result goes back into the conversation. Anthropic runs a few tools for you, such as web search. [tools]
**Why it helps.** A wrong answer often means a missing fact, not weak reasoning. Give the same model the right passage and it may need nothing else. That is why you try this before adding more calls.
**In the picture.** The question reaches Claude. It fetches the policy text, calls a tool, reads memory, and answers once.
**Example.** Answer a policy question with the right clause cited.
**Use it when.** One well-equipped call is enough. Often it is, with retrieval and a few examples in the prompt. [agents]
**Choose another when.** One call has to do several different jobs, and tests show that it drops some of them.
**How it breaks.** The right passage was never retrieved, or a vague tool description led to the wrong call. Fix the interface first, because the model only knows what it says. [agents]
**Cost.** One answer, plus a call for each tool round
**Path.** code

## chain | Prompt chaining
A fixed order of calls. Each one works on the result of the one before, and code can check the result in between. [agents]
**How it works.** You split the job into steps and give each step its own call with a short prompt. The output of one call is the input of the next. Between two calls, ordinary code can look at the result and decide whether to go on. That check is called a gate. [agents] The order is written in your code, so every run takes the same route and you can log each step.
**Why it helps.** A prompt that asks for four things at once can easily miss one. One call with one job is easier to get right, to test and to repair. When the final table is wrong, you can see which step caused it.
**In the picture.** Code checks the extracted numbers before anything else uses them. If they are wrong, the run stops there instead of producing a neat table of wrong numbers.
**Example.** Pull numbers out of a report, convert, sort and format them as a table. [workflows]
**Use it when.** The task always splits into the same steps. You pay with latency and get accuracy back. [agents]
**Choose another when.** The steps depend on the input, or the steps don't need each other.
**How it breaks.** An early mistake travels to the end and looks well formatted there. Put a gate in code after the step that fails most.
**Cost.** One call for each step, one after another
**Path.** code

## route | Routing
One call, or a plain classifier, labels the input and sends it to a prompt or model made for that kind. [agents]
**How it works.** The first call doesn't answer anything. It only decides what kind of input this is and returns one label. Your code reads the label and sends the input to the prompt, tools or model for that kind. The classifier can be a model or a traditional one. [agents]
**Why it helps.** Different inputs want opposite things. A billing reply should explain charges, and a security reply should verify the person first. If one prompt carries both, improving it for one kind can make the other worse. Separate prompts remove that conflict. [agents]
**In the picture.** Three tickets pass the same classifier and leave on three different routes. No ticket needed the technical route, so nothing was spent on it.
**Example.** Support tickets go to billing, technical, account or product. [workflows]
**Use it when.** The categories are distinct and you can classify them accurately. It also lets easy questions go to a smaller model. [agents]
**Choose another when.** Most inputs belong to two categories at once.
**How it breaks.** A wrong label means a confident answer from the wrong specialist. Measure the classifier on its own, and add a route for "unsure".
**Cost.** Two calls, and the first can be small
**Path.** code

## parallel | Parallelization
Several calls at the same time, then code combines them. Sectioning gives each call a different part. Voting gives them all the same question. [agents]
**How it works.** Your code starts several calls together and waits for all of them. In sectioning, the work is cut into parts and each call gets one part. In voting, every call gets the same task, and code counts the answers against a threshold that you set. [agents] The calls can't see each other, so each one needs everything it must know in its own prompt.
**Why it helps.** Sectioning saves time, and each call can give one concern its full attention. Voting gains certainty: one review can miss a flaw that another one catches. [agents]
**In the picture.** Top: four groups are analysed at once and code joins the results. Bottom: two of three reviews say unsafe, which reaches the threshold, so the change is flagged.
**Example.** Four stakeholder analyses at once, or three reviews of one code change. [workflows] [agents]
**Use it when.** Speed matters and the parts are independent, or several opinions make the answer safer. [agents]
**Choose another when.** One part needs the result of another. Then it is a chain.
**How it breaks.** The parts use different definitions, so the joined result contradicts itself. For voting, the threshold trades missed cases against false alarms. [agents]
**Cost.** All calls are paid for, and you wait only for the slowest
**Path.** code

## orchestrator | Orchestrator and workers
A lead breaks the task down at run time, gives the parts to workers and combines what they return. With agents as workers, this is a multi-agent system. [agents] [multi]
**How it works.** It looks like parallelization, with one difference: nobody lists the parts beforehand. A lead model reads the request, decides what has to be done and writes a task for each worker. [agents] Each worker starts with an empty context and knows only what the lead wrote. [found] It does its work and returns a result. The lead reads the results, asks for more if something is missing, and writes the final answer. [multi]
**Why it helps.** The number of workers follows the question, so an easy request stays cheap. Each worker also has its own context window, so together they can read far more than one model could hold. [multi]
**In the picture.** A simple fact gets one worker. A comparison gets three, because the lead saw three options in the request.
**Example.** Research across many sources, or a change that touches files nobody can list in advance. [agents]
**Use it when.** You can't predict the subtasks, they are independent, and the result is worth the price. [agents] [multi]
**Choose another when.** You can list the subtasks beforehand. Parallelization is simpler. [orchestrators]
**How it breaks.** Vague delegation causes double work and gaps. The lead starts 50 workers for a simple question, or waits for one slow worker. Give each worker an objective, an output format, tools and a boundary. [multi]
**Cost.** About 15 times the tokens of a chat as a multi-agent system
**Path.** lead

## evaluator | Evaluator and optimizer
One call writes, another judges it against criteria, and the feedback goes back until it passes. [agents]
**How it works.** Two roles share the work. The generator writes a draft. The evaluator compares it with the criteria and returns a verdict with reasons. If the verdict isn't a pass, your code sends the reasons back, and the generator tries again with its earlier attempts in view. [evaluators]
**Why it helps.** It copies how a writer works with an editor. [agents] A separate judge has one question to answer and no draft of its own to defend. The reasons matter more than the verdict, because they tell the generator what to change.
**In the picture.** Round 1 is correct but too slow, and the feedback says why. Round 2 fixes exactly that and passes.
**Example.** Code that must meet a speed requirement, or a literary translation. [evaluators] [agents]
**Use it when.** You can state the criteria, and feedback measurably improves the result. [agents]
**Choose another when.** The first draft already passes, or nobody can say what "better" means.
**How it breaks.** It loops forever on taste, or the judge approves its own style. Limit the rounds and compare the judge with human labels.
**Cost.** Two calls for each round
**Path.** code

## agent | Autonomous agent
The model directs its own steps. It calls a tool, reads the real result, decides what comes next, and stops when the goal is met. [agents]
**How it works.** You give a goal and a set of tools, but no steps. The model picks an action, your code carries it out, and the result goes back to the model, which picks the next action. In the API you see this as `stop_reason`: `tool_use` means run the tool and continue, and `end_turn` means the model is finished. [found] Your code still decides which tools exist, what needs approval and when the loop must stop.
**Why it helps.** Some work can't be planned, because each finding changes the next step. The agent can react to what it sees. The real results keep it honest: a failing test is a fact, whatever the model believed about its fix. [agents]
**In the picture.** The model runs the tests, sees a failure, reads the file, edits it and runs the tests again. It stops because they pass, not because a script ended.
**Example.** Fix a failing test: look, edit, run, look again. [agents]
**Use it when.** Nobody can predict the number of steps, you can check progress against real results, and you trust the model's decisions in that environment. [agents]
**Choose another when.** The steps are known, the process needs a fixed audit trail, or an error can't be undone.
**How it breaks.** Small errors compound over many steps, and cost grows with each turn. Test in a sandbox, set a limit on turns, and ask a person before anything irreversible. [agents]
**Cost.** About 4 times the tokens of a chat, and open-ended
**Path.** model

## quiz
Every invoice is read, checked against the purchase order and posted. The steps never change. | chain | The order is fixed, and code can check each step. An agent would add cost and freedom that nobody needs.
A help desk gets password resets, refunds and bug reports, and each needs different instructions. | route | The categories are distinct. One prompt for all three makes each of them worse.
Write a market report. Which sources and questions matter becomes clear only after the first searches. | orchestrator | The subtasks can't be listed in advance, and they can run independently.
Check a contract against 12 separate policies. No policy depends on another. | parallel | The parts are known and independent, so you can section them. A lead that plans at run time adds nothing here.
Find out why a service slows down every Tuesday, using logs, metrics and deployments. | agent | Each finding decides the next step, and looking at logs can't break anything.
Translate a poem. A second reader can name exactly what was lost in each draft. | evaluator | The criteria can be stated, and feedback improves the next draft.
Staff ask questions about the travel policy and need the clause number. | augmented | One call with retrieval is enough. Anything more is cost without benefit.
A step in a fixed process is sometimes too hard for the small model. | route | Classify the difficulty first and send the hard cases to a larger model.
