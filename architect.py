"""References of the ccar-p skill, built from the same notes as the website. build.py writes them."""
import re

EXAM = [  # wording that only makes sense to someone who studies for the exam
    (" The exam wants the reason for each rejection, so always name the limit that a tier breaks.", " Always name the limit that a tier breaks."),
    ("The exam looks for two weaknesses.", "Look for two weaknesses."),
    ("The guide's own sample settles the principle: gate", "Gate"),
    (", which is the point of the guide's payment sample", ""),
    ("The guide names five kinds of value", "Five kinds of value"),
    ("Name what you trade. The guide lists latency", "Name what you trade: latency"),
]
FILES = {
    "design": ("Solution design", ["d1"]), "models-context": ("Models, prompts and context", ["d2"]),
    "integration": ("Integration", ["d3"]), "evaluation": ("Evaluation and optimization", ["d4"]),
    "governance": ("Safety, risk and compliance", ["d5"]),
    "delivery": ("Commitments, decision records, handoff and Claude Code", ["d6", "d7"]),
}


def finish(title, intro, body, sources):
    for old, new in EXAM:
        body = body.replace(old, new)
    keys = list(dict.fromkeys(k for k in re.findall(r"\[([a-z]+)\]", body) if k in sources))
    listed = "\n".join(f"- [{k}] {sources[k][0]}: {sources[k][1]}" for k in keys)
    return (f"# {title}\n\n{intro}\n\n{body}\n\n## Sources\n\nMarks such as [{keys[0]}] point to these pages. "
            f"Lines without a mark are design judgment, not statements by Anthropic.\n\n{listed}\n")


def objective(o):
    facts = "\n".join("- " + k for k in o["know"])
    return f"## {o['title']}\n\n{o['idea']}\n\n**Decide.** {o['decide']}\n\n**Do.** {o['do']}\n\n**Avoid.** {o['avoid']}\n\n**Facts (December 2026).**\n{facts}"


def shape(a, paths):
    points = "\n\n".join(f"**{t}.** {a[t]}" for t in ("How it works", "Example", "Use it when", "Choose another when", "How it breaks"))
    return f"## {a['name']}\n\n{a['what']}\n\n{points}\n\n**Who decides the path.** {paths[a['Path']]}\n\n**What you pay.** {a['Cost']}"


def references(domains, shapes, paths, patterns, sources):
    out, of = {}, {d["id"]: d["objectives"] for d in domains}
    for name, (title, keys) in FILES.items():
        objectives = [o for k in keys for o in of[k]]
        out[name] = finish(title, "Contents: " + "; ".join(o["title"] for o in objectives) + ".", "\n\n".join(map(objective, objectives)), sources)
    out["architectures"] = finish("Agent architectures", "Seven shapes, from one call to a team of agents. Start at the top and move down only when the simpler shape fails a test that you can measure. They combine: a router can send one kind of request to a chain and another to an agent.",
                                  "\n\n".join(shape(a, paths) for a in shapes), sources)
    layers = [x for x in re.split(r"^## ", patterns, flags=re.M)[1:] if "### " in x]
    body = re.sub(r"\n{3,}", "\n\n", re.sub(r"\*\*Objectives\.\*\* .*\n?", "", "## " + "\n## ".join(layers))).strip()
    out["antipatterns"] = finish("Anti-patterns to look for in a review", "Compare the design with each pair. Report only those that apply, with the consequence for this system.", body, sources)
    return {f"skills/ccar-p/references/{name}.md": text for name, text in out.items()}


def lesson_file(title, body, reading, sources):
    """Notes for the study skill: the same text as the website, with addresses in place of numbers."""
    keys = list(dict.fromkeys(k for k in re.findall(r"\[([a-z]+)\]", body) if k in sources))
    listed = "\n".join(f"- [{k}] {sources[k][0]}: {sources[k][1]}" for k in keys)
    return f"# {title}\n\n{body.strip()}\n\n## Sources\n\nMarks such as [{keys[0]}] point to these pages. Explanations, decision rules and examples are original study material.\n\n{listed}\n"


def lessons(domains, shapes, paths, foundations, reading, sources):
    def more(key):
        return "**Go deeper.**\n" + "\n".join(f"- {t}: {u}" + (f". {why}" if why else "") for t, u, why in reading[key])

    out = {}
    for d in domains:
        parts = []
        for o in d["objectives"]:
            facts = "\n".join("- " + k for k in o["know"])
            parts.append(f"## {o['id']} {o['title']}\n\n**In plain words.** {o['idea']}\n\n**For example.** {o['example']}\n\n**What the exam asks.** {o['asks']}\n\n**Facts to know.**\n{facts}\n\n"
                         f"**How to decide.** {o['decide']}\n\n**Best practice.** {o['do']}\n\n**Anti-pattern.** {o['avoid']}\n\n**Recipe.** `{o['file']}`. {o['recipe_text']}\n\n{more(o['id'])}")
        out[d["id"]] = lesson_file(f"Domain {d['id'][1]}: {d['title']} ({d['weight']}%)", "\n\n".join(parts), reading, sources)
    out["architectures"] = lesson_file("Agent architectures", "\n\n".join(shape(a, paths) + "\n\n" + more("shape-" + a["id"]) for a in shapes), reading, sources)
    body = foundations.split("\n", 1)
    out["foundations"] = lesson_file(body[0].lstrip("# "), body[1], reading, sources)
    return {f"skills/ccar-p-learn/references/notes/{name}.md": text for name, text in out.items()}
