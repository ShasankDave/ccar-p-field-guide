# CCAR-P field guide

Study notes and hands-on recipes for **Claude Certified Architect, Professional**, built on exam guide v1.1 (7 December 2026).

- **39 objectives** in seven domains. Each has cited facts, a decision rule, a best practice, an anti-pattern and a practice question.
- **39 recipes.** Plain Python files that run offline, print a result and check it.
- **Architecture patterns.** Eighteen anti-patterns with their replacements, and an interactive machine.
- **A Foundations primer.** All 30 Foundations task statements, which the Professional exam assumes.
- **A 7-day plan.** Timed steps for each day, with a go or no-go before the exam.
- **Mock exams.** 60 original questions, split by exam weight and timed at the real pace, plus a Foundations check and an artifact clinic.
- **A lab.** Run and edit recipes in the page, drill, track progress, or use the skill from your terminal.

**Read it online: https://shasankdave.github.io/ccar-p-field-guide/** or open `docs/index.html` in a browser.

> This is an independent study guide. It isn't affiliated with or endorsed by Anthropic and contains no exam questions.

## AI architecture hub

A second site in `hub/`, for any model: https://shasankdave.github.io/ccar-p-field-guide/hub/

**The system designer** on the start page: pick one of four systems, switch seven parts of its architecture and see the monthly cost, failures and speed change. A chart shows every possible design (up to 8,640). The model is in `hub/site/engine.js`, with its assumptions at the top, and `tests/engine.test.mjs` checks it.

Ten areas: workflow or agent, evals, model choice, context, RAG, tool calls, MCP and Skills, security, production and tuning. Each has four or five decisions, a runnable blueprint in `hub/blueprints/`, starting values, an experiment with a Pareto chart and an example decision record. Unlike the exam notes, it also uses papers, standards and other vendors.

```
python hub/labs/run.py    # run the experiments (pip install numpy scikit-learn)
python hub/build.py       # write docs/hub/ and hub/adr/
```

Text pulls its numbers from `hub/labs/results.json`, so a changed experiment changes the page.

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

## Add the tracker skill

```bash
npx skills add ShasankDave/ccar-p-field-guide --skill ccar-p-tracker
```

Then ask Claude "what should I study next for CCAR-P?" The script also works without the skill: `python skills/ccar-p-tracker/scripts/tracker.py next`.

## Change something

| To change | Edit | Then run |
|---|---|---|
| Notes or questions | `content/d1.md` to `d7.md`, `patterns.md`, `foundations.md`, `reading.md` | `python build.py` |
| Mock questions or the 7-day plan | `content/questions.json`, `content/week.json` | `python build.py` |
| A source | `content/sources.json` | `python build.py` |
| A recipe | `recipes/` | `python build.py` (it runs them all) |
| A figure | `figures/src/build.mjs` | `node figures/src/build.mjs && python build.py` |
| The machine | `figures/machine/` | `node figures/machine/build.mjs` |
| Look or behavior | `site/` | `python build.py` |

Every bullet in the notes must end with a source mark such as `[cache]`. `build.py` needs Python 3.13, because the code coloring differs between versions. The tests enforce the source marks: `python -m unittest discover tests`.

## Where the facts come from

Only Anthropic and Model Context Protocol material, listed in `content/sources.json`. Decision rules, questions, recipes and example figures are original study material. Prices, limits and beta features were read in December 2026 and will change.

## Credits

The figures follow the `blueprint-figure`, `motion-figure` and `isometric-explainer` skills, and the tracker adapts `claude-certification`, all from [AI Engineering from Scratch](https://github.com/rohitg00/ai-engineering-from-scratch) (MIT). See `NOTICE.md`.
