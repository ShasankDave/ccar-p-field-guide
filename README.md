# CCAR-P field guide

Study notes and hands-on recipes for **Claude Certified Architect, Professional**, built on exam guide v1.1 (7 December 2026).

- **39 objectives** in seven domains. Each has an explanation in plain words with an example, cited facts, a decision rule, a best practice, an anti-pattern and a practice question.
- **39 recipes, each one a picture.** 15 move and 24 are blueprints. Behind each is a plain Python file that runs offline and checks its own result. [See them all](recipes/README.md).
- **Agent architectures.** Seven shapes in motion, from one model call to a team of agents, with how each works, when to use it, how it breaks and what it costs.
- **Architecture patterns.** Eighteen anti-patterns with their replacements, and an interactive machine.
- **A Foundations primer.** All 30 Foundations task statements, which the Professional exam assumes.
- **A 7-day plan.** Timed steps for each day, with a go or no-go before the exam.
- **Mock exams.** 60 original questions, split by exam weight and timed at the real pace, plus a Foundations check, an artifact clinic and 14 hard scenarios.
- **A lab.** Run and edit recipes in the page, drill, track progress, or use the skill from your terminal.

**Read it online: https://shasankdave.github.io/ccar-p-field-guide/** or open `docs/index.html` in a browser.

> This is an independent study guide. It isn't affiliated with or endorsed by Anthropic and contains no exam questions.

## Weights

| Domain | v1.0 | v1.1 |
|---|---|---|
| 1. Solution Design and Architecture | 17% | 18% |
| 2. Claude Models, Prompting, and Context Engineering | 13% | 13% |
| 3. Integration | 19% | 21% |
| 4. Evaluation, Testing, and Optimization | 16% | 17% |
| 5. Governance, Safety, and Risk Management | 14% | 16% |
| 6. Stakeholder Communication and Lifecycle Management | 14% | 7% |
| 7. Developer Productivity and Operational Enablement | 7% | 8% |

The v1.0 column comes from the community course, which still followed it on 18 December 2026. The exam guide doesn't number its objectives. The numbers here follow its order.

## Run the recipes

Python 3.9 or later, no packages.

```bash
python recipes/r3_8_reliability.py   # one recipe
python recipes/run_all.py            # all of them
python recipes/run_all.py 3          # one domain
```

Recipes 2.3 and 5.2 can also send their request to Claude: `pip install anthropic`, set `ANTHROPIC_API_KEY` and add `--live`. That uses paid tokens.

## Publish your own copy

Fork the repository, open **Settings, Pages**, choose **Deploy from a branch**, then `main` and `/docs`.

## Three skills

| Skill | Job | Say, for example |
|---|---|---|
| [`ccar-p-learn`](skills/ccar-p-learn) | Study coach: explains an objective, runs its recipe, quizzes you and follows the 7-day plan | "Teach me 3.8" |
| [`ccar-p-tracker`](skills/ccar-p-tracker) | Progress tracker: shows and records progress, names the next objective, moves progress to and from the website | "How am I doing?" |
| [`ccar-p`](skills/ccar-p) | Architect: designs, reviews and troubleshoots systems built on Claude, and writes decision records | "Review this agent design" |

Install all three in Claude Code. Paste this in your terminal, then start Claude Code:

```bash
claude plugin marketplace add ShasankDave/ccar-p-field-guide
claude plugin install ccar-p@ccar-p-field-guide
```

One skill, or another coding agent: `npx skills add ShasankDave/ccar-p-field-guide --skill ccar-p-learn`, with the skill that you want. For the Claude app, download the [study coach](https://shasankdave.github.io/ccar-p-field-guide/ccar-p-learn.skill), the [tracker](https://shasankdave.github.io/ccar-p-field-guide/ccar-p-tracker.skill) or the [architect](https://shasankdave.github.io/ccar-p-field-guide/ccar-p.skill) and upload it as a skill. The app may not keep files between chats, so the coach gives you a save code to paste into the next one. The site [explains all three](https://shasankdave.github.io/ccar-p-field-guide/#skills).

The coach and the tracker share one file, `~/.ccar-p/progress.json`. Their scripts and those of the architect also work on their own:

```bash
python skills/ccar-p-tracker/scripts/tracker.py next
python skills/ccar-p/scripts/calc.py task-cost --option "A=0.06,0.94" --option "B=0.15,0.98" --failure-cost 4
python skills/ccar-p/scripts/adr.py new "Run the assistant as our own loop" --dir docs/adr
```

The references, the recipes inside the coach and `tracker.py` are built by `python build.py`. Edit `content/`, `recipes/` and `skills/ccar-p-learn/scripts/learn.py` instead.

## Change something

| To change | Edit | Then run |
|---|---|---|
| Notes or questions | `content/d1.md` to `d7.md`, `patterns.md`, `foundations.md`, `reading.md` | `python build.py` |
| Mock questions or the 7-day plan | `content/questions.json`, `content/week.json` | `python build.py` |
| A source | `content/sources.json` | `python build.py` |
| A recipe | `recipes/` | `python build.py` (it runs them all) |
| A figure | `figures/src/build.mjs` | `node figures/src/build.mjs && python build.py` |
| A recipe's picture | `figures/src/recipes.mjs` | `node figures/src/recipes.mjs && python build.py` |
| An agent architecture | `content/architectures.md`, `figures/src/architectures.mjs` | `node figures/src/architectures.mjs && python build.py` |
| The machine | `figures/machine/` | `node figures/machine/build.mjs` |
| Look or behavior | `site/` | `python build.py` |

Every bullet in the notes must end with a source mark such as `[cache]`. `build.py` needs Python 3.13, because the code coloring differs between versions. The tests enforce the source marks: `python -m unittest discover tests`.

## Where the facts come from

Only Anthropic and Model Context Protocol material, listed in `content/sources.json`. Explanations, decision rules, questions, recipes and example figures are original study material. Prices, limits and beta features were read in December 2026 and will change.

## Credits

The figures follow the `blueprint-figure`, `motion-figure` and `isometric-explainer` skills, and the study coach adapts `claude-certification`, all from [AI Engineering from Scratch](https://github.com/rohitg00/ai-engineering-from-scratch) (MIT). See `NOTICE.md`.
