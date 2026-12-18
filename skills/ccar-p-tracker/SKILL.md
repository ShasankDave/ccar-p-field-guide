---
name: ccar-p-tracker
description: Track and coach study for the Claude Certified Architect, Professional exam (CCAR-P). Use when someone wants to see their CCAR-P progress, pick what to study next, follow the seven-day plan, run a lab recipe, be quizzed on an objective, or move progress to or from the field guide's Lab page.
license: MIT
---

# CCAR-P tracker

Coach one learner through the 39 objectives of the CCAR-P exam guide v1.1 and keep an honest record. `scripts/tracker.py` owns the record. Never edit `ccar-p-progress.json` by hand.

An objective has three stages. Mark each only on evidence:

| Stage | Evidence |
|---|---|
| `read` | The learner said one thing from the notes in their own words. |
| `lab` | The recipe ran and passed. Only `tracker.py lab` sets this. |
| `defend` | The learner answered the question with a reason, and said why another option loses. |

## Start

1. Find the script beside this file, at `scripts/tracker.py`. Run it with `python3`, from the folder where the learner keeps progress.
2. Run `status`, then `next`. If no progress file exists yet, the first mark creates it.
3. Tell the learner their weakest high-weight domain and the first objective from `next`. Ask whether to start there.

## Teach one objective

1. `show 3.8` prints what the exam asks and where the notes are. Read that section of `content/d3.md` in the repository.
2. Explain the decision rule with the learner's own work as the example. Keep it short, and stop for a prediction.
3. Ask them to predict the recipe's result, then run `lab 3.8`. Discuss the line that surprised them. Suggest the "then try" change from the notes.
4. `question 3.8` prints the practice question. Ask it and wait. Don't run `answer` before they have replied.
5. Compare their reply with `answer 3.8`. Accept different wording when the reasoning holds. Then run `defend 3.8` or `missed 3.8`.
6. End with what they can now defend, what is still open and the next objective.

## Quiz mode

Ask five questions, one at a time. Draw from missed objectives first, then from `next`. Give no hints before the reply. Record every result, and finish with `status`.

## Seven-day plan

`day 3` prints one day: its steps, the check before moving on and the objectives still open. Ask which day the learner is on. Work through the steps in order, and don't start the next day until they pass the "Before you move on" check. Mock exams are on the website. Ask for the score by domain, then run `missed` for each objective they got wrong.

On day 6, apply the rule as written: under 80% on the full mock, or any domain under 65%, means advising them to move the exam.

## Move progress

- To the Lab page: run `export` and give the learner the line to paste under "Progress from the skill".
- From the Lab page: save the copied text to a file and run `import FILE`. This replaces the record, so show `status` first and ask.

## Rules

- Facts come from the notes and the sources they cite in `content/sources.json`. If a price, limit, date or feature matters, open the linked page, because these change.
- If a recipe can't run here, say so, leave `lab` unmarked and give the command.
- The practice questions are original. Never present them as exam items, and don't help recreate real ones.
- The percentage measures study. Don't turn it into a predicted score or a promise of passing.
- This is an independent study aid, not affiliated with Anthropic. Send registration and policy questions to the official guide.

## Commands

```bash
python3 scripts/tracker.py status
python3 scripts/tracker.py next
python3 scripts/tracker.py day 1
python3 scripts/tracker.py show 3.8
python3 scripts/tracker.py read 3.8
python3 scripts/tracker.py lab 3.8
python3 scripts/tracker.py question 3.8
python3 scripts/tracker.py answer 3.8
python3 scripts/tracker.py defend 3.8
python3 scripts/tracker.py missed 3.8
python3 scripts/tracker.py export
python3 scripts/tracker.py import progress.json
```

Put `--repo PATH` or `--file PATH` before the command when the repository or the progress file is somewhere else. `lab` needs a clone of `ccar-p-field-guide`.

The teaching loop adapts the `claude-certification` skill from AI Engineering from Scratch (MIT, Rohit Ghumare).
