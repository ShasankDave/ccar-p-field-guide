#!/usr/bin/env python3
"""Create, check and list architecture decision records. Standard library only.

adr.py new "Title" [--dir docs/adr]     next number, from the template, never overwrites
adr.py check FILE [FILE ...]            find gaps, missing owners and false certainty
adr.py index [--dir docs/adr]           write README.md with a list of all records
"""
import argparse
import datetime
import pathlib
import re
import sys

SECTIONS = ["Context", "Constraints", "Options", "Decision", "Consequences", "Evidence", "Residual risks", "Strongest argument against", "Review"]
STATUS = ("proposed", "accepted", "rejected", "deprecated", "superseded")
CERTAIN = re.compile(r"(?:won't|will not|never|cannot|can't) (?:hallucinat\w*|make mistakes|fail)|will never|100% (?:accura\w+|correct|safe|secure)|guarantees? (?:correct|accurate)\w*|eliminates? (?:errors|risk|hallucinations?)|always (?:correct|right|accurate)", re.I)
TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "assets/adr.md"


def records(folder):
    return sorted(p for p in pathlib.Path(folder).glob("*.md") if re.match(r"\d{4}-", p.name))


def new(title, folder):
    title = " ".join(title.split())
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60].strip("-")
    if not slug:
        raise SystemExit("give the record a title with letters or digits")
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    number = f"{max((int(p.name[:4]) for p in records(folder)), default=0) + 1:04d}"
    path = folder / f"{number}-{slug}.md"
    text = TEMPLATE.read_text(encoding="utf-8")
    for key, value in (("number", number), ("date", datetime.date.today().isoformat()), ("title", title)):
        text = text.replace("{" + key + "}", value)
    with open(path, "x", encoding="utf-8") as f:
        f.write(text)
    print(path)


def table(text):
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]] for line in text.splitlines() if line.strip().startswith("|")]
    return (rows[0], rows[2:]) if len(rows) > 2 else ([], [])


def check(text):
    found, parts = [], {m[1].strip(): m[2] for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", text, re.M | re.S)}
    for name in SECTIONS:
        if name not in parts:
            found.append(f"missing section: {name}")
        elif not parts[name].strip():
            found.append(f"empty section: {name}")
    todo = len(re.findall(r"\bTODO\b", text))
    if todo:
        found.append(f"{todo} places still say TODO")
    status = re.search(r"^- Status: *(\w+)", text, re.M)
    if not status or status[1].lower() not in STATUS:
        found.append("status must be one of: " + ", ".join(STATUS))
    if not re.search(r"^- Date: *\d{4}-\d\d-\d\d", text, re.M):
        found.append("no date in the form YYYY-MM-DD")
    _, options = table(parts.get("Options", ""))
    if len(options) < 2:
        found.append("fewer than two options: say what was rejected and why")
    _, limits = table(parts.get("Constraints", ""))
    if not limits:
        found.append("no stakeholder constraints")
    head, risks = table(parts.get("Residual risks", ""))
    owner = next((i for i, h in enumerate(head) if h.lower() == "owner"), None)
    if not risks or owner is None:
        found.append("no residual risks with an owner")
    else:
        found += [f"risk without an owner: {r[0]}" for r in risks if len(r) <= owner or r[owner].lower() in ("", "-", "tbd", "unknown", "?")]
    evidence = parts.get("Evidence", "")
    if re.search(r"\d+(?:\.\d+)?%", evidence) and not re.search(r"noise|margin|\+/-|±|interval", evidence, re.I):
        found.append("a percentage in Evidence has no margin: give cases, trials and the noise floor")
    if parts.get("Review") and not re.search(r"20\d\d|\bwhen\b|\bif\b", parts["Review"], re.I):
        found.append("Review names no date and no event")
    found += [f'false certainty: "{m[0]}"' for m in CERTAIN.finditer(text)]
    return found


def index(folder):
    lines = ["# Architecture decision records", "", "| No. | Decision | Status | Date |", "|---|---|---|---|"]
    for p in records(folder):
        text = p.read_text(encoding="utf-8")
        get = lambda pattern: (re.search(pattern, text, re.M) or ["", "?"])[1].strip()
        title = re.sub(r"^ADR-\d+: *", "", get(r"^# (.+)$")).replace("|", "\\|")
        lines.append(f"| {p.name[:4]} | [{title}]({p.name}) | {get(r'^- Status: *(.+)$')} | {get(r'^- Date: *(.+)$')} |")
    out = pathlib.Path(folder) / "README.md"
    if out.exists() and not out.read_text(encoding="utf-8").startswith(lines[0]):
        raise SystemExit(f"{out} was not written by this script, so it is left alone")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{out}: {len(lines) - 4} records")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    n = s.add_parser("new"); n.add_argument("title"); n.add_argument("--dir", default="docs/adr")
    c = s.add_parser("check"); c.add_argument("files", nargs="+")
    i = s.add_parser("index"); i.add_argument("--dir", default="docs/adr")
    a = p.parse_args()
    if a.cmd == "new":
        new(a.title, a.dir)
    elif a.cmd == "index":
        index(a.dir)
    else:
        bad = 0
        for name in a.files:
            found = check(pathlib.Path(name).read_text(encoding="utf-8"))
            bad += bool(found)
            print(f"{name}: " + ("passes" if not found else f"{len(found)} to fix"))
            for line in found:
                print(f"  - {line}")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
