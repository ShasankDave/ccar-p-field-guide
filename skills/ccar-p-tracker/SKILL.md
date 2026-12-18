---
name: ccar-p-tracker
description: Keeps the study record for the Claude Certified Architect, Professional exam (CCAR-P). Shows progress by domain, names the best objective to study next, shows the current day of the seven-day plan, stores the exam date, records what was read, run, defended or missed, and moves progress to or from the field guide website. Use it when someone asks "how am I doing", "what is left", "what should I do next", "I finished 3.8", "mark 2.5 as read", "my exam is on 15 January" or wants to import or export CCAR-P progress. For teaching, explaining or quizzing, use ccar-p-learn.
license: MIT
---

# CCAR-P tracker

Keep an honest record for one learner across the 39 objectives of the CCAR-P exam guide v1.1. Answer in a few lines. This skill doesn't teach: when the learner wants an explanation or a quiz, hand over to `ccar-p-learn`.

`scripts/tracker.py`, beside this file, owns the record. Run it by its full path with `python3`. Never edit the progress file by hand and never estimate a number yourself.

Progress is in `ccar-p-progress.json` in the current folder if that file exists, and otherwise in `~/.ccar-p/progress.json`. `ccar-p-learn` uses the same file, so both always agree. In the Claude app a new chat may start without that file. Then ask for a save code, and give a new one at the end.

## What to run

| The learner says | Run | Then |
|---|---|---|
| "How am I doing?" | `status` | Name the weakest domain with a high weight, what is missed and the days left |
| "What next?" | `next` | Give the first one and why it counts most |
| "Where am I in the plan?" | `day` | Give the steps left and the check before moving on |
| "I finished day 3" | `day 3 --done` | Ask the check "Before you move on" first |
| "My exam is on 15 January" | `exam 2027-01-15` | Say how many days are left and whether the plan fits |
| "I read 3.8" | `read 3.8` | Ask for one thing from it in their own words first |
| "I ran the recipe of 3.8" | `lab 3.8` | It runs the recipe and marks it only if it passes |
| "I can defend 3.8" | `defend 3.8` | Ask why one other option loses first |
| "I got 4.4 wrong" | `missed 4.4` | It comes back sooner in `next` |
| "Copy it to the website" | `export` | Paste the line in the Lab page under "Progress from the skill" |
| "Give me a save code" | `save` | Give the line in a code block, to paste into the next chat in the Claude app |
| "Here is my save code" | `resume CODE` | It replaces the record here with the one in the code |
| "Load it from the website" | `import FILE` | Show `status` first and ask, because it replaces the stages |

## Rules

- Mark a stage only on evidence. If the learner insists without it, say that the record is only useful when it is honest, and leave the stage open.
- The percentage measures study, weighted by domain. It isn't a predicted score or a promise of passing.
- `lab` needs the recipes from the `ccar-p-learn` skill beside this one, or a clone of the repository. If neither is there, say so and leave the stage open.
- This is an independent study aid, not affiliated with Anthropic.
