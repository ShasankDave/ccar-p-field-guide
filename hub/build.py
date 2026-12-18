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
SYMPTOMS = [
    ("It's slow, and nobody can say why it took a step", "flow"),
    ("We can't tell if the new version is better", "evals"), ("A vendor is retiring our model", "models"), ("It forgets things in long conversations", "context"),
    ("The bill grows faster than the traffic", "context"), ("Answers are out of date or made up", "rag"),
    ("It did something twice, or something it shouldn't", "tools"), ("It picks the wrong tool", "mcp"),
    ("It reads files or email from strangers", "security"), ("Customers find the problems before we do", "ops"),
    ("The prompt is long and parts of it get ignored", "context"), ("One narrow task runs at huge volume on a big model", "tuning")]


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
        if title == "Practices":
            area["practices"] = re.findall(r"^- (.+?) \| (.+)$", body, re.M)
        else:
            area["decisions"].append({"title": title, **dict(re.findall(r"^(Choose|Switch|Avoid|Evidence): (.+)$", body, re.M))})
    return area


def spark(key):
    """A small frontier for the home page."""
    r = RESULTS[key]
    (xk, x), (yk, y) = list(r["metrics"].items())[:2]
    import math
    f = (lambda v: math.log10(max(v, 1))) if len(x) > 2 else (lambda v: v)
    xs, ys = [f(o["m"][xk]) for o in r["options"]], [o["m"][yk] for o in r["options"]]
    at = lambda v, lo, hi, size: 6 + (v - lo) / ((hi - lo) or 1) * (size - 12)
    pts = [(at(a, min(xs), max(xs), 150), 70 - at(b, min(ys), max(ys), 70), o["front"]) for a, b, o in zip(xs, ys, r["options"])]
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b, front in sorted(pts) if front)
    dots = "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{3 if front else 2}" class="{"f" if front else "d"}"/>' for a, b, front in pts)
    return f'<svg viewBox="0 0 150 70" class="spark" aria-hidden="true"><polyline points="{line}"/>{dots}</svg>'


def table(r):
    ms = r["metrics"]
    rows = "".join(f'<tr{" class=front" if o["front"] else ""}><td>{html.escape(o["name"])}</td>{"".join(f"<td>{fmt(o['m'][k])}</td>" for k in ms)}<td>{"Yes" if o["front"] else ""}</td></tr>' for o in r["options"])
    return f'<div class="scroll"><table class="num"><thead><tr><th>Option</th>{"".join(f"<th>{html.escape(m[0])}</th>" for m in ms.values())}<th>On the frontier</th></tr></thead><tbody>{rows}</tbody></table></div>'


def explorer(a):
    r = RESULTS[a["id"]]
    ms = list(r["metrics"].items())
    sliders = "".join(f'<label class="lim"><span>{html.escape(m[0])}</span><input type="range" min="0" max="100" step="1" value="{0 if m[1] == "high" else 100}" data-m="{k}"><output></output></label>' for k, m in ms)
    chips = "".join(f'<button type="button" aria-pressed="false" data-group="{html.escape(g)}">{html.escape(g)}</button>' for g in dict.fromkeys(o["group"] for o in r["options"]))
    return f"""<div class="lab" data-lab="{a['id']}"><h2>Explore the trade-off</h2>
<p class="finding">{inline(a['finding'])}</p>
<div class="pick"><div class="chart"><svg role="group" aria-label="{html.escape(ms[1][1][0])} against {html.escape(ms[0][1][0])}. The same figures are in the table below."></svg></div>
<div class="side"><h3>Your limits</h3>{sliders}<label class="tick"><input type="checkbox" data-third> Count "{html.escape(ms[2][1][0].split(", ")[0].lower())}" as a third goal</label>
<p class="count" role="status"></p><div class="chosen"></div></div></div>
<div class="chips" role="group" aria-label="Highlight a family">{chips}</div>
<details><summary>All {len(r['options'])} options as a table</summary>{table(r)}</details>
<details><summary>How this was run, and what it doesn't show</summary><p><b>{html.escape(a['kind'])}.</b> {inline(a['method'])}</p><p><b>Limits.</b> {inline(a['limits'])}</p><p>Code: <a href="https://github.com/ShasankDave/ccar-p-field-guide/blob/main/hub/labs/lab_{a['id']}.py" target="_blank" rel="noopener">lab_{a['id']}.py</a></p></details></div>"""


BREAK_EVEN = """<div class="lab even" id="even"><h2>When does a tuned model pay off?</h2><p>Put in your own figures. The ones shown are placeholders, not prices.</p>
<div class="fields"><label>Requests a month<input type="number" min="0" id="e-n" value="500000"></label><label>Large model, € per 1,000<input type="number" min="0" step="0.1" id="e-big" value="12"></label><label>Tuned model, € per 1,000<input type="number" min="0" step="0.1" id="e-small" value="2"></label><label>To build it, €<input type="number" min="0" id="e-fix" value="20000"></label><label>Hosting and upkeep, € a month<input type="number" min="0" id="e-run" value="2500"></label></div><p class="verdict" id="e-out" role="status"></p></div>"""


def section(a, adr):
    ds = "".join(f"""<article class="dec"><h3>{inline(d['title'])}</h3><dl><dt>Choose</dt><dd class="main">{inline(d['Choose'])}</dd><dt>Exceptions</dt><dd>{inline(d['Switch'])}</dd><dt>Avoid</dt><dd>{inline(d['Avoid'])}</dd><dt>Keep as evidence</dt><dd>{inline(d['Evidence'])}</dd></dl></article>""" for d in a["decisions"])
    ps = "".join(f"<tr><td>{inline(x)}</td><td>{inline(y)}</td></tr>" for x, y in a["practices"])
    return f"""<section id="{a['id']}"><div class="wrap"><header><p class="ask">{inline(a['question'])}</p><h1>{a['title']}</h1><p class="stance">{inline(a['stance'])}</p></header>
{explorer(a)}{BREAK_EVEN if a['id'] == 'tuning' else ''}
<h2>Decisions</h2><div class="decs">{ds}</div>
<h2>Best practices</h2><table class="do"><thead><tr><th>Do</th><th>Instead of</th></tr></thead><tbody>{ps}</tbody></table>
<h2>What changes between models</h2><p class="read">{inline(a['portable'])}</p>
<h2>Example decision record</h2>{sheet(adr)}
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


def tabs(areas):
    return "".join(f'<a href="#{a["id"]}">{n}. {a["nav"]}</a>' for n, a in enumerate(areas, 1))


def page():
    areas, adrs = [parse(k) for k in ORDER], records()
    by = {a["id"]: a for a in areas}
    steps = "".join(f'<li><a href="#{a["id"]}"><div><b>{a["title"]}</b><span>{inline(a["question"])}</span></div>{spark(a["id"])}</a></li>' for a in areas)
    sym = "".join(f'<li><a href="#{k}"><span>{html.escape(t)}</span><b>{by[k]["title"]}</b></a></li>' for t, k in SYMPTOMS)
    tab = lambda items: "".join(f'<a href="#{k}">{t}</a>' for k, t in items)
    nav = tab([("start", "Start")]) + f'<div class="drop"><button type="button" id="areas" aria-expanded="false" aria-controls="sub">Areas</button><div id="sub">{tabs(areas)}</div></div>' + tab([("adr", "Decision records"), ("sources", "Sources")])
    log = "".join(f'<li><a href="#{k}"><span>{r["n"]}</span><b>{html.escape(r["title"])}</b><i>{by[k]["title"]}</i></a></li>' for k, r in sorted(adrs.items(), key=lambda x: x[1]["n"]))
    data = {"labs": RESULTS, "adrs": {r["n"]: r["text"] for r in adrs.values()},
            "areas": {a["id"]: {"pick": a["pick"], "title": a["title"], "evidence": [plain(d["Evidence"]) for d in a["decisions"]], "kind": a["kind"], "limits": plain(a["limits"])} for a in areas}}
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI architecture hub</title>
<meta name="description" content="Architecture decisions for AI systems that hold for any model: from workflow or agent through evals, retrieval and security to tuning. With Pareto charts and decision records.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,400..800&family=IBM+Plex+Mono:wght@400;600&display=swap">
<style>
{(HERE / "site/style.css").read_text()}{(HERE.parent / "shared/search.css").read_text()}</style></head><body>
<nav class="top" aria-label="Sections"><div class="wrap"><button type="button" id="menu" aria-expanded="false" aria-controls="links"><span id="here">Start</span><span>Menu</span></button><div id="links">{nav}</div><button type="button" data-search aria-haspopup="dialog" aria-label="Search, shortcut slash"><span>Search</span></button><a class="exam" href="../index.html">CCAR-P<span> exam guide</span></a></div></nav>
<main><section id="start" class="on"><div class="wrap"><div class="hero"><h1>Choose the architecture.<br>Then prove it.</h1><p>Ten areas of an AI system, for any model. Each one has the decisions to make, an experiment that shows the trade-off and a decision record you can copy.</p><button type="button" class="big" data-search aria-haspopup="dialog"><span>Search decisions and records</span></button></div>
<div class="two"><div><h2>Work in this order</h2><ol class="steps">{steps}</ol></div>
<div><h2>Or start from what's wrong</h2><ul class="sym">{sym}</ul></div></div>
<div class="read"><h2>How to read the charts</h2><p>Each dot is a design. The red line joins the ones that no other design beats on both axes: the Pareto frontier. Anything off the line costs you something for nothing. Where to stand on the line is your decision, and it depends on your limits.</p>
<p>The figures come from small experiments in the repository, not from a vendor. Some measure real data and some simulate a process. Each chart says which, and what it can't tell you. Use them for the shape of a trade-off, then run the same test on your own system.</p>
<p>Part of the <a href="../index.html">CCAR-P field guide</a>, by The Hybrid Layer. The exam notes there use only official Anthropic sources. This hub also draws on other vendors, papers and standards.</p></div></div></section>
{"".join(section(a, adrs[a["id"]]) for a in areas)}
<section id="adr"><div class="wrap"><header><h1>Decision records</h1><p class="stance">A record says what you chose, what you turned down and what would change your mind. Write it while the choice is fresh, on one page.</p></header>
<h2>Write yours</h2><p class="read">Pick a design in any chart and press "Start a decision record". It arrives here with the numbers filled in. The text in square brackets is for you.</p>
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
<script type="application/json" id="data">{json.dumps(data, separators=(",", ":")).replace("</", "<\\/")}</script>
<script>
{(HERE / "site/app.js").read_text()}</script>
<script>window.SEARCH = {{name:"the hub",other:{{name:"the CCAR-P exam guide",href:"../index.html"}},tries:["idempotency","forgets","canary"],sets:[["Area",".steps li","b"],["Problem",".sym li","span"],["Experiment",".lab","h2"],["Decision",".dec","h3"],["Best practice",".do:not(.wide) tbody tr","td"],["Decision record",".sheet:not(.draft)","header h3"],["Audit rule",".wide tbody tr","td"],["Source","#sources .src li","a"]]}};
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
