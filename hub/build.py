#!/usr/bin/env python3
"""Build docs/hub/index.html and hub/adr/*.md from hub/content and hub/labs/results.json.

    python hub/labs/run.py      run the experiments again (needs numpy and scikit-learn)
    python hub/build.py         write the page (standard library only)
    python hub/build.py --check fail when the committed page is out of date

Write {{lab|option|metric}} in any text to insert a number from the experiments.
"""
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
ORDER = ["flow", "evals", "models", "context", "rag", "tools", "mcp", "security", "ops", "tuning"]
RESULTS = json.loads((HERE / "labs/results.json").read_text())
SOURCES = json.loads((HERE / "content/sources.json").read_text())
LESSONS = json.loads((HERE / "content/lessons.json").read_text())


def fmt(v):
    return f"{v:,.0f}" if abs(v) >= 1000 or v == int(v) else f"{v:g}"


def fill(text):
    def number(m):
        lab, name, key = m[1].split("|")
        return fmt(next(o for o in RESULTS[lab]["options"] if o["name"] == name)["m"][key])
    return re.sub(r"\{\{(.+?)\}\}", number, text)


def link(key):
    title, url, _ = SOURCES[key]
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(title)}</a>'


def inline(text):
    text = html.escape(fill(text), quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r" ?\[([a-z0-9]+)\]", lambda m: f'<sup><a href="{html.escape(SOURCES[m[1]][1])}" target="_blank" rel="noopener" title="{html.escape(SOURCES[m[1]][0])}" aria-label="Source: {html.escape(SOURCES[m[1]][0])}">{list(SOURCES).index(m[1]) + 1}</a></sup>', text)


def parse(key):
    text = (HERE / f"content/{key}.md").read_text()
    head, *blocks = re.split(r"^### ", text, flags=re.M)
    area = {"id": key, **dict(re.findall(r"^(\w+): (.+)$", head, re.M)), "decisions": [], "practices": []}
    area["sources"] = re.search(r"^sources: (.+)$", text, re.M)[1].split()
    for b in blocks:
        title, _, body = b.partition("\n")
        if title == "Start with":
            area["start"] = re.findall(r"^- (.+?) \| (.+?) \| (.+)$", body, re.M)
        elif title == "Practices":
            area["practices"] = re.findall(r"^- (.+?) \| (.+)$", body, re.M)
        else:
            area["decisions"].append({"title": title, **dict(re.findall(r"^(Choose|Switch|Avoid|Evidence): (.+)$", body, re.M))})
    return area


def table(r):
    ms = r["metrics"]
    rows = "".join(f'<tr{" class=front" if o["front"] else ""}><td>{html.escape(o["name"])}</td>{"".join(f"<td>{fmt(o['m'][k])}</td>" for k in ms)}<td>{"Yes" if o["front"] else ""}</td></tr>' for o in r["options"])
    return f'<div class="scroll"><table class="num"><thead><tr><th>Option</th>{"".join(f"<th>{html.escape(m[0])}</th>" for m in ms.values())}<th>On the frontier</th></tr></thead><tbody>{rows}</tbody></table></div>'


def explorer(a):
    r = RESULTS[a["id"]]
    ms = list(r["metrics"].items())
    sliders = "".join(f'<label class="lim"><span>{html.escape(m[0])}</span><input type="range" min="0" max="100" step="1" value="{0 if m[1] == "high" else 100}" data-m="{k}"><output></output></label>' for k, m in ms)
    chips = "".join(f'<button type="button" aria-pressed="false" data-group="{html.escape(g)}">{html.escape(g)}</button>' for g in dict.fromkeys(o["group"] for o in r["options"]))
    return f"""<div class="lab" data-lab="{a['id']}"><h2>The experiment behind it</h2>
<p class="finding">{inline(a['finding'])}</p>
<div class="pick"><div class="chart"><svg role="group" aria-label="{html.escape(ms[1][1][0])} against {html.escape(ms[0][1][0])}. The same figures are in the table below."></svg></div>
<div class="side"><h3>Your limits</h3>{sliders}<label class="tick"><input type="checkbox" data-third> Count "{html.escape(ms[2][1][0].split(", ")[0].lower())}" as a third goal</label>
<p class="count" role="status"></p><div class="chosen"></div></div></div>
<div class="chips" role="group" aria-label="Highlight a family">{chips}</div>
<details><summary>All {len(r['options'])} options as a table</summary>{table(r)}</details>
<details><summary>How this was run, and what it doesn't show</summary><p><b>{html.escape(a['kind'])}.</b> {inline(a['method'])}</p><p><b>Limits.</b> {inline(a['limits'])}</p><p>Code: <a href="https://github.com/ShasankDave/ccar-p-field-guide/blob/main/hub/labs/lab_{a['id']}.py" target="_blank" rel="noopener">lab_{a['id']}.py</a></p></details></div>"""


BREAK_EVEN = """<div class="lab even" id="even"><h2>When does a tuned model pay off?</h2><p>Put in your own figures. The ones shown are placeholders, not prices.</p>
<div class="fields"><label>Requests a month<input type="number" min="0" id="e-n" value="500000"></label><label>Large model, € per 1,000<input type="number" min="0" step="0.1" id="e-big" value="12"></label><label>Tuned model, € per 1,000<input type="number" min="0" step="0.1" id="e-small" value="2"></label><label>To build it, €<input type="number" min="0" id="e-fix" value="20000"></label><label>Hosting and upkeep, € a month<input type="number" min="0" id="e-run" value="2500"></label></div><p class="verdict" id="e-out" role="status"></p></div>"""


BLUEPRINT = {"flow": "Refunds: a workflow with an agent for the odd cases", "evals": "The release gate", "models": "Small first, large when a check fails",
             "context": "Pinned facts and history cut in batches", "rag": "Search that respects rights and can say no", "tools": "A payment that can't go out twice",
             "mcp": "Skills that open on request, and only if reviewed", "security": "A reader with no tools, a payer that never reads", "ops": "A canary that switches itself back", "tuning": "The ship-or-stop check for a tuned model"}
EFFECT = {"flow": "flow", "models": "model", "context": "context", "rag": "retrieval", "tools": "actions", "security": "guard", "ops": "release"}


def blueprint(a):
    code = (HERE / f"blueprints/{a['id']}.py").read_text()
    shown = code.split("\nassert ")[0]
    cut = re.search(r"\n\n(?=(?:# |log = |old = |def fake|s = Session|def overlap|class Api|SKILLS\[|suppliers = |routes = |money = ))", shown)
    shown = shown[:cut.start()] if cut else shown
    rows = "".join(f"<tr><td>{inline(x)}</td><td>{inline(y)}</td><td>{inline(z)}</td></tr>" for x, y, z in a["start"])
    effect = f'<h2>What the choice does to a whole system</h2><p class="read">Everything else stays at the cheapest design for that system, with Claude prices. The marked row costs least all-in.</p><div class="effect" data-effect="{EFFECT[a["id"]]}"></div>' if a["id"] in EFFECT else ""
    return f"""{effect}<div class="blue"><h2>Build it: {BLUEPRINT[a["id"]][0].lower() + BLUEPRINT[a["id"]][1:]}</h2><div class="bp"><div class="codebox"><button type="button" data-code>Copy</button><pre tabindex="0"><code>{html.escape(shown.rstrip(), quote=False)}</code></pre></div>
<div><h3>Start with these values</h3><div class="scroll"><table class="do start"><thead><tr><th>Setting</th><th>Value</th><th>Change it when</th></tr></thead><tbody>{rows}</tbody></table></div><p class="cap">Our starting points, not standards. The full file has its own tests: <a href="https://github.com/ShasankDave/ccar-p-field-guide/blob/main/hub/blueprints/{a['id']}.py" target="_blank" rel="noopener">{a['id']}.py</a></p></div></div></div>"""


def designer():
    def zone(key, name, options):
        opts = "".join(f'<option value="{k}">{html.escape(t)}</option>' for k, t in options)
        return f'<div class="zone z-{key}" data-zone="{key}"><label><span>{name}</span><select>{opts}</select></label><div class="nodes"></div><p class="say"></p><p class="flag"></p></div>'
    js = (HERE / "site/engine.js").read_text()
    block = js[js.index("const DECISIONS = {"):js.index("/* recall and tokens")]
    zones = {k: zone(k, n, re.findall(r"(\w+): '([^']+)'", o)) for k, n, o in re.findall(r"^    (\w+): \{ name: '([^']+)', area: '\w+', options: \{ (.+?) \} \}", block, re.M)}
    assert len(zones) == 7
    systems = re.findall(r"^    (\w+): \{ name: '([^']+)', about:", js, re.M)
    field = lambda key, label, pct="", top="": f'<label>{label}<input type="number" min="0" {top and f"max={top}"} step="any" data-in="{key}"{" data-pct=1" if pct else ""}></label>'
    axes = lambda sel: "".join(f'<option value="{k}"{" selected" if k == sel else ""}>{t}</option>' for k, t in [("bill", "Model bill"), ("total", "All-in cost"), ("right", "Tasks done right"), ("harm", "Harmful actions"), ("wait", "Seconds per reply")])
    own = "".join(f'<tr><td>{n}</td>' + "".join(f'<td><input type="number" min="0" step="any" data-own="{t}.{i}" value="{v}" aria-label="{n} model, {w}"></td>' for i, (v, w) in enumerate(zip(vals, ("input", "cached input", "output")))) + "</tr>" for t, n, vals in (("s", "Small", (.1, .01, .5)), ("m", "Medium", (1, .1, 5)), ("l", "Large", (3, .3, 15))))
    prices = "".join(f"<tr><td>{n}</td>" + "".join(f"<td>{m}: ${i} in, ${c} cached, ${o} out</td>" for m, i, c, o in ms) + "</tr>" for n, ms in (
        ("Claude", (("Haiku 5.5", "0.10", "0.01", "0.50"), ("Sonnet 5.5", "2", "0.10", "10"), ("Opus 5.5", "4", "0.20", "20"))),
        ("GPT", (("GPT-6 Luna", "0.10", "0.01", "0.50"), ("GPT-6.1 Terra", "1", "0.05", "5"), ("GPT-6.1 Sol", "2", "0.10", "10"))),
        ("Gemini", (("3.1 Flash-Lite", "0.25", "0.025", "1.50"), ("3.8 Flash", "1.50", "0.15", "7.50"), ("3.1 Pro", "2", "0.20", "12")))))
    return f"""<div id="designer"><div class="d-top"><div class="seg" role="group" aria-label="System">{"".join(f'<button type="button" data-sys="{k}" aria-pressed="false">{n}</button>' for k, n in systems)}</div>
<div class="seg small" role="group" aria-label="Prices">{"".join(f'<button type="button" data-vendor="{k}" aria-pressed="false">{n}</button>' for k, n in (("claude", "Claude"), ("openai", "GPT"), ("google", "Gemini"), ("own", "My prices")))}</div></div>
<p class="d-about"></p><dl class="d-nums"></dl><p class="d-live" role="status"></p>
<div class="board"><svg class="wires" aria-hidden="true"><defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z"/></marker></defs></svg>
{zones["release"]}{zones["model"]}<div class="end" data-end="source"><b></b><span></span></div>{zones["guard"]}{zones["flow"]}{zones["actions"]}<div class="end" data-end="system"><b></b><span></span></div>{zones["context"]}{zones["retrieval"]}</div>
<p class="key"><span class="n code">Code</span> decides by rule. <span class="n ai">Model</span> decides by judgement. <span class="n">Other</span> is data, people or plumbing.</p>
<p class="btns"><button type="button" class="go" data-do="best">Find the cheapest design</button><button type="button" data-do="adr">Write the decision record</button><button type="button" data-do="link">Copy a link</button><button type="button" data-do="reset">Start again</button><span class="d-none"></span></p>
<div class="two even2"><div><h2>Where the money goes</h2><ul class="d-costs"></ul></div><div><h2>What to change next</h2><ul class="d-next"></ul></div></div>
<h2>Every design, at once</h2><p class="read">Each dot is a complete version of the system above, and the red line joins the ones that nothing beats on these two axes. Click a dot and the drawing changes to it.</p>
<div class="pick"><div class="chart"><div class="axes"><label>Up <select data-axis="y">{axes("right")}</select></label><label>Across <select data-axis="x">{axes("bill")}</select></label></div><div class="cv"><canvas aria-label="All designs. The best ones are listed as buttons after the chart." role="img"></canvas><p class="d-tip" hidden></p></div></div>
<div class="side"><h3>Your limits</h3><label class="lim2">At least this % done right<input type="number" min="0" max="100" step="any" data-lim="right"></label><label class="lim2">Model bill at most, $ a month<input type="number" min="0" step="any" data-lim="bill" placeholder="No limit"></label><label class="lim2">Harmful actions at most, a month<input type="number" min="0" step="any" data-lim="harm" placeholder="No limit"></label><label class="lim2">Seconds per reply at most<input type="number" min="0" step="any" data-lim="wait" placeholder="No limit"></label><p class="d-count" role="status"></p></div></div>
<h3 class="along">Along the red line</h3><ul class="d-front"></ul>
<details><summary>Use your own numbers</summary><div class="fields">{field("volume", "Tasks a month")}{field("turns", "Model calls per task", top="200")}{field("unusual", "Unusual cases, %", 1, "100")}{field("docNeed", "Need a document, %", 1, "100")}{field("acts", "Change something, %", 1, "100")}{field("hostile", "Contain an attack, %", 1, "100")}{field("checkable", "Code can check the result, %", 1, "100")}{field("broad", "Too broad for one agent, %", 1, "100")}{field("fixed", "Instructions and tools, tokens")}{field("tool", "Tool result per call, tokens")}{field("out", "Output per call, tokens")}{field("corpus", "All documents, tokens")}{field("fail", "Cost of a failed task, $")}{field("incident", "Cost of a harmful action, $")}{field("hour", "Reviewer, $ an hour")}{field("skill.s", "Small model right, %", 1, "100")}{field("skill.m", "Medium model right, %", 1, "100")}{field("skill.l", "Large model right, %", 1, "100")}</div>
<div class="d-own scroll" hidden><h3>Prices per million tokens, $</h3><table><thead><tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th></tr></thead><tbody>{own}</tbody></table></div><p class="read">"Model right" is the share of tasks a model gets right when it has everything it needs. Take it from your own evals. It moves the result more than anything else here.</p></details>
<details><summary>What's measured, what's assumed</summary><div class="read"><p><b>Measured.</b> How often search finds the right passage and how many tokens it sends, on 232 documents and 100 questions. See <a href="#rag">Retrieval</a>.</p><p><b>Exact.</b> Token arithmetic with a warm cache, and list prices read on 18 December 2026. Prices change often, so check them before you budget. GPT prices come from a third-party overview, and Gemini 3.8 Flash uses its price from January 2027.</p>
<p><b>Assumed.</b> How often each model is right, how often an agent wanders ({inline("6%")}), how often work gets lost between agents (7%), retries that pay twice (3%), wrong calls (2%), how many attacks each guard stops, reading speeds, one bad release a month, and what a failure costs. All systems are made up. The three vendors get the same quality here, so this compares prices and not models.</p></div>
<div class="scroll"><table class="prices"><thead><tr><th></th><th>Small</th><th>Medium</th><th>Large</th></tr></thead><tbody>{prices}</tbody></table></div><p class="read">Per million tokens. Sources: {link("pclaude")}, {link("popenai")}, {link("pgoogle")}. Long prompts cost more on some of these, and the designer counts that. The full model is in <a href="https://github.com/ShasankDave/ccar-p-field-guide/blob/main/hub/site/engine.js" target="_blank" rel="noopener">engine.js</a>.</p></details></div>"""


def section(a, adr):
    ds = "".join(f"""<article class="dec"><h3>{inline(d['title'])}</h3><dl><dt>Choose</dt><dd class="main">{inline(d['Choose'])}</dd><dt>Exceptions</dt><dd>{inline(d['Switch'])}</dd><dt>Avoid</dt><dd>{inline(d['Avoid'])}</dd><dt>Keep as evidence</dt><dd>{inline(d['Evidence'])}</dd></dl></article>""" for d in a["decisions"])
    ps = "".join(f"<tr><td>{inline(x)}</td><td>{inline(y)}</td></tr>" for x, y in a["practices"])
    return f"""<section id="{a['id']}"><div class="wrap"><header><a class="up" href="#lesson-{a["id"]}">Back to the lesson</a><p class="ask">{inline(a['question'])}</p><h1>{a['title']}</h1><p class="stance">{inline(a['stance'])}</p></header>
{blueprint(a)}
{BREAK_EVEN if a['id'] == 'tuning' else ''}
<h2>Decisions</h2><div class="decs">{ds}</div>
<details class="fold"><summary>The experiment behind it</summary>{explorer(a)}</details>
<details class="fold"><summary>Best practices</summary><table class="do"><thead><tr><th>Do</th><th>Instead of</th></tr></thead><tbody>{ps}</tbody></table></details>
<details class="fold"><summary>What changes between models</summary><p class="read">{inline(a['portable'])}</p></details>
<details class="fold"><summary>Example decision record</summary>{sheet(adr)}</details>
<h2>Read further</h2><ul class="src">{"".join(f"<li>{link(k)}<span>{html.escape(SOURCES[k][2])}</span></li>" for k in a['sources'])}</ul>{step(a['id'])}</div></section>"""


def step(key):
    """Buttons to the areas before and after this one."""
    i, out = ORDER.index(key), []
    for n, word in ((i - 1, "Previous"), (i + 1, "Next")):
        if 0 <= n < len(ORDER):
            out.append(f'<a href="#{ORDER[n]}"><span>{word}</span><b>{parse(ORDER[n])["title"]}</b></a>')
    return f'<nav class="near" aria-label="Neighbouring areas">{"".join(out)}</nav>'


def records():
    out = {}
    for p in sorted((HERE / "content/adr").glob("*.md")):
        text = fill(p.read_text())
        title = re.match(r"# ADR (\d+): (.+)", text)
        out[next(k for k in ORDER if f"Area: {k}\n" in text)] = {"file": p.name, "n": title[1], "title": title[2], "text": text}
    return out


def sheet(r):
    """A decision record as a paper sheet."""
    body, out = r["text"].partition("\n## ")[2], []
    for part in ("## " + body).split("\n## "):
        head, _, rest = part.removeprefix("## ").partition("\n")
        blocks = []
        for b in rest.strip().split("\n\n"):
            if b.startswith("| "):
                rows = [[c.strip() for c in line.strip("|").split("|")] for line in b.split("\n")]
                blocks.append('<div class="scroll"><table class="num"><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in rows[2:]) + "</tbody></table></div>")
            elif b.startswith("- "):
                blocks.append("<ul>" + "".join(f"<li>{inline(i[2:])}</li>" for i in b.split("\n")) + "</ul>")
            else:
                blocks.append(f"<p>{inline(b)}</p>")
        out.append(f"<h4>{head}</h4>{''.join(blocks)}")
    return f"""<article class="sheet"><header><span>ADR {r['n']}</span><h3>{html.escape(r['title'])}</h3><p>Example, for a made-up payment company. 18 December 2026.</p></header>{"".join(out)}<p class="btns"><button type="button" data-md="{r['n']}">Copy as Markdown</button></p></article>"""


def lesson(n, l):
    esc = lambda t: html.escape(t, quote=False)
    q = l["quiz"]
    turn = (n * 2 + 1) % 3  # the right answer is first in the file, so move it around
    options = [(t, i == 0) for i, t in enumerate(q["options"])]
    options = options[-turn:] + options[:-turn] if turn else options
    answers = "".join(f'<li><button type="button"{" data-right" if ok else ""}>{esc(t)}</button></li>' for t, ok in options)
    after = LESSONS[n] if n < len(LESSONS) else None
    go = f'<a class="cta" href="#lesson-{after["id"]}">Next: {esc(after["title"])}</a>' if after else '<a class="cta" href="#patterns">See all the patterns</a>'
    return f"""<section id="lesson-{l['id']}" class="lesson" data-lesson="{l['id']}"><div class="wrap">
<p class="count">Lesson {n} of {len(LESSONS)}</p><h1>{esc(l['title'])}</h1><p class="story">{esc(l['story'])}</p>
<div class="tabs" role="group" aria-label="Steps of the lesson"><button type="button" data-phase="run" aria-pressed="true">Run it</button><button type="button" data-phase="brk" aria-pressed="false">Break it</button><button type="button" data-phase="fix" aria-pressed="false">Fix it</button></div>
<div class="stage" role="group" aria-label="Diagram. Each step is told in the text below it."></div>
<p class="tell" aria-live="polite"></p>
<div class="controls"><button type="button" data-do="back">Back</button><button type="button" data-do="play">Play</button><button type="button" data-do="next">Next step</button><span class="dots" aria-hidden="true"></span></div>
<button type="button" class="cta on-go" hidden></button>
<div class="cards"><div class="anti" hidden><p>Antipattern</p><h2>{esc(l['anti'][0])}</h2><p>{esc(l['anti'][1])}</p></div>
<div class="pat" hidden><p>Pattern</p><h2>{esc(l['pattern'][0])}</h2><p>{esc(l['pattern'][1])}</p><dl><dt>Use it when</dt><dd>{esc(l['use'])}</dd><dt>Skip it when</dt><dd>{esc(l['skip'])}</dd></dl></div></div>
<div class="quiz" hidden><h2>{esc(q['q'])}</h2><ul>{answers}</ul><p class="why" role="status" hidden></p></div>
<p class="after" hidden>{go}<a href="#{l['id']}">Code and details</a></p></div></section>"""


def patterns_page():
    esc = lambda t: html.escape(t, quote=False)
    row = lambda a, b, c, d, href="": f'<li class="pp"><div class="no"><b>{esc(a)}</b><p>{esc(b)}</p></div><div class="yes"><b>{esc(c)}</b><p>{esc(d)}</p></div></li>'
    out = "".join(f'<h2><a href="#lesson-{l["id"]}">{esc(l["title"])}</a></h2><ul>{row(*l["anti"], *l["pattern"])}{row(*l["more"])}</ul>' for l in LESSONS)
    return f"""<section id="patterns"><div class="wrap"><header><h1>Patterns and antipatterns</h1><p class="stance">Twenty pairs: a design that looks fine until it breaks, and what to build instead.</p></header>{out}</div></section>"""


def page():
    areas, adrs = [parse(k) for k in ORDER], records()
    by = {a["id"]: a for a in areas}
    tab = lambda items: "".join(f'<a href="#{k}">{t}</a>' for k, t in items)
    nav = tab([("start", "Lessons"), ("patterns", "Patterns"), ("more", "Reference")])
    path = "".join(f'<li data-id="{l["id"]}"><a href="#lesson-{l["id"]}"><i>{n}</i><span class="no">{html.escape(l["anti"][0])}</span><span class="yes">{html.escape(l["pattern"][0])}</span></a></li>' for n, l in enumerate(LESSONS, 1))
    log = "".join(f'<li><a href="#{k}"><span>{r["n"]}</span><b>{html.escape(r["title"])}</b><i>{by[k]["title"]}</i></a></li>' for k, r in sorted(adrs.items(), key=lambda x: x[1]["n"]))
    data = {"labs": RESULTS, "adrs": {r["n"]: r["text"] for r in adrs.values()},
            "areas": {a["id"]: {"pick": a["pick"], "title": a["title"], "evidence": [plain(d["Evidence"]) for d in a["decisions"]], "kind": a["kind"], "limits": plain(a["limits"])} for a in areas}}
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI architecture hub</title>
<meta name="description" content="Ten short lessons on patterns and antipatterns in AI system design. Run a design, break it and fix it.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,400..800&family=IBM+Plex+Mono:wght@400;600&display=swap">
<style>
{(HERE / "site/style.css").read_text()}{(HERE.parent / "shared/search.css").read_text()}</style></head><body>
<nav class="top" aria-label="Sections"><div class="wrap"><div id="links">{nav}</div><button type="button" data-search aria-haspopup="dialog" aria-label="Search, shortcut slash"><span>Search</span></button><a class="exam" href="../index.html">CCAR-P<span> exam guide</span></a></div></nav>
<main><section id="start" class="on"><div class="wrap"><div class="hero"><h1>Ten ways AI systems break.</h1><p>And the pattern that fixes each one. Short lessons: run a design, break it, fix it.</p><a class="cta" id="begin" href="#lesson-{LESSONS[0]["id"]}">Start the first lesson</a></div>
<div class="heads" aria-hidden="true"><span>Antipattern</span><span>Pattern</span></div><ol class="path">{path}</ol></div></section>
{"".join(lesson(n, l) for n, l in enumerate(LESSONS, 1))}
{patterns_page()}
<section id="more"><div class="wrap"><header><h1>Reference</h1><p class="stance">For when you build it: the same ten topics with code, starting values, decisions and sources.</p></header>
<ol class="ref">{"".join(f'<li><a href="#{a["id"]}">{a["title"]}</a></li>' for a in areas)}</ol>
<h2>Tools</h2><ul class="ref"><li><a href="#design">System designer</a><span>Switch the parts of a system and see cost and failures change</span></li><li><a href="#adr">Decision records</a><span>Ten examples, and a blank one to fill in</span></li><li><a href="#sources">Sources</a><span>Papers, standards and vendor documentation</span></li></ul>
<p class="read quiet">Part of the <a href="../index.html">CCAR-P field guide</a>, by The Hybrid Layer. The systems in the lessons are made up, and their figures are examples.</p></div></section>
<section id="design"><div class="wrap"><header><a class="up" href="#more">Reference</a><h1>System designer</h1><p class="stance">Pick a system and switch its parts. You see what each choice costs and what still goes wrong.</p></header>
{designer()}</div></section>
{"".join(section(a, adrs[a["id"]]) for a in areas)}
<section id="adr"><div class="wrap"><header><h1>Decision records</h1><p class="stance">A record says what you chose, what you turned down and what would change your mind. Write it while the choice is fresh, on one page.</p></header>
<h2>Write yours</h2><p class="read">Press "Write the decision record" in the system designer, or "Start a decision record" under any experiment. It arrives here with the numbers filled in. The text in square brackets is for you.</p>
<div class="sheet draft"><label for="draft">Decision record, in Markdown</label><textarea id="draft" spellcheck="true"></textarea><p class="btns"><button type="button" id="copy">Copy</button><button type="button" id="save">Download</button><button type="button" id="fresh">Start again</button><span id="said" role="status"></span></p></div>
<h2>Ten examples</h2><ul class="log">{log}</ul><p class="read">All ten are for a made-up payment company. The format follows {link("madr")}, with three parts added for regulated work: how we'll check, evidence to keep, and revisit when. More on the idea: {link("fowler")}.</p>
<h2>What an auditor may ask for</h2><div class="scroll"><table class="do wide"><thead><tr><th>Rule</th><th>What it's about</th><th>What this hub has you keep</th></tr></thead><tbody>
<tr><td>{link("aiact")}, Article 12</td><td>Automatic logs over the life of a high-risk system</td><td>Versions of prompt, model, tools and index, with the inputs and calls for each decision</td></tr>
<tr><td>Article 14</td><td>People who can understand, override and stop it</td><td>What the approver saw, the decision and the time</td></tr>
<tr><td>Article 15</td><td>Accuracy, robustness and security</td><td>Eval results by release, with the decision rule and the uncertainty</td></tr>
<tr><td>{link("dora")}, Article 17</td><td>Handling ICT incidents at financial firms</td><td>Failed calls, rollbacks and the trace behind them</td></tr>
<tr><td>Article 28</td><td>Risk from ICT suppliers</td><td>An owner, a version and an exit plan for each model and server</td></tr></tbody></table></div>
<p class="read">The high-risk duties under the AI Act were due in August 2026 and now start on 2 December 2027 for stand-alone systems. Source: {link("omnibus")}. Whether your system is in scope is a legal question. This isn't legal advice.</p></div></section>
<section id="sources"><div class="wrap"><header><h1>Sources</h1><p class="stance">Read in December 2026. Products and prices move fast, so open the link before you rely on a detail.</p></header><ol class="src all">{"".join(f"<li>{link(k)}<span>{html.escape(s[2])}</span></li>" for k, s in SOURCES.items())}</ol>
<p class="read">The retrieval experiment uses documentation chunks and questions from anthropics/claude-cookbooks, under the MIT licence. The digits come with scikit-learn.</p></div></section></main>
<script type="application/json" id="lessons">{json.dumps(LESSONS, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")}</script>
<script type="application/json" id="data">{json.dumps(data, separators=(",", ":")).replace("</", "<\\/")}</script>
<script>
{(HERE / "site/app.js").read_text()}
{(HERE / "site/lessons.js").read_text()}</script>
<script>
{(HERE / "site/engine.js").read_text()}
{(HERE / "site/designer.js").read_text()}</script>
<script>window.SEARCH = {{name:"the hub",other:{{name:"the CCAR-P exam guide",href:"../index.html"}},tries:["pays twice","forgets","toolbox"],sets:[["Lesson",".lesson","h1"],["Pattern",".pp",".yes b"],["Antipattern",".pp",".no b"],["Experiment",".lab","h2"],["Blueprint",".blue","h2"],["Decision",".dec","h3"],["Best practice",".do:not(.wide) tbody tr","td"],["Decision record",".sheet:not(.draft)","header h3"],["Audit rule",".wide tbody tr","td"],["Source","#sources .src li","a"]]}};
{(HERE.parent / "shared/search.js").read_text()}</script></body></html>
"""


def plain(t):
    return re.sub(r" ?\[[a-z0-9]+\]", "", fill(t)).replace("`", "")


if __name__ == "__main__":
    want = {HERE.parent / "docs/hub/index.html": page()}
    want.update({HERE / "adr" / r["file"]: r["text"] for r in records().values()})
    if "--check" in sys.argv:
        stale = [p.name for p, t in want.items() if not p.exists() or p.read_text() != t]
        raise SystemExit(f"out of date: {stale}" if stale else 0)
    for p, t in want.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t)
    print(f"wrote {len(want)} files")
