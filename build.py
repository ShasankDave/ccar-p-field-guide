#!/usr/bin/env python3
"""Build docs/ from content/, recipes/ and figures/. Standard library only.

    python build.py            run every recipe, then write the site
    python build.py --check    also fail when the committed docs/ is out of date

The page shows each recipe's real output, so a failing recipe stops the build.
"""
import html
import io
import json
import keyword
import pathlib
import re
import subprocess
import sys
import tokenize
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import architect  # noqa: E402

ROOT = pathlib.Path(__file__).parent
SOURCES = json.loads((ROOT / "content/sources.json").read_text())
ORDER = list(SOURCES)
WEIGHTS = {"d1": 18, "d2": 13, "d3": 21, "d4": 17, "d5": 16, "d6": 7, "d7": 8}
# Version 1.0 weights, as recorded by the community course that still follows it.
OLD = {"d1": 17, "d2": 13, "d3": 19, "d4": 16, "d5": 14, "d6": 14, "d7": 7}
SHORT = {"d1": "Design", "d2": "Models", "d3": "Integration", "d4": "Evaluation", "d5": "Safety", "d6": "Handoff", "d7": "Enablement"}

BASES = {"P": "https://platform.claude.com/docs/en", "C": "https://code.claude.com/docs/en", "A": "https://www.anthropic.com",
         "B": "https://github.com/anthropics/claude-cookbooks/blob/main", "R": "https://claude.com/resources/articles", "M": "https://modelcontextprotocol.io"}
READING = {}
for _line in re.findall(r"^(?:F?\d\.\d|shape-\w+) \| .+$", (ROOT / "content/reading.md").read_text(), re.M):
    _id, _title, _url, *_why = _line.split(" | ")
    READING.setdefault(_id, []).append((_title, BASES[_url[0]] + _url[1:], _why[0] if _why else ""))

CAPTIONS = {
    "d1": ("Each runtime moves another layer from you to Anthropic.", "Read across a row to see who supplies that layer. From the Claude API skill."),
    "d2": ("Breakpoints belong where the prompt stops repeating.", "Read top to bottom in render order. From Anthropic's prompt caching reference."),
    "d3": ("One key per intent turns a lost reply into a harmless repeat.", "Read top to bottom. Built on the guide's duplicate-payment sample."),
    "d4": ("A failure that never becomes a test case will come back.", "Read clockwise from the change. Based on Anthropic's guidance on agent evals."),
    "d5": ("The harness stops what the model was talked into.", "Read left to right. From the Claude docs on prompt injection and tool results."),
    "d6": ("Pinning makes release and rollback the same small change.", "Read left to right by day. The pass rates are an example. From the prompt versioning cookbook."),
    "d7": ("Deny rules hold in every mode, and only exit code 2 makes a hook block.", "Read left to right, then down. From the Claude Code docs on hooks and permission modes."),
    "arch": ("Every layer owns one control, and evaluation spans all of them.", "Read top to bottom. A synthesis of the official sources listed under Sources."),
}


def inline(text):
    """Escape, then render `code`, **bold** and [source] marks."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
            continue
        part = html.escape(part, quote=False)
        part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)
        out.append(re.sub(r" ?\[([a-z]+)\]", cite, part))
    return "".join(out)


REPO = "https://github.com/ShasankDave/ccar-p-field-guide"
CONNECT = """<div class="code"><button type="button" data-copy>Copy</button><pre>claude plugin marketplace add ShasankDave/ccar-p-field-guide
claude plugin install ccar-p@ccar-p-field-guide</pre></div>"""
SITE = "https://shasankdave.github.io/ccar-p-field-guide/"


def cite(match):
    key = match[1]
    title = html.escape(SOURCES[key][0])
    return f'<sup class="c"><a href="{html.escape(SOURCES[key][1])}" target="_blank" rel="noopener" title="{title}" aria-label="Source: {title}">{ORDER.index(key) + 1}</a></sup>'


def link(title, url):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(title)}</a>'


def cited(*texts):
    keys = dict.fromkeys(k for t in texts for k in re.findall(r"\[([a-z]+)\]", t))
    return ", ".join(link(*SOURCES[k][:2]) for k in keys)


def further(o):
    """Official pages that go deeper, then the ones behind the notes."""
    items = "".join(f"<li>{link(t, u)}<span>{inline(why)}</span></li>" for t, u, why in READING[o["id"]])
    return f'<div class="further"><h3>Go deeper</h3><ul>{items}</ul><p>Sources for these notes: {cited(*o["know"])}.</p></div>'


def plain(text):
    return re.sub(r" ?\[[a-z]+\]", "", text).replace("`", "").replace("**", "")


FIELDS = {"In plain words.": "idea", "For example.": "example", "Exam asks.": "asks", "Decide.": "decide", "Do.": "do", "Avoid.": "avoid",
          "Check yourself.": "q", "Answer.": "a", "Recipe.": "recipe"}


def parse_domain(key):
    text = (ROOT / f"content/{key}.md").read_text()
    head, *blocks = re.split(r"^## ", text, flags=re.M)
    title = re.search(r"^# Domain \d: (.+)$", head, re.M)[1]
    intro = [p.strip() for p in head.split("\n\n")[1:] if p.strip()]
    objectives = []
    for block in blocks:
        number, name = re.match(r"(\d\.\d) (.+)", block).groups()
        o = {"id": number, "title": name, "know": re.findall(r"^- (.+)$", block, re.M)}
        for label, field in FIELDS.items():
            o[field] = re.search(rf"^\*\*{re.escape(label)}\*\* (.+)$", block, re.M)[1]
        o["file"], o["recipe_text"] = re.match(r"`(\w+\.py)` (.+)", o["recipe"]).groups()
        objectives.append(o)
    return {"id": key, "title": title, "intro": intro, "weight": WEIGHTS[key], "objectives": objectives}


def colour(source):
    """Highlight Python with the tokenizer that ships with Python."""
    out, (row, col), lines = [], (1, 0), source.splitlines(keepends=True)
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type in (tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            continue  # no text of their own, and handling them would print the indent twice
        (r, c), (er, ec) = tok.start, tok.end
        while row < r:
            if row <= len(lines):
                out.append(html.escape(lines[row - 1][col:], quote=False))
            row, col = row + 1, 0
        if row <= len(lines):
            out.append(html.escape(lines[row - 1][col:c], quote=False))
        kind = {tokenize.STRING: "s", tokenize.COMMENT: "r"}.get(tok.type)
        if tok.type == tokenize.NAME and keyword.iskeyword(tok.string):
            kind = "k"
        if getattr(tokenize, "FSTRING_START", -1) <= tok.type <= getattr(tokenize, "FSTRING_END", -2):
            kind = "s"
        text = html.escape(source_slice(lines, tok.start, tok.end), quote=False)
        if text:
            out.append(f'<span class="{kind}">{text}</span>' if kind else text)
            row, col = er, ec
    return "".join(out).rstrip()


def source_slice(lines, start, end):
    (r, c), (er, ec) = start, end
    if r > len(lines):
        return ""
    if r == er:
        return lines[r - 1][c:ec]
    return lines[r - 1][c:] + "".join(lines[r:er - 1]) + (lines[er - 1][:ec] if er <= len(lines) else "")


def run_recipe(name):
    done = subprocess.run([sys.executable, name], cwd=ROOT / "recipes", capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise SystemExit(f"{name} failed\n{done.stdout}{done.stderr}")
    return re.sub(r"/\S*/release-kit-\w+", "/tmp/release-kit", done.stdout).strip("\n")


def svg(name):
    return (ROOT / f"figures/fig-{name}.svg").read_text()


def figure(name):
    claim, how = CAPTIONS[name]
    return f'<figure class="fig"><div class="in">{svg(name)}</div><figcaption><b>{claim}</b> {how}</figcaption></figure>'


FIGURES = json.loads((ROOT / "figures/recipes.json").read_text())


def recipe_figure(o):
    f = FIGURES[o["id"]]
    moves = f["kind"] == "motion"
    replay = '<button type="button" data-replay>Play again</button>' if moves else ""
    drawing = (ROOT / "figures" / f["file"]).read_text()
    return f'''<div class="recipe"><h3>Recipe: {html.escape(f["title"], quote=False)}</h3><p>{inline(o["recipe_text"])}</p>
<figure class="fig{" moves" if moves else ""}"><div class="in">{drawing}</div><figcaption><div><b>{html.escape(f["claim"], quote=False)}</b> {html.escape(f["how"], quote=False)}</div>{replay}</figcaption></figure></div>'''


def gallery(domains):
    """recipes/README.md: every recipe as a picture, for reading on GitHub."""
    out = ["# The 39 recipes", "", "Each picture shows what its recipe proves. Moving ones play once. The code is behind the file name.", ""]
    for d in domains:
        out += [f"## Domain {d['id'][1]}: {plain(d['title'])}", ""]
        for o in d["objectives"]:
            f = FIGURES[o["id"]]
            out += [f"### {o['id']} {f['title']}", "", f"![{f['title']}](../figures/{f['file']})", "", f"**{f['claim']}** {f['how']}", "", f"Code: [`{o['file']}`]({o['file']})", ""]
    return "\n".join(out)


def buttons(group, options):
    return "".join(f'<button type="button" data-g="{group}" data-v="{v}" aria-pressed="false">{t}</button>' for v, t in options)


TAPE = f"""<figure class="fig"><div class="mech"><h3>Move the breakpoint and watch six requests</h3>
<div class="row"><span>Breakpoint</span>{buttons("mark", [("none", "None"), ("end", "At the end"), ("manual", "After the manual")])}</div>
<div class="row"><span>Date on top</span>{buttons("stamp", [("no", "No"), ("yes", "Yes")])}</div>
<div class="tape" id="tape"></div><p class="verdict" id="tape-v" aria-live="polite"></p></div>
<figcaption><b>A cache only reads what was saved at the same place before.</b> Teal was read, amber was written, outlined was billed at full price. Rates are Sonnet 5.5: write 1.25 times, read 0.05 times.</figcaption></figure>"""

NOISE = f"""<figure class="fig"><div class="mech"><h3>Two identical prompts, compared 120 times</h3>
<div class="row"><span>Cases</span>{buttons("cases", [("25", "25"), ("50", "50"), ("100", "100"), ("200", "200")])}</div>
<div class="row"><span>Trials each</span>{buttons("trials", [("1", "1"), ("2", "2"), ("5", "5"), ("10", "10")])}</div>
<svg id="noise" viewBox="0 0 600 168" role="img" aria-label="Score gap in points for 120 comparisons"></svg>
<p class="verdict" id="noise-v" aria-live="polite"></p></div>
<figcaption><b>With few runs, identical prompts often look different.</b> Each dot is one comparison, placed by its gap in points. The amber band is the noise floor. Red dots passed the 4-point line by luck. A simulation with a true pass rate of 80% on both sides.</figcaption></figure>"""


def ticks(o):
    labels = (("read", "Read"), ("lab", "Recipe run"), ("defend", "Can defend it"))
    return '<div class="ticks">' + "".join(
        f'<label class="tick"><input type="checkbox" data-o="{o["id"]}" data-s="{s}">{t}</label>' for s, t in labels) + "</div>"


SEE = {k: '<p class="see"><a href="#architectures">See all seven agent architectures in motion</a></p>' for k in ("1.3", "1.4")}


def objective(o):
    code = (ROOT / "recipes" / o["file"]).read_text()
    runs = "subprocess" not in code  # the browser has no processes to start
    play = f'<button type="button" data-run="{o["id"]}" data-file="{o["file"]}">Edit and run</button>' if runs else ""
    note = "" if runs else "<p>This one starts real processes, so it runs on your computer only.</p>"
    know = "".join(f"<li>{inline(k)}</li>" for k in o["know"])
    return f"""<article class="obj" id="o{o['id'].replace('.', '-')}"><header><h2><span>{o['id']}</span>{inline(o['title'])}</h2>{ticks(o)}</header>
<div class="idea"><div><h3>In plain words</h3><p>{inline(o['idea'])}</p></div><div><h3>For example</h3><p>{inline(o['example'])}</p></div></div>
<div class="cols"><div><h3>What the exam asks</h3><p class="asks">{inline(o['asks'])}</p><h3>Facts to know</h3><ul class="know">{know}</ul></div>
<div><div class="rule"><h3>How to decide</h3><p>{inline(o['decide'])}</p></div><div class="rule"><h3>Best practice</h3><p>{inline(o['do'])}</p></div><div class="rule"><h3>Anti-pattern</h3><p>{inline(o['avoid'])}</p></div></div></div>
{SEE.get(o["id"], "")}{recipe_figure(o)}
<details><summary>Code: {o['file']}</summary><div class="body"><p><code>python recipes/{o['file']}</code></p>{note}
<div class="code tall"><div class="btns">{play}<button type="button" data-copy>Copy</button></div><pre tabindex="0">{colour(code)}</pre></div><h3>What it prints</h3><pre class="printed" tabindex="0">{html.escape(o['output'], quote=False)}</pre></div></details>
<details><summary>Check yourself</summary><div class="body"><p>{inline(o['q'])}</p><details><summary>Show the answer</summary><div class="body"><p>{inline(o['a'])}</p></div></details></div></details>
{further(o)}</article>"""


def domain_section(d):
    extra = {"d2": TAPE, "d4": NOISE}.get(d["id"], "")
    intro = [re.sub(r"^Weight \d+%(, the largest domain)?\. \w+ objectives\. ", "", d["intro"][0])] + d["intro"][1:]
    toc = "".join(f'<li><a href="#o{o["id"].replace(".", "-")}">{o["id"]} {inline(o["title"])}</a></li>' for o in d["objectives"])
    return f"""<section id="{d['id']}"><div class="wrap"><div class="dhead"><div><p class="w">Domain {d['id'][1]}, {d['weight']}% of the exam, {len(d['objectives'])} objectives</p><h1>{inline(d['title'])}</h1></div><div>{"".join(f"<p>{inline(p)}</p>" for p in intro)}</div></div>
<ol class="toc">{toc}</ol>{figure(d['id'])}{extra}{"".join(objective(o) for o in d['objectives'])}</div></section>"""


def foundations_section():
    head, *groups = re.split(r"^## ", (ROOT / "content/foundations.md").read_text(), flags=re.M)
    out = []
    for group in groups:
        rows = []
        for item in re.split(r"^### ", group, flags=re.M)[1:]:
            title, fact, trap = item.strip().split("\n")[:3]
            more = ", ".join(link(t, u) for t, u, _ in READING["F" + title[:3]])
            rows.append(f'<div class="pair"><h3>{inline(title)}<small>Read: {more}</small></h3><p>{inline(fact)}</p><p class="bad">{inline(trap.replace("**Trap.** ", ""))}</p></div>')
        out.append(f'<div class="layer"><h2>{group.partition(chr(10))[0]}</h2>{"".join(rows)}</div>')
    return f"""<section id="foundations"><div class="wrap"><div class="dhead"><h1>Foundations primer</h1><p>{inline(head.strip().split(chr(10) * 2)[1])}</p></div>
<p class="cap">The red cross marks the trap. Numbers here follow the Foundations guide, not the Professional one. <a href="#mock">Take the 12-question check</a></p>{"".join(out)}</div></section>"""


def architectures():
    head, *blocks = re.split(r"^## ", (ROOT / "content/architectures.md").read_text(), flags=re.M)
    shapes, quiz, terms = [], [], []
    for block in blocks:
        top, *lines = block.strip().split("\n")
        if top == "quiz":
            quiz = [tuple(p.strip() for p in line.split(" | ")) for line in lines]
            continue
        if top == "terms":
            terms = [line.split(" | ") for line in lines]
            continue
        a = dict(zip(("id", "name"), top.split(" | ")), what=lines[0])
        for line in lines[1:]:
            label, text = re.match(r"\*\*(.+?)\.\*\* (.+)", line).groups()
            a[label] = text
        shapes.append(a)
    return head.strip().split("\n\n")[1], shapes, quiz, terms


PATHS = {"code": "Your code", "lead": "The lead model, within your structure", "model": "The model"}


def architectures_section():
    intro, shapes, quiz, terms = architectures()
    names = {a["id"]: a["name"] for a in shapes}
    out = []
    for a in shapes:
        drawing = (ROOT / f"figures/shape-{a['id']}.svg").read_text()
        points = "".join(f"<div><h3>{t}</h3><p>{inline(a[t])}</p></div>" for t in ("Use it when", "Choose another when", "How it breaks"))
        out.append(f'''<article class="shape recipe" id="shape-{a["id"]}-notes"><h2>{a["name"]}</h2><p class="lede">{inline(a["what"])}</p>
<div class="explain"><div><h3>How it works</h3><p>{inline(a["How it works"])}</p></div><div><h3>Why it helps</h3><p>{inline(a["Why it helps"])}</p></div></div>
<figure class="fig moves"><div class="in">{drawing}</div><figcaption><div><b>Example.</b> {inline(a["Example"])} {inline(a["In the picture"])}</div><button type="button" data-replay>Play again</button></figcaption></figure>
<div class="trio">{points}</div>
{further({"id": "shape-" + a["id"], "know": [a[t] for t in ("what", "How it works", "Why it helps", "Example", "Use it when", "Choose another when", "How it breaks")]})}</article>''')
    rows = "".join(f'<tr><td><a href="#shape-{a["id"]}-notes">{a["name"]}</a></td><td>{PATHS[a["Path"]]}</td><td>{a["Cost"]}</td></tr>' for a in shapes)
    cases = "".join(f'<details class="more"><summary>{html.escape(q, quote=False)}</summary><div class="body"><p><b><a href="#shape-{key}-notes">{names[key]}.</a></b> {html.escape(why, quote=False)}</p></div></details>' for q, key, why in quiz)
    toc = "".join(f'<li><a href="#shape-{k}-notes">{n}</a></li>' for k, n in names.items())
    return f"""<section id="architectures"><div class="wrap"><div class="dhead"><h1>Agent architectures</h1><p>{inline(intro)}</p></div>
<ol class="toc">{toc}<li><a href="#shape-compare">Side by side</a></li></ol>
<div class="sect" id="shape-terms"><h2>Five words you need first</h2><dl class="terms">{"".join(f"<div><dt>{t}</dt><dd>{inline(d)}</dd></div>" for t, d in terms)}</dl></div>
<div class="shapes">{"".join(out)}</div>
<div class="sect" id="shape-compare"><h2>Side by side</h2><div class="scroll"><table class="stack"><thead><tr><th>Architecture</th><th>Who decides the path</th><th>What you pay</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="cap">{inline("The token multiples are Anthropic's own measurements from 2025. [multi] The shapes also combine: a router can send one kind of request to a chain and another to an agent. [agents]")}</p></div>
<div class="sect"><h2>Which one is it?</h2><p>Name the architecture before you open the answer. Original practice, not exam questions.</p>{cases}
<p>Next: <a href="#o1-3">1.3, choosing the pattern</a>, <a href="#o1-4">1.4, orchestrators and subagents</a> and <a href="#o1-6">1.6, where the agent runs</a>.</p></div></div></section>"""


def patterns_section():
    text = (ROOT / "content/patterns.md").read_text()
    out = []
    for layer in re.split(r"^## ", text, flags=re.M)[1:]:
        name, _, body = layer.partition("\n")
        if "### " not in body:
            items = "".join(f"<li>{inline(i)}</li>" for i in re.findall(r"^\d+\. (.+)$", body, re.M))
            out.append(f'<div class="layer"><h2>{name}</h2><ol class="review">{items}</ol></div>')
            continue
        pairs = []
        for pair in re.split(r"^### ", body, flags=re.M)[1:]:
            title = pair.partition("\n")[0]
            bad, good, objs = (re.search(rf"^\*\*{f}\.\*\* (.+)$", pair, re.M)[1] for f in ("Anti-pattern", "Best practice", "Objectives"))
            links = ", ".join(f'<a href="#o{n.replace(".", "-")}">{n}</a>' for n in re.findall(r"\d\.\d", objs))
            pairs.append(f'<div class="pair"><h3>{inline(title)}<small>Objectives {links}</small><small>Read: {cited(bad, good)}</small></h3><p class="bad">{inline(bad)}</p><p class="good">{inline(good)}</p></div>')
        out.append(f'<div class="layer"><h2>{name}</h2>{"".join(pairs)}</div>')
    return f"""<section id="patterns"><div class="wrap"><div class="dhead"><h1>Best practices and anti-patterns</h1><p>Eighteen designs you will meet in a review, each with the reason it fails and the design that replaces it.</p></div>
{figure("arch")}
<div class="sect"><h2>Remove a control and see what happens</h2><p>Claude proposes three calls: read an order, refund it, close the account. The reply to the refund gets lost. Switch off the gate or the key and run it again.</p>
<iframe id="machine" data-src="machine.html" title="Isometric machine: a tool call passes a gate and a tool"></iframe></div>
{"".join(out)}</div></section>"""


SKILLS = [
    ("ccar-p-learn", "Study coach", "Teaches one objective at a time, runs its recipe and asks you to defend the answer.", "“Teach me 3.8”"),
    ("ccar-p-tracker", "Progress tracker", "Keeps the record: what is done, what you missed and what to do next.", "“How am I doing?”"),
    ("ccar-p", "Architect", "Designs and reviews real systems built on Claude, and writes decision records.", "“Review this agent design”"),
]


def skills_section():
    files = lambda name: f"{REPO}/tree/main/skills/{name}"

    def asks(head, rows):
        return (f'<div class="scroll"><table class="stack"><thead><tr><th>You say</th><th>{head}</th></tr></thead><tbody>'
                + "".join(f"<tr><td>“{a}”</td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table></div>")

    def steps(*items):
        return '<ol class="steps">' + "".join(f"<li>{i}</li>" for i in items) + "</ol>"

    compare = "".join(f'<tr><td><a href="#skill-{n}">{t}</a><br><code>{n}</code></td><td>{when}</td><td>{keeps}</td><td>{where}</td></tr>' for (n, t, _, _), (when, keeps, where) in zip(SKILLS, [
        ("You want to learn or be quizzed", "Your progress, between sessions", "Claude Code and the Claude app"),
        ("You want to know or record where you stand", "The same progress file", "Claude Code and the Claude app"),
        ("You design, review or document a real system", "Decision records in your project", "Claude Code and the Claude app")]))
    learn = asks("What happens", [
        ("Teach me CCAR-P", "It asks for your exam date and offers the 14-question diagnostic, then starts where you are weakest."),
        ("Teach me 3.8", "Explanation, your prediction, the recipe, then one question to defend."),
        ("Quiz me on domain 3", "One question at a time. A script shows it without the answer and grades your reply."),
        ("Give me the hard scenarios", "The 14 cases in which every option sounds reasonable, with a score at the end."),
        ("What should I study today?", "The steps of your day in the 7-day plan, and the check before you move on.")])
    track = asks("What you get", [
        ("How am I doing?", "Progress for each domain, weighted as in the exam, with missed questions and days left."),
        ("What should I do next?", "The three objectives that add most. A missed question moves its objective up."),
        ("I finished 3.8", "It asks for the evidence, then marks the stage."),
        ("My exam is on 15 January", "It stores the date and counts down."),
        ("Copy my progress to the website", 'One line to paste in the <a href="#lab">Lab</a>. The other direction works too.')])
    work = asks("What you get", [
        ("Design a Claude assistant that answers policy questions for 2,000 branch staff", "The simplest design that meets your constraints, what it costs and which options lost."),
        ("Review this agent design before we go live", "Findings ranked by exposure, each with its smallest fix."),
        ("Should we run this on Bedrock or on the Claude API?", "One choice, why the other lost, and what would change it."),
        ("Why did our Claude bill double this month?", "The first broken layer, the evidence and how to confirm the fix."),
        ("Write an ADR for this decision", "A numbered decision record in your project, checked for gaps.")])
    return f"""<section id="skills"><div class="wrap"><p><a href="#plan">Back to the overview</a></p><div class="dhead"><h1>Three skills</h1><p>A skill is a folder of instructions that Claude opens when your request needs it. These three carry the knowledge of this guide into your own work with Claude.</p></div>
<div class="sect"><h2>Which one does what</h2><div class="scroll"><table class="stack"><thead><tr><th>Skill</th><th>Use it when</th><th>What it keeps</th><th>Works in</th></tr></thead><tbody>{compare}</tbody></table></div>
<p>You don't have to name a skill. Claude picks the one that fits what you ask.</p></div>
<div class="sect"><h2>Install</h2><div class="split"><div><h3>All three, in Claude Code</h3><p>Paste in your terminal, then start Claude Code.</p>{CONNECT}<p>Update later with <code>claude plugin marketplace update ccar-p-field-guide</code>, and then <code>claude plugin update ccar-p@ccar-p-field-guide</code>.</p></div>
<div><h3>One skill, or another coding agent</h3><p>Replace the last word with the skill that you want.</p><div class="code"><button type="button" data-copy>Copy</button><pre>npx skills add ShasankDave/ccar-p-field-guide --skill ccar-p-learn</pre></div>
</div></div>
<h3 style="margin-top:30px">In the Claude app</h3><p>Download a file, then upload it where you manage your skills. Your organization may have to allow that.</p><p class="btns">{"".join(f'<a class="go" href="{SITE}{n}.skill" download>{t}</a>' for n, t, _, _ in SKILLS)}</p>
<p>The app may start each chat with an empty folder. So the coach gives you a <b>save code</b> at the end of a session. Paste it into your next chat and you continue where you were.</p></div>
<div class="sect" id="skill-ccar-p-learn"><h2>Study coach</h2><p><code>ccar-p-learn</code> takes you through all 39 objectives. It doesn't read the notes aloud. It makes you choose, predict and defend, because that is what the exam asks.</p>{learn}
<h3 style="margin-top:26px">How one objective goes</h3>{steps("It explains the idea in plain words, with an example from your own work.", "You say it back. That earns <b>read</b>.", "You predict what the recipe shows, and it runs the recipe. A pass earns <b>lab</b>.", "You answer a question and say why another option loses. That earns <b>defend</b>.")}
<p><b>Comes with</b> the notes, 39 recipes and 96 practice questions, so you don't need a copy of the repository. {link("See its files", files("ccar-p-learn"))}.</p></div>
<div class="sect" id="skill-ccar-p-tracker"><h2>Progress tracker</h2><p><code>ccar-p-tracker</code> is the short version: no lessons, only your record. Use it for a quick look or to note what you did elsewhere.</p>{track}
<p><b>Where the record is.</b> In <code>~/.ccar-p/progress.json</code> on your computer, or in <code>ccar-p-progress.json</code> if your folder has that file. The coach uses the same file. In the Claude app, a save code carries it to your next chat. Nothing is sent to this website.</p>
<p><b>What the percentage means.</b> How much of the exam's content you have read, run and defended. It doesn't predict your score. {link("See its files", files("ccar-p-tracker"))}.</p></div>
<div class="sect" id="skill-ccar-p"><h2>Architect</h2><p><code>ccar-p</code> lets Claude work as a solution architect. It finds the constraint that decides, picks the simplest design that meets it and says what that design costs.</p>{work}
<h3 style="margin-top:26px">How it writes a decision record</h3>{steps("It creates the next numbered file in <code>docs/adr</code>, or in the folder that your project already uses.", "It fills in the constraints of each stakeholder, the rejected options, the evidence and the risks. What it doesn't know stays marked as TODO.", 'A script looks for risks without an owner, percentages without a margin and promises such as "it won\'t hallucinate".', 'The record stays "proposed" until you say who accepted it.')}
<p><b>Comes with</b> eight reference files, a calculator for cost, latency, caching and test noise, and templates for reviews and records. See {link("a finished example", files("ccar-p").replace("/tree/", "/blob/") + "/references/example-adr.md")}, with an invented company and invented figures, or {link("all its files", files("ccar-p"))}.</p></div>
<div class="sect"><h2>What they won't do</h2><p>They aren't certified and don't speak for Anthropic. The architect advises and people decide, and it won't declare a system compliant. The coach never presents its questions as real exam items. The facts date from December 2026, so check prices, limits and features on the linked pages.</p></div></div></section>"""


def skill_file(name):
    """A skill as one file to download. Stored without compression and with a fixed date, so a rebuild gives the same bytes."""
    folder, out = ROOT / "skills" / name, io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
            info = zipfile.ZipInfo(name + "/" + path.relative_to(folder).as_posix(), (2026, 12, 18, 0, 0, 0))
            info.external_attr = 0o644 << 16
            z.writestr(info, path.read_bytes())
    return out.getvalue()


def lab_section(domains):
    meters = "".join(f'<span>{d["id"][1]}. {SHORT[d["id"]]}, {d["weight"]}%</span><div class="bar" data-meter="{d["id"]}"><i style="width:0"></i></div><span data-pct="{d["id"]}">0%</span>' for d in domains)
    scope = '<option value="all">All domains</option>' + "".join(f'<option value="{d["id"]}">{d["id"][1]}. {SHORT[d["id"]]}</option>' for d in domains)
    rows = "".join(f'<tr><td><a href="#o{o["id"].replace(".", "-")}">{o["id"]}</a></td><td><code>{o["file"]}</code></td><td>{inline(o["recipe_text"].partition(" Then try:")[0])}</td></tr>'
                   for d in domains for o in d["objectives"])
    return f"""<section id="lab"><div class="wrap"><div class="dhead"><h1>Lab</h1><p>Run the recipes, test yourself and keep score. The study coach does the same inside Claude Code.</p></div>
<div class="sect"><h2>Your progress</h2><p id="overall"></p><div class="meter">{meters}</div><h3>Do next</h3><ol class="steps" id="next"></ol></div>
<div class="sect"><h2>Drill</h2><div class="drill"><div class="btns"><label>Draw from <select id="scope" style="min-height:44px;padding:0 10px;background:var(--bg);border:1px solid var(--ink);font-size:16px">{scope}</select></label></div>
<p class="q" id="q"></p><div class="btns"><button type="button" id="show">Show the answer</button></div>
<div id="back" hidden><p id="a"></p><p style="margin:14px 0">From <a id="about" href="#lab"></a></p><div class="btns"><button type="button" id="knew">I had it</button><button type="button" id="missed">I missed it</button></div></div></div>
<p>These are original practice questions, not exam items. A missed question comes up more often and clears "Can defend it".</p></div>
<div class="sect"><h2>Run the recipes</h2><p>In the notes, open any recipe and press "Edit and run" to change and run it in this page. On your computer you need Python 3.9 or later and nothing else. Every recipe runs offline, checks its own result and exits with an error if a check fails.</p>
<div class="code"><button type="button" data-copy>Copy</button><pre>cd ccar-p-field-guide
python recipes/r3_8_reliability.py   # one recipe
python recipes/run_all.py            # all {sum(len(d["objectives"]) for d in domains)}
python recipes/run_all.py 3          # one domain</pre></div>
<p>Two recipes (2.3 and 5.2) can also send their request to Claude. Install the <code>anthropic</code> package, set <code>ANTHROPIC_API_KEY</code> and add <code>--live</code>. That uses paid tokens.</p>
<details class="more"><summary>All recipes</summary><div class="body"><table><thead><tr><th>No.</th><th>File</th><th>What you build</th></tr></thead><tbody>{rows}</tbody></table></div></details></div>
<div class="sect"><h2>Learn inside Claude Code</h2><p>The <a href="#skill-ccar-p-learn"><code>ccar-p-learn</code></a> skill is a study coach. It explains an objective, lets you predict and run its recipe, asks one question at a time and remembers where you were. Paste these in your terminal:</p>
{CONNECT}
<p>Then start Claude Code and say "teach me CCAR-P", "quiz me on domain 3" or "what should I study today?" The notes, recipes and questions come with it, so you don't need a copy of the repository.</p>
<p>Using another coding agent? Run <code>npx skills add ShasankDave/ccar-p-field-guide --skill ccar-p-learn</code>. The <a href="#skills">skills page</a> explains all three skills.</p></div>
<div class="sect"><h2>Move your progress</h2><p>This page keeps progress in this browser only. Save it as a file and ask the study coach to import it, or paste the coach's export here.</p>
<div class="split" style="margin-top:14px"><div><label for="export">Progress from this page</label><textarea id="export" readonly></textarea><div class="btns"><button type="button" data-copy="#export">Copy progress</button><button type="button" id="reset">Clear progress</button></div></div>
<div><label for="import">Progress from the skill</label><textarea id="import" placeholder='{{"version":1,"exam":"CCAR-P", …'></textarea><div class="btns"><button type="button" id="load">Load progress</button></div><p id="said" role="status"></p></div></div></div></div></section>"""


def week_section(domains):
    days = json.loads((ROOT / "content/week.json").read_text())
    links = {"foundations": "Foundations", "mock": "Mock exam", "lab": "Lab", "architectures": "Architectures", "patterns": "Patterns", "sources": "Sources", "week": "Exam day"}
    out = []
    for n, day in enumerate(days):
        steps = "".join(
            f'<li><label class="tick"><input type="checkbox" data-w="{n}-{i}" aria-label="Done: {html.escape(text)}"></label><span class="min">{minutes} min</span><span>{inline(text)} <a href="#{"exam-day" if to == "week" else to}">{links.get(to) or ("Domain " + to[1] if len(to) == 2 else to[1:].replace("-", "."))}</a></span></li>'
            for i, (minutes, text, to) in enumerate(day["blocks"]))
        total = sum(b[0] for b in day["blocks"])
        out.append(f'<details class="day"{" open" if n == 0 else ""}><summary><span class="n">Day {n + 1}</span><span><b>{inline(day["title"])}</b><small class="date"></small></span><span class="hrs">{total // 60} h {total % 60:02d} min<small class="left"></small></span></summary><div class="body"><ol class="todo">{steps}</ol><p class="gate"><b>Before you move on.</b> {inline(day["gate"])}</p></div></details>')
    hours = round(sum(b[0] for d in days for b in d["blocks"]) / 60)
    return f"""<section id="week"><div class="wrap"><div class="dhead"><h1>Seven days to exam-ready</h1><p>About {hours} hours in total, with the two heaviest domains first. It ends with a full mock and an honest go or no-go.</p></div>
<div class="rule" style="margin-top:28px"><h3>Is a week enough for you?</h3><p>{inline("This is a review sprint for people who already build with Claude. The guide recommends three or more years in architecture or platform work and at least six months with Claude in production, and it treats the Foundations scope as known. Foundations itself is recommended, not required. If that isn't you yet, take two days for each day here. No plan can promise a pass. [guide]")}</p></div>
<div class="btns" style="margin:28px 0 10px;align-items:center"><label for="week-start">Start on</label><input type="date" id="week-start" class="field"><button type="button" id="week-today">Start today</button></div><p id="week-line" role="status"></p>
<div class="days">{"".join(out)}</div>
<div class="sect" id="exam-day"><h2>Exam day</h2><ul class="know"><li>{inline("Bring a valid, unexpired photo ID from your government. The name must match your registration exactly. [guide]")}</li><li>{inline("Online, clear the desk: no notes, phone, watch, headphones or second screen, and stay in view of the camera. [guide]")}</li><li>{inline("You have 120 minutes for 70 questions, about 1 minute 40 each. Flag the hard ones and come back. [guide]")}</li><li>{inline("Ten of the 70 questions don't count, and nobody tells you which. If one seems strange, answer it and move on. [guide]")}</li><li>{inline("Need to move the exam? The deadline is 1 hour before an online exam and 48 hours before one at a test center. [guide]")}</li><li>{inline("Each question says how many answers to select. Count them before you move on. [guide]")}</li><li>{inline("The guide doesn't say whether blanks are penalized. Read the instructions on screen, and leave none unless they tell you to. [guide]")}</li><li>{inline("If you fail, you wait 14 days before a second try and pay again. That is why day 6 has a no-go. [guide]")}</li></ul></div></div></section>"""


def mock_section(domains):
    count = sum("set" not in q for q in json.loads((ROOT / "content/questions.json").read_text()))
    quizzes = "".join(f'<button type="button" data-mock="{d["id"]}">{d["id"][1]}. {SHORT[d["id"]]}</button>' for d in domains)
    return f"""<section id="mock"><div class="wrap">
<div id="mock-start"><div class="dhead"><h1>Mock exam</h1><p>{count} original scenario questions, split across domains by exam weight and timed at the real exam's pace.</p></div>
<div class="choose"><div><h2>Diagnostic</h2><p>14 questions, 24 minutes. Two from each domain, to show where to start.</p><button type="button" class="go" data-mock="diagnostic">Start the diagnostic</button></div>
<div><h2>Full mock</h2><p>All {count} questions, {round(count * 120 / 70)} minutes. Save it for day 6. If you skip the quizzes below until then, only the 14 diagnostic questions repeat.</p><button type="button" class="go" data-mock="full">Start the full mock</button></div>
<div><h2>Missed questions</h2><p>Everything from objectives you have marked missed. A right answer clears one miss.</p><button type="button" class="go" data-mock="missed">Review missed questions</button></div></div>
<div class="choose sets"><div><h2>Foundations check</h2><p>12 questions, 21 minutes. Tests the knowledge the Professional exam takes for granted.</p><button type="button" class="go" data-mock="found">Start the check</button></div>
<div><h2>Artifact clinic</h2><p>10 questions, 17 minutes. Find the fault in a log, a config, a decision record or an eval result, as the guide advises you to practise.</p><button type="button" class="go" data-mock="artifact">Start the clinic</button></div>
<div><h2>Hard scenarios</h2><p>14 questions, 24 minutes. Longer cases in which every option sounds reasonable. Closest to the judgment that the exam asks for.</p><button type="button" class="go" data-mock="hard">Start the hard set</button></div></div>
<div class="sect"><h2>One domain</h2><div class="btns">{quizzes}</div><p>For after the full mock. These come from the same questions, so taking them first would inflate your mock score.</p><p id="mock-note" role="status"></p></div>
<div class="sect" id="mock-past-box" hidden><h2>Your results</h2><ul class="know" id="mock-past"></ul></div>
<p class="cap">Written for this guide from the official sources. They are not exam questions. Scores are plain percentages, and the real exam uses a scaled score.</p></div>
<div id="mock-run" hidden><div class="runbar"><h1 id="mock-title" tabindex="-1"></h1><span id="mock-time"></span></div>
<p class="q" id="mock-q"></p><pre id="mock-art" tabindex="0" hidden></pre><fieldset><legend id="mock-pick"></legend><div id="mock-options"></div></fieldset>
<div class="btns"><button type="button" id="mock-prev">Previous</button><button type="button" id="mock-next">Next</button><button type="button" id="mock-flag" aria-pressed="false">Flag</button><button type="button" class="go" id="mock-finish">Finish</button></div>
<div id="mock-strip" aria-label="Questions"></div><p id="mock-open" class="cap"></p></div>
<div id="mock-end" hidden><h1 id="mock-score" tabindex="-1"></h1><p id="mock-advice" style="margin:14px 0 28px"></p><div class="meter" id="mock-by"></div><div class="sect"><h2>Review</h2><div id="mock-review"></div><button type="button" class="go" id="mock-again">Back to all sets</button></div></div>
</div></section>"""


def plan_section(domains):
    by = {d["id"]: d for d in domains}

    def room(key):
        return f'<a class="room" href="#{key}" data-room="{key}"><b>{html.escape(SHORT[key] if key != "d2" else "Models and context")}</b><i>{WEIGHTS[key]}%</i></a>'

    columns = [["d3", "d1"], ["d4", "d5"], ["d2", "d7", "d6"]]
    plan = "".join(f'<div style="grid-template-rows:{" ".join(f"{WEIGHTS[k]}fr" for k in col)}">{"".join(room(k) for k in col)}</div>' for col in columns)
    dims = "".join(f"<span>{sum(WEIGHTS[k] for k in col)}%</span>" for col in columns)
    facts = [("Questions", "70, of which 60 score"), ("Time", "120 minutes"), ("To pass", "720 of 1,000"), ("Fee", "$175"),
             ("Valid for", "12 months"), ("Guide", "v1.1, 7 Dec 2026"), ("Objectives", str(sum(len(d["objectives"]) for d in domains))), ("Retake waits", "14, 30, 90 days")]
    delta = "".join(f'<span>{SHORT[k]}</span><div class="bar" style="width:{WEIGHTS[k] / 21 * 100:.1f}%;--o:{OLD[k] / WEIGHTS[k] * 100:.1f}%"></div><span>{OLD[k]}% to {WEIGHTS[k]}%</span>' if OLD[k] <= WEIGHTS[k]
                    else f'<span>{SHORT[k]}</span><div style="position:relative;width:{OLD[k] / 21 * 100:.1f}%;border-right:2px solid var(--ink);padding-block:3px;margin-block:-3px"><div class="bar" style="width:{WEIGHTS[k] / OLD[k] * 100:.1f}%;--o:-9999px;overflow:hidden"></div></div><span>{OLD[k]}% to {WEIGHTS[k]}%</span>' for k in WEIGHTS)
    return f"""<section id="plan" class="on"><div class="wrap"><div class="hero"><div><h1>CCAR-P field guide</h1>
<p>Study notes for Claude Certified Architect, Professional. All {sum(len(d["objectives"]) for d in domains)} objectives, with facts from official sources and a recipe you can run for each.</p>
<p>Each room is an exam domain, drawn to its weight. Rooms fill with yellow as you work through them.</p><p class="btns"><a class="cta" href="#week">Start the 7-day plan</a><a class="cta alt" href="#mock">Take the diagnostic</a></p>
<p>Official exam guides (PDF): {link("Professional, v1.1", SOURCES["guide"][1])} and {link("Foundations, v1.1", SOURCES["found"][1])}</p>
<p>Code, recipes and figures: {link("GitHub repository", REPO)}</p></div>
<div><div class="dims" aria-hidden="true">{dims}</div><div class="plan">{plan}</div></div></div>
<dl class="facts">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts)}</dl><p class="cap">{inline("From the exam guide. Some questions have more than one answer, and each says how many to pick. Check the official page before you book, because fees and policies change. [guide]")}</p>
<div class="sect" id="skill"><h2>Three skills that go with this guide</h2><p style="max-width:72ch">Study with Claude, keep your record and then put the knowledge to work. One install gives you all three.</p>
<div class="three">{"".join(f'<div><h3>{title}</h3><p><code>{name}</code></p><p>{short}</p><p class="say">{say}</p><p><a href="#skill-{name}">How it works</a></p></div>' for name, title, short, say in SKILLS)}</div>
<div class="split"><div><h3>Paste in your terminal, then start Claude Code</h3>{CONNECT}</div>
<div><h3>Or download them for the Claude app</h3><p class="btns">{"".join(f'<a class="cta alt" href="{SITE}{n}.skill" download>{t}</a>' for n, t, _, _ in SKILLS)}</p><p><a href="#skills">How to install and use them</a></p></div></div></div>
<div class="split"><div><h2>Integration grew, and handoff work was halved</h2><div class="delta">{delta}</div><p class="cap">Bars show the current weights. The black line marks version 1.0, as recorded by the community course, which still followed it on 18 December 2026. If your material uses the old weights, rebalance it.</p></div>
<div><h2>How to use this guide</h2><ol class="steps"><li>Open the largest room you know least about and read one objective.</li><li>Look at its recipe picture and say what it proves. Then open the code, press "Edit and run" and make the "then try" change.</li><li>Answer the check question aloud, with the reason each other option loses.</li><li>Drill in the <a href="#lab">Lab</a> until nothing is marked missed, then take the <a href="#mock">full mock</a>.</li></ol>
<p>Small numbers open the official page behind a fact, and "Go deeper" lists what to read next. Explanations, decision rules, questions and recipes are original study material built on those facts. They aren't exam content.</p></div></div>
<div class="sect" id="coverage"><h2>Is this all you need?</h2><p style="max-width:72ch">For the syllabus, yes. For passing, no site can promise that. Checked against both exam guides on 18 December 2026.</p>
<div class="scroll"><table class="stack"><thead><tr><th>What the guide asks for</th><th>Here</th><th>Where</th></tr></thead><tbody>
<tr><td>All 39 Professional objectives</td><td>Covered</td><td><a href="#d1">Domains 1 to 7</a></td></tr>
<tr><td>Agent architectures, behind objectives 1.3 and 1.4</td><td>Covered, each in motion</td><td><a href="#architectures">Architectures</a></td></tr>
<tr><td>Foundations scope, treated as known</td><td>Covered, as a primer</td><td><a href="#foundations">Foundations</a></td></tr>
<tr><td>Practice with diagrams, configs, logs and eval results</td><td>Covered</td><td><a href="#mock">Artifact clinic</a> and 39 recipes</td></tr>
<tr><td>Scenario judgment, where several options sound right</td><td>Covered, with original questions</td><td><a href="#mock">Full mock</a> and the hard scenarios</td></tr>
<tr><td>Anthropic API against Bedrock, Vertex AI and Foundry</td><td>Covered</td><td><a href="#o1-6">1.6</a> and <a href="#o5-5">5.5</a></td></tr>
<tr><td>The guide's own sample questions</td><td>Not copied</td><td><a href="{html.escape(SOURCES["guide"][1])}">Section 7 of the guide</a>, on day 7</td></tr>
<tr><td>Prices, limits and betas on the day you sit</td><td>May have changed</td><td><a href="#sources">Linked sources</a></td></tr>
<tr><td>Delivering a Claude system in production</td><td>Can't be replaced by reading</td><td>Your own work. The recipes help, but they are small.</td></tr>
</tbody></table></div></div></div></section>"""


def sources_section():
    items = "".join(f'<li id="s-{k}"><a href="{html.escape(url)}">{html.escape(title)}</a><span>{html.escape(note)}</span></li>' for k, (title, url, note) in SOURCES.items())
    return f"""<section id="sources"><div class="wrap"><div class="dhead"><h1>Sources</h1><p>Only Anthropic and Model Context Protocol material, read on 17 and 18 December 2026. Prices, limits and betas change, so follow the link before you rely on a number.</p></div><ol class="src">{items}</ol></div></section>"""


def build():
    domains = [parse_domain(k) for k in WEIGHTS]
    for d in domains:
        for o in d["objectives"]:
            o["output"] = run_recipe(o["file"])
    data = {"kit": (ROOT / "recipes/_kit.py").read_text(), "questions": json.loads((ROOT / "content/questions.json").read_text()),
            "domains": [{"id": d["id"], "name": SHORT[d["id"]], "weight": d["weight"]} for d in domains],
            "objectives": [{"id": o["id"], "domain": d["id"], "title": plain(o["title"]), "q": plain(o["q"]), "a": plain(o["a"]),
                            "share": round(d["weight"] / len(d["objectives"]), 2)} for d in domains for o in d["objectives"]]}
    def tabs(items):
        return "".join(f'<a href="#{k}">{t}</a>' for k, t in items)

    nav = (tabs([("plan", "Overview"), ("week", "7-day plan")])
           + f'<div class="drop"><button type="button" id="domains" aria-expanded="false" aria-controls="sub">Domains</button><div id="sub">{tabs((k, f"{k[1]}. {SHORT[k]}") for k in WEIGHTS)}</div></div>'
           + tabs([("foundations", "Foundations"), ("architectures", "Architectures"), ("patterns", "Patterns"), ("lab", "Lab"), ("mock", "Mock exam"), ("sources", "Sources")]))
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CCAR-P field guide</title>
<meta name="claude:search" content="Exam prep notes for Claude Certified Architect, Professional (CCAR-P), guide v1.1. Covers all 39 objectives in seven domains with official sources, runnable Python recipes, best practices and anti-patterns, a seven-day plan, timed mock exams, a drill and a progress tracker. Looks like an architect's floor plan in black, white and yellow.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap">
<style>
{(ROOT / "site/style.css").read_text()}{(ROOT / "shared/search.css").read_text()}</style></head><body>
<nav class="top" aria-label="Sections"><div class="wrap"><button type="button" id="menu" aria-expanded="false" aria-controls="links"><span id="here">Overview</span><span>Menu</span></button><div id="links">{nav}</div><button type="button" data-search aria-haspopup="dialog" aria-label="Search, shortcut slash"><span>Search</span></button></div></nav>
<main>{plan_section(domains)}
{week_section(domains)}
{chr(10).join(domain_section(d) for d in domains)}
{foundations_section()}
{architectures_section()}
{patterns_section()}
{lab_section(domains)}
{mock_section(domains)}
{skills_section()}
{sources_section()}</main>
<footer><div class="wrap"><p>An independent study guide. Not affiliated with or endorsed by Anthropic, and not a source of exam questions. {link("View the code on GitHub", REPO)}</p></div></footer>
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")}</script>
<script>
{(ROOT / "site/app.js").read_text()}</script>
<script>
{(ROOT / "site/practice.js").read_text()}</script>
<script>window.SEARCH = {{name:"the exam guide",tries:["prompt caching","3.8","hooks"],sets:[["Objective",".obj","h2"],["Foundations","#foundations .pair","h3"],["Architecture",".shape","h2"],["Pattern","#patterns .pair","h3"],["Exam fact","#plan .facts div","dt"],["Study day","#week .day","summary b"],["Help",".sect:not(#mock .sect):not(#lab details *)","h2"],["Source","#sources .src li","a"]]}};
{(ROOT / "shared/search.js").read_text()}</script></body></html>
"""
    reference = {"exam": "CCAR-P", "guide": "1.1", "domains": [{"id": d["id"], "title": plain(d["title"]), "weight": d["weight"]} for d in domains],
                 "week": json.loads((ROOT / "content/week.json").read_text()),
                 "objectives": [{"id": o["id"], "domain": d["id"], "title": plain(o["title"]), "asks": plain(o["asks"]), "recipe": f"recipes/{o['file']}",
                                 "question": plain(o["q"]), "answer": plain(o["a"])} for d in domains for o in d["objectives"]]}
    return {"docs/index.html": page, "docs/.nojekyll": "", "recipes/README.md": gallery(domains),
            **architect.references(domains, architectures()[1], PATHS, (ROOT / "content/patterns.md").read_text(), SOURCES),
            **architect.lessons(domains, architectures()[1], PATHS, (ROOT / "content/foundations.md").read_text(), READING, SOURCES),
            **{f"skills/ccar-p-learn/recipes/{p.name}": p.read_text() for p in sorted((ROOT / "recipes").glob("*.py")) if p.name != "run_all.py"},
            "skills/ccar-p-learn/references/questions.json": "[\n" + ",\n".join(json.dumps({"id": n, **q}, ensure_ascii=False) for n, q in enumerate(data["questions"], 1)) + "\n]\n",
            **{f"skills/{name}/references/objectives.json": json.dumps(reference, indent=1, ensure_ascii=False) + "\n" for name in ("ccar-p-learn", "ccar-p-tracker")},
            "skills/ccar-p-tracker/scripts/tracker.py": (ROOT / "skills/ccar-p-learn/scripts/learn.py").read_text()}


if __name__ == "__main__":
    files = {name: text.encode() for name, text in build().items()}
    for name, text in files.items():  # the skill files contain these, so they are written first
        if "--check" not in sys.argv:
            (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / name).write_bytes(text)
    packages = {f"docs/{name}.skill": skill_file(name) for name, *_ in SKILLS}
    files |= packages
    if "--check" in sys.argv:
        stale = [n for n, data in files.items() if not (ROOT / n).exists() or (ROOT / n).read_bytes() != data]
        if stale:
            raise SystemExit(f"out of date, run python build.py: {', '.join(stale)}")
        print("docs/ is up to date")
    else:
        for name, data in packages.items():
            (ROOT / name).write_bytes(data)
        print(f"wrote {len(files)} files, index.html is {len(files['docs/index.html']) // 1024} KB")
