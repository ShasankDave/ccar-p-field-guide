title: Fine-tuning and post-training
nav: Tuning
pick: LoRA, rank 16, + replay
question: When is it worth changing the model itself?
stance: Last, and for behaviour more than facts. Tune when prompts have stopped helping, your evals can prove it and the volume pays for the upkeep.
finding: Full tuning learned the new task to {{tuning|Full tuning|new}}% but dropped the old one from {{tuning|No training|old}}% to {{tuning|Full tuning|old}}%. Mixing in old examples kept {{tuning|Full tuning + replay|old}}% at the same new score. A rank-16 LoRA with the same mix came close with fewer trained weights.
kind: Measured on a toy
method: A 7,210-weight network learns handwritten digits, then gets 120 examples of the same digits turned on their side. Averages over 8 runs. "Replay" mixes in 120 of the original examples.
limits: It shows the shape of the trade-off: learning, forgetting, and the effect of replay. The numbers say nothing about a language model. Run your own before and after.
portable: This is where you're most tied to a supplier. OpenAI says it's winding down its fine-tuning platform. [oaiopt] Keep the dataset, the recipe and the eval as your assets, and prefer weights that you can take with you.

### Start with
- Examples | 500 clean ones | the score still climbs when you add more
- LoRA rank | try 8, 16 and 32 | the largest wins clearly: try full tuning
- General examples in the mix | half | old skills hold: less
- Allowed loss on old tasks | 2 points | never, for safety tests

### Prompt, retrieve or tune?
Choose: Prompt first, retrieve for facts, tune for behaviour. Retrieval beat tuning for adding new facts in one broad comparison. [inject]
Switch: Tune for a fixed format or tone, a narrow task at high volume, or to move a large model's skill into a small one.
Avoid: Tuning to teach the price list. It will be wrong next month, and new facts can harm what the model knew. [pack]
Evidence: The best prompt's score, next to the tuned model's score on the same cases.

### Which method?
Choose: Supervised tuning when you can show the right answer. [trl]
Switch: Preference tuning (DPO) when people can pick the better of two. Reinforcement (GRPO, RFT) when code can score the result and the task needs reasoning. [oaidpo] [grpo]
Avoid: Reinforcement with a reward that can be gamed. The model will find the gap.
Evidence: Where the examples came from, the licence, and what was removed.

### Full weights or an adapter?
Choose: A LoRA adapter. It's cheaper to train, small to store and easy to switch off. [peft]
Switch: Go to full tuning when a higher rank stops helping and you can afford to host a separate model.
Avoid: Picking the rank by habit. Try three, and plot them as above.
Evidence: Base model version, adapter hash, settings and data version.

### How do you ship a tuned model?
Choose: The same gate as any release, plus a regression set for everything it used to do well. Keep the base model ready to switch back to.
Switch: Retrain when the base model is retired, the data drifts or a newer base wins without tuning.
Avoid: Testing only the new skill. Forgetting doesn't show up there.
Evidence: Scores for old and new tasks, safety tests included, for each version.

### Practices
- Clean 500 examples by hand. | Scrape 50,000 and hope.
- Mix in general examples to limit forgetting. | Train on the narrow task alone.
- Budget for retraining before you start. | Count only the first training run.
sources: oaiopt oaidpo trl peft grpo inject pack
