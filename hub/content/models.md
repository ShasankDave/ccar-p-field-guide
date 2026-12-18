title: Model choice and routing
nav: Model choice
pick: All three in turn, code check
question: Which model does which job, and what if it goes away?
stance: Pick by test, hide the name behind an alias and assume that you'll replace it within a year.
finding: With a code check, trying small, medium and large in turn got {{models|All three in turn, code check|right}}% right at a cost of {{models|All three in turn, code check|cost}}, against {{models|Always large|right}}% at {{models|Always large|cost}} for the large model alone. A router that guessed the difficulty got {{models|Router, cut at 0.4|right}}% for {{models|Router, cut at 0.4|cost}}. The medium model alone got {{models|Always medium|right}}% for {{models|Always medium|cost}}.
kind: Simulated
method: 200,000 tasks of varying difficulty and three made-up models that cost 1, 5 and 20 per task. The router's guess is rough. A code check judges an answer correctly 97% of the time and a small model as judge 80%.
limits: The price steps and skill gaps are invented, and they decide the result. If no code can check the answer, the cascade loses most of its edge. Put your own figures in `lab_models.py`.
portable: This area is the swap layer. Keep prompts, tool schemas and evals per model family, because a prompt tuned for one model is rarely the best for the next.

### Start with
- First model | the smallest that passes 70% of your cases | over 60% of tasks move up: start one size higher
- Check before moving up | code, then a model as judge | no code check exists: use one model
- Backup vendor | tested every quarter | data may not go there: queue instead
- Swap rehearsal | twice a year | a retirement date is announced

### How do you pick a model?
Choose: Run your own cases on three or four candidates. Take the cheapest that clears your bar.
Switch: Pay for a stronger model when one error costs more than a month of the price difference.
Avoid: Picking from a public ranking. It tests someone else's tasks.
Evidence: Scores, cost and speed for each candidate, with the date and exact version.

### One model, a router or a cascade?
Choose: One model until the bill or the speed hurts.
Switch: Use a cascade when code can check the answer. Use a router when it can't and you have enough labelled traffic to train and test it. [routellm] [routerbench]
Avoid: Quoting a paper's best saving in a business case. Those figures come from chosen benchmarks. [cascade]
Evidence: Quality for each route, and how often work moves up.

### What happens when it's down or declines?
Choose: A second provider that has passed the same evals, with its own prompt, behind the same alias.
Switch: Queue the work instead when it isn't urgent, or when the backup may not see the data.
Avoid: A fallback that nobody has tested since launch.
Evidence: The model that really answered each request, not the one you asked for.

### How do you survive a retirement?
Choose: Pin exact versions, keep a list of retirement dates and rehearse a swap twice a year. Vendors publish the dates. [dephist] [fndry]
Switch: Use a moving alias for low-risk internal tools.
Avoid: A model name written in 40 places. Put it in one file or at the gateway. [litedep]
Evidence: Model, version and retirement date for every system that uses it.

### API or your own weights?
Choose: An API while volume is uneven and the data may leave your network.
Switch: Host open weights for steady high volume, strict data rules or a model you've tuned.
Avoid: Comparing the token price with the price of a GPU. Count the people, the idle hours and the upgrades.
Evidence: Cost per successful task for both, at your real load.

### Practices
- Compare cost per successful task. | Compare the price per token.
- Change the model or the prompt, never both at once. | Upgrade everything in one release.
- Log the version that answered. | Log "latest".
sources: routellm routerbench cascade dephist fndry litedep
