"""How to show an agent 64 tools. 48 everyday requests, a made-up catalogue, measured search results."""
import json
import pathlib

from common import BM25, Vectors, fuse, rank, tokens

HERE = pathlib.Path(__file__).parent / "data"


def catalogue():
    tools, servers, server = [], {}, None
    for line in (HERE / "catalogue.txt").read_text().splitlines():
        if line.startswith("@"):
            server, _, about = line[1:].partition(": ")
            servers[server] = about
        elif "|" in line and not line.startswith("#"):
            name, about, params = (x.strip() for x in line.split("|"))
            names = params.split(", ")
            props = {p.rstrip("?"): {"type": "string", "description": p.rstrip("?").replace("_", " ").capitalize()} for p in names}
            tools.append({"server": server, "name": name, "description": about,
                          "inputSchema": {"type": "object", "properties": props, "required": [p for p in names if not p.endswith("?")]}})
    return tools, servers


def run():
    tools, servers = catalogue()
    tasks = [[x.strip() for x in l.split("|")] for l in (HERE / "tasks.txt").read_text().splitlines()]
    spec = lambda t: tokens(json.dumps({k: t[k] for k in ("name", "description", "inputSchema")}))
    full = sum(map(spec, tools))
    text = [t["name"].replace("_", " ") + " " + t["description"] for t in tools]
    at = {t["name"]: i for i, t in enumerate(tools)}
    kw, vec = BM25(text), Vectors(text, 48)
    orders = [fuse(rank(kw.scores(q)), rank(vec.scores(q))) for q, _ in tasks]
    n, search = len(tasks), 120  # the search tool's own definition
    out = [{"name": "Load all 64 tools", "group": "Load everything", "note": "Every definition is in every request.", "m": {"reach": 100.0, "tokens": full, "extra": 0}}]
    for k in (3, 5, 10, 20):
        hit = sum(at[a] in o[:k] for o, (_, a) in zip(orders, tasks)) / n
        cost = sum(sum(spec(tools[i]) for i in o[:k]) for o in orders) / n
        out.append({"name": f"Tool search, top {k}", "group": "Tool search", "note": "The agent searches the catalogue with the user's words, then sees the matches.", "m": {"reach": round(100 * hit, 1), "tokens": round(cost + search), "extra": 1}})
    names = list(servers)
    docs = [s + " " + servers[s] + " " + " ".join(t for t, x in zip(text, tools) if x["server"] == s) for s in names]
    sk, sv = BM25(docs), Vectors(docs, 8)
    size = {s: sum(spec(t) for t in tools if t["server"] == s) for s in names}
    for k in (1, 2, 3):
        hit = cost = 0
        for q, a in tasks:
            pick = {names[i] for i in fuse(rank(sk.scores(q)), rank(sv.scores(q)))[:k]}
            hit += tools[at[a]]["server"] in pick
            cost += sum(size[s] for s in pick)
        out.append({"name": f"Router opens {k} server{'s' if k > 1 else ''}", "group": "Router", "note": "Code picks whole servers before the model runs.", "m": {"reach": round(100 * hit / n, 1), "tokens": round(cost / n), "extra": 0}})
    index = sum(tokens(t["name"] + ": " + t["description"]) for t in tools)
    one = full / len(tools)
    out.append({"name": "Index of names, load one", "group": "Progressive loading", "note": "All names and one-line descriptions stay visible. The schema loads on request.", "m": {"reach": 100.0, "tokens": round(index + one), "extra": 1}})
    skills = sum(tokens(s + ": " + a) for s, a in servers.items())
    out.append({"name": "8 Skills, open one", "group": "Progressive loading", "note": "Each Skill names a job and its tools. The model reads 8 descriptions, then opens one.", "m": {"reach": 100.0, "tokens": round(skills + sum(size.values()) / len(size)), "extra": 1}})
    return {"options": out, "facts": {"tools": len(tools), "servers": len(servers), "tasks": n, "full": full}}
