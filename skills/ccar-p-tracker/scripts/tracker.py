#!/usr/bin/env python3
"""Track CCAR-P study progress in ccar-p-progress.json. Standard library only.

The file has the same shape as the field guide's Lab page, so progress moves both ways.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys

REFERENCE = json.loads((pathlib.Path(__file__).parent.parent / "references/objectives.json").read_text(encoding="utf-8"))
OBJECTIVES = {o["id"]: o for o in REFERENCE["objectives"]}
STAGES = ("read", "lab", "defend")
NEXT_STEP = {"read": "read the notes", "lab": "run the recipe", "defend": "answer its question aloud and defend it"}


def clean(data):
    """Keep known objectives and well-typed values. Raise ValueError for anything else."""
    if not isinstance(data, dict) or data.get("exam") != "CCAR-P" or not isinstance(data.get("objectives"), dict):
        raise ValueError("this is not a CCAR-P progress file")
    out = {"version": 1, "exam": "CCAR-P", "guide": REFERENCE["guide"], "objectives": {}}
    for key, v in data["objectives"].items():
        if key not in OBJECTIVES or not isinstance(v, dict):
            continue
        missed, updated = v.get("missed", 0), v.get("updated", "")
        out["objectives"][key] = {
            **{s: v.get(s) is True for s in STAGES},
            "missed": missed if isinstance(missed, int) and not isinstance(missed, bool) and missed > 0 else 0,
            "updated": updated if isinstance(updated, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", updated) else today(),
        }
    return out


def today():
    return datetime.date.today().isoformat()


def load(path):
    if not path.exists():
        return clean({"exam": "CCAR-P", "objectives": {}})
    try:
        return clean(json.loads(path.read_text(encoding="utf-8")))
    except ValueError as error:
        sys.exit(f"{path}: {error}. The file was not changed.")


def save(path, progress):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(progress, indent=1) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def entry(progress, key):
    item = progress["objectives"].setdefault(key, {"read": False, "lab": False, "defend": False, "missed": 0})
    item["updated"] = today()
    return item


def share(progress, keys):
    return sum(progress["objectives"].get(k, {}).get(s, False) for k in keys for s in STAGES) / (3 * len(keys))


def by_domain():
    return [(d, [k for k, o in OBJECTIVES.items() if o["domain"] == d["id"]]) for d in REFERENCE["domains"]]


def ranked(progress):
    """Unfinished or missed objectives, most valuable first."""
    rows = []
    for d, keys in by_domain():
        for k in keys:
            p = progress["objectives"].get(k, {})
            left = next((s for s in STAGES if not p.get(s)), None)
            missed = p.get("missed", 0)
            if left or missed:
                score = d["weight"] / len(keys) * (1 + missed) * (1 if left else 0.5)
                rows.append((score, k, NEXT_STEP[left] if left else "review the missed question"))
    return sorted(rows, key=lambda r: (-r[0], r[1]))


def find_repo(given):
    starts = [pathlib.Path(given)] if given else [pathlib.Path.cwd(), *pathlib.Path.cwd().parents, *pathlib.Path(__file__).resolve().parents]
    for folder in starts:
        if (folder / "recipes/_kit.py").exists() and (folder / "content/d1.md").exists():
            return folder.resolve()
    sys.exit("Can't find the ccar-p-field-guide repository. Run this inside a clone of it, or pass --repo PATH.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=pathlib.Path, default=pathlib.Path("ccar-p-progress.json"))
    parser.add_argument("--repo", help="path to a clone of ccar-p-field-guide, for lab")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="progress by domain")
    sub.add_parser("next", help="the three best objectives to study now")
    sub.add_parser("export", help="print progress to paste into the Lab page")
    sub.add_parser("day", help="one day of the seven-day plan").add_argument("number", type=int, choices=range(1, 8))
    for name, text in (("show", "what the objective asks"), ("question", "its practice question"), ("answer", "the answer"),
                       ("read", "mark the notes as read"), ("lab", "run the recipe, and mark it only if it passes"),
                       ("defend", "mark as defended"), ("missed", "record a missed question")):
        sub.add_parser(name, help=text).add_argument("objective", choices=list(OBJECTIVES), metavar="objective")
    sub.add_parser("import", help="load progress copied from the Lab page").add_argument("source", help="a file, or - for standard input")
    args = parser.parse_args()
    progress, key = load(args.file), getattr(args, "objective", None)

    if args.command == "status":
        total = 0
        for d, keys in by_domain():
            part = share(progress, keys)
            total += d["weight"] * part
            print(f"{d['id'][1]}. {d['title'][:52]:<52} {d['weight']:>3}%  {'#' * round(part * 20):<20} {part:>4.0%}")
        missed = [k for k, p in progress["objectives"].items() if p["missed"]]
        print(f"\n{total:.0f}% of the blueprint covered, weighted by domain. This measures study, not the chance of passing.")
        if missed:
            print("Missed questions to review: " + ", ".join(sorted(missed)))
    elif args.command == "next":
        for _, k, step in ranked(progress)[:3]:
            print(f"{k} {OBJECTIVES[k]['title']}: {step}")
        if not ranked(progress):
            print("Everything is read, run and defended. Take the official sample questions next.")
    elif args.command == "export":
        print(json.dumps(progress, separators=(",", ":")))
    elif args.command == "day":
        day = REFERENCE["week"][args.number - 1]
        print(f"Day {args.number}: {day['title']} ({sum(b[0] for b in day['blocks'])} minutes)")
        for minutes, step, _ in day["blocks"]:
            print(f"  {minutes:>3} min  {step}")
        print(f"Before you move on: {day['gate']}")
        waiting = [f"{k} ({step})" for _, k, step in ranked(progress) if OBJECTIVES[k]["domain"] in day["domains"]]
        if waiting:
            print("Open objectives: " + ", ".join(waiting))
    elif args.command == "show":
        o = OBJECTIVES[key]
        print(f"{key} {o['title']}\n{o['asks']}\nNotes: content/{o['domain']}.md\nRecipe: {o['recipe']}")
    elif args.command in ("question", "answer"):
        print(OBJECTIVES[key][args.command])
    elif args.command == "import":
        raw = sys.stdin.read() if args.source == "-" else pathlib.Path(args.source).read_text(encoding="utf-8")
        try:
            progress = clean(json.loads(raw))
        except ValueError as error:
            sys.exit(f"Nothing imported: {error}")
        save(args.file, progress)
        print(f"Imported {len(progress['objectives'])} objectives into {args.file}")
    elif args.command == "lab":
        path = find_repo(args.repo) / OBJECTIVES[key]["recipe"]
        done = subprocess.run([sys.executable, path.name], cwd=path.parent)
        if done.returncode:
            sys.exit(f"\n{path.name} failed, so {key} is not marked.")
        entry(progress, key)["lab"] = True
        save(args.file, progress)
        print(f"\n{key}: recipe run")
    else:
        item = entry(progress, key)
        if args.command == "missed":
            item["missed"] += 1
            item["defend"] = False
        else:
            item[args.command] = True
            if args.command == "defend" and item["missed"]:
                item["missed"] -= 1
        save(args.file, progress)
        print(f"{key}: " + ", ".join(f"{s} {'yes' if item[s] else 'no'}" for s in STAGES) + f", missed {item['missed']}")


if __name__ == "__main__":
    main()
