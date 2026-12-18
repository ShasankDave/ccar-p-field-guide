#!/usr/bin/env python3
"""Follow the CCAR-P field guide and keep study progress. Standard library only.

Progress is in ./ccar-p-progress.json if that file exists, and otherwise in ~/.ccar-p/progress.json.
`export` and `import` use the shape of the Lab page on the website, so progress moves both ways.
"""
import argparse
import base64
import datetime
import json
import os
import pathlib
import random
import re
import subprocess
import sys
import zlib

SKILL = pathlib.Path(__file__).resolve().parent.parent
REFERENCE = json.loads((SKILL / "references/objectives.json").read_text(encoding="utf-8"))
SITE = "https://shasankdave.github.io/ccar-p-field-guide/"
SETS = ("full", "diagnostic", "found", "artifact", "hard")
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
    # the skill's own part of the file. The website leaves it out.
    if isinstance(data.get("answers"), dict):
        out["answers"] = {k: v for k, v in data["answers"].items() if k.isdigit() and isinstance(v, bool)}
    if isinstance(data.get("day"), int) and 1 <= data["day"] <= 8:
        out["day"] = data["day"]
    if isinstance(data.get("exam_date"), str) and re.fullmatch(r"\d{4}-\d\d-\d\d", data["exam_date"]):
        out["exam_date"] = data["exam_date"]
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
    path.parent.mkdir(parents=True, exist_ok=True)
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


def progress_file():
    here = pathlib.Path("ccar-p-progress.json")
    return here if here.exists() else pathlib.Path.home() / ".ccar-p/progress.json"


def find(name):
    """A file of the study coach: here, in the coach beside this skill, or in a clone of the repository."""
    here = pathlib.Path.cwd()
    for folder in (SKILL, SKILL.parent / "ccar-p-learn", *(f / "skills/ccar-p-learn" for f in (here, *here.parents))):
        if (folder / name).exists():
            return folder / name
    sys.exit(f"{pathlib.Path(name).name} comes with the ccar-p-learn skill, which isn't installed beside this one. Nothing was recorded.")


def bank():
    return {q["id"]: q for q in json.loads(find("references/questions.json").read_text(encoding="utf-8"))}


def pack(progress):
    """Everything in one line of text, for a chat that can't keep files."""
    raw = json.dumps(progress, separators=(",", ":")).encode()
    return "CCARP1." + base64.urlsafe_b64encode(zlib.compress(raw, 9)).decode().rstrip("=")


def unpack(text):
    found = re.search(r"CCARP1\.([A-Za-z0-9_\-\s]+)", text)
    if not found:
        raise ValueError("this is not a save code")
    body = re.sub(r"\s", "", found[1])
    try:
        engine = zlib.decompressobj()
        raw = engine.decompress(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)), 200_000)
        if not engine.eof:
            raise ValueError
        return clean(json.loads(raw))
    except (ValueError, zlib.error):
        raise ValueError("the save code is incomplete or damaged") from None


def pool(questions, name):
    """The numbers in one set. `full` is the 60-question mock, `diagnostic` takes two objectives from each domain."""
    if name in ("found", "artifact", "hard"):
        return [n for n, q in questions.items() if q.get("set") == name]
    core = [n for n, q in questions.items() if "set" not in q]
    if name != "diagnostic":
        return core
    out = []
    for d in REFERENCE["domains"]:
        first = {}
        for n in core:
            if OBJECTIVES[questions[n]["o"]]["domain"] == d["id"]:
                first.setdefault(questions[n]["o"], n)
        picked = list(first.values())
        out += [picked[0], picked[len(picked) // 2]]
    return out


def options(q):
    """Letters for the options. The order is fixed for each question, so a reply can be graded later."""
    mixed = [*q["a"], *q["x"]]
    random.Random(q["id"] * 7919).shuffle(mixed)
    return dict(zip("ABCDEFGH", mixed))


def area(q):
    return OBJECTIVES[q["o"]]["domain"] if q["o"] in OBJECTIVES else "foundations"


def ask(progress, args):
    questions, done = bank(), progress.get("answers", {})
    if args.missed:
        numbers = [n for n in pool(questions, "full") + pool(questions, "hard") if progress["objectives"].get(questions[n]["o"], {}).get("missed")]
    else:
        numbers = [n for n in pool(questions, args.set) if not args.domain or area(questions[n]) == f"d{args.domain}"]
        if not numbers:
            sys.exit("No questions in that choice.")
        if not args.again:
            numbers = [n for n in numbers if str(n) not in done]
    if not numbers:
        print("Nothing left here. Use --again to repeat a set, or choose another one.")
        return
    q = questions[random.choice(numbers) if args.missed or args.again else numbers[0]]
    print(f"Question {q['id']} ({len(numbers)} left in this choice)\n")
    if q.get("art"):
        print(q["art"] + "\n")
    print(q["q"] + f"\nSelect {['one', 'two', 'three'][len(q['a']) - 1]}.\n")
    for letter, text in options(q).items():
        print(f"  {letter}. {text}")
    print(f"\nGrade the reply with: reply {q['id']} LETTER")


def reply(progress, args):
    questions = bank()
    if args.number not in questions:
        sys.exit(f"There is no question {args.number}.")
    q = questions[args.number]
    letters = options(q)
    given = set(re.findall(r"[A-Z]", args.letters.upper()))
    if not given or not given <= set(letters):
        sys.exit(f"Choose from {', '.join(letters)}. Nothing was recorded.")
    if len(given) != len(q["a"]):
        sys.exit(f"This question needs {len(q['a'])} letter(s). Nothing was recorded.")
    right = {k for k, v in letters.items() if v in q["a"]}
    good = given == right
    progress.setdefault("answers", {})[str(q["id"])] = good
    if q["o"] in OBJECTIVES:
        item = entry(progress, q["o"])
        if good:
            item["missed"] = max(0, item["missed"] - 1)
        else:
            item["missed"] += 1
            item["defend"] = False
    print(("Right. " if good else f"Not right. The answer is {', '.join(sorted(right))}. ") + q["why"])
    print(f"Objective {q['o']}" + (f": {OBJECTIVES[q['o']]['title']}" if q["o"] in OBJECTIVES else " of the Foundations exam"))


def score(progress, name):
    questions, done = bank(), progress.get("answers", {})
    numbers = [n for n in pool(questions, name) if str(n) in done]
    if not numbers:
        sys.exit("No answers in this set yet.")
    print(f"{name}: {sum(done[str(n)] for n in numbers)} of {len(numbers)} right, {len(pool(questions, name)) - len(numbers)} not answered")
    for d in REFERENCE["domains"]:
        mine = [done[str(n)] for n in numbers if area(questions[n]) == d["id"]]
        if mine:
            print(f"  {d['id'][1]}. {d['title'][:52]:<52} {sum(mine)} of {len(mine)}")
    print("A plain percentage. The real exam uses a scaled score.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", type=pathlib.Path, help="the progress file")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="progress by domain")
    sub.add_parser("next", help="the three best objectives to study now")
    sub.add_parser("save", help="print a save code with all progress, for a chat that can't keep files")
    sub.add_parser("resume", help="continue from a save code").add_argument("code", help="the code, or - for standard input")
    sub.add_parser("export", help="print progress to paste into the Lab page")
    day = sub.add_parser("day", help="the current day of the seven-day plan, or another one")
    day.add_argument("number", type=int, nargs="?", choices=range(1, 8))
    day.add_argument("--done", action="store_true", help="the check was passed, move on")
    sub.add_parser("exam", help="store the exam date").add_argument("date", type=datetime.date.fromisoformat, metavar="YYYY-MM-DD")
    one = sub.add_parser("ask", help="one practice question, without its answer")
    one.add_argument("--set", choices=SETS, default="full")
    one.add_argument("--domain", type=int, choices=range(1, 8))
    one.add_argument("--missed", action="store_true", help="only objectives with a missed question")
    one.add_argument("--again", action="store_true", help="include questions that were answered before")
    back = sub.add_parser("reply", help="grade a reply, for example: reply 41 B")
    back.add_argument("number", type=int)
    back.add_argument("letters")
    sub.add_parser("score", help="result of a question set").add_argument("--set", choices=SETS, default="full")
    for name, text in (("show", "what the objective asks"), ("question", "its practice question"), ("answer", "the answer"),
                       ("read", "mark the notes as read"), ("lab", "run the recipe, and mark it only if it passes"),
                       ("defend", "mark as defended"), ("missed", "record a missed question")):
        sub.add_parser(name, help=text).add_argument("objective", choices=list(OBJECTIVES), metavar="objective")
    sub.add_parser("import", help="load progress copied from the Lab page").add_argument("source", help="a file, or - for standard input")
    args = parser.parse_args()
    args.file = args.file or progress_file()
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
        if "exam_date" in progress:
            left = (datetime.date.fromisoformat(progress["exam_date"]) - datetime.date.today()).days
            print(f"Exam on {progress['exam_date']}: " + (f"{left} days left" if left > 0 else "today" if left == 0 else "this date has passed"))
        print(f"Progress file: {args.file}" + ("" if args.file.exists() else " (not created yet)"))
    elif args.command == "next":
        for _, k, step in ranked(progress)[:3]:
            print(f"{k} {OBJECTIVES[k]['title']}: {step}")
        if not ranked(progress):
            print("Everything is read, run and defended. Take the official sample questions next.")
    elif args.command == "export":
        print(json.dumps({k: progress[k] for k in ("version", "exam", "guide", "objectives")}, separators=(",", ":")))
    elif args.command == "day":
        number = args.number or progress.get("day", 1)
        if args.done:
            progress["day"] = min(8, number + 1)
            save(args.file, progress)
            print(f"Day {number} is done.")
            return
        if number == 8:
            print("All seven days are done. Review what is missed, then sit the exam.")
            return
        day = REFERENCE["week"][number - 1]
        print(f"Day {number}: {day['title']} ({sum(b[0] for b in day['blocks'])} minutes)")
        for minutes, step, _ in day["blocks"]:
            print(f"  {minutes:>3} min  {step}")
        print(f"Before you move on: {day['gate']}")
        waiting = [f"{k} ({step})" for _, k, step in ranked(progress) if OBJECTIVES[k]["domain"] in day["domains"]]
        if waiting:
            print("Open objectives: " + ", ".join(waiting))
    elif args.command == "show":
        o = OBJECTIVES[key]
        print(f"{key} {o['title']}\n{o['asks']}\nNotes: {find('references/notes/' + o['domain'] + '.md')}\nRecipe: {find(o['recipe'])}\nPicture: {SITE}#o{key.replace('.', '-')}")
    elif args.command in ("question", "answer"):
        print(OBJECTIVES[key][args.command])
    elif args.command == "import":
        raw = sys.stdin.read() if args.source == "-" else pathlib.Path(args.source).read_text(encoding="utf-8")
        try:
            loaded = clean(json.loads(raw))
        except ValueError as error:
            sys.exit(f"Nothing imported: {error}")
        progress = {**progress, **loaded}   # keep the day, the exam date and the answers
        save(args.file, progress)
        print(f"Imported {len(progress['objectives'])} objectives into {args.file}")
    elif args.command == "lab":
        path = find(OBJECTIVES[key]["recipe"])
        done = subprocess.run([sys.executable, path.name], cwd=path.parent)
        if done.returncode:
            sys.exit(f"\n{path.name} failed, so {key} is not marked.")
        entry(progress, key)["lab"] = True
        save(args.file, progress)
        print(f"\n{key}: recipe run")
    elif args.command == "save":
        print(pack(progress))
    elif args.command == "resume":
        try:
            progress = unpack(sys.stdin.read() if args.code == "-" else args.code)
        except ValueError as error:
            sys.exit(f"Nothing changed: {error}")
        save(args.file, progress)
        print(f"Resumed on day {progress.get('day', 1)} with {len(progress['objectives'])} objectives started and {len(progress.get('answers', {}))} questions answered")
    elif args.command == "exam":
        progress["exam_date"] = args.date.isoformat()
        save(args.file, progress)
        print(f"Exam date: {progress['exam_date']}")
    elif args.command == "ask":
        ask(progress, args)
    elif args.command == "reply":
        reply(progress, args)
        save(args.file, progress)
    elif args.command == "score":
        score(progress, args.set)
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
