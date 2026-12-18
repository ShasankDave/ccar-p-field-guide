#!/usr/bin/env python3
"""Arithmetic for Claude architecture decisions. Standard library only, and no built-in prices."""
import argparse
import math


def pairs(text, n, what):
    name, _, rest = text.rpartition("=")
    try:
        values = [float(v) for v in rest.replace("/", ",").split(",")]
    except ValueError:
        values = []
    if not name or len(values) != n:
        raise SystemExit(f"write {what}, not {text!r}")
    return name, values


def bottleneck(a):
    rows = []
    for part in a.part:
        name, (need, limit) = pairs(part, 2, '"name=demand/capacity"')
        if limit <= 0:
            raise SystemExit(f"{name}: capacity must be above zero")
        rows.append((need / limit, name))
    for ratio, name in sorted(rows, reverse=True):
        print(f"{ratio:8.0%}  {name}{'  OVER THE LIMIT' if ratio > 1 else ''}")
    print(f"First to fail: {max(rows)[1]}")


def task_cost(a):
    rows = []
    for option in a.option:
        name, (spend, success) = pairs(option, 2, '"name=model spend per attempt,success rate 0-1"')
        if not 0 < success <= 1:
            raise SystemExit(f"{name}: success rate must be above 0 and at most 1")
        rows.append((spend + (1 - success) * a.failure_cost, name, spend, a.ceiling is not None and spend > a.ceiling))
    for total, name, spend, over in sorted(rows):
        print(f"{total:10.4f} per task  {name} (model {spend:.4f}, failures {total - spend:.4f}){'  breaks the ceiling' if over else ''}")
    inside = [r for r in sorted(rows) if not r[3]]
    print(f"Cheapest inside the ceiling: {inside[0][1]}" if inside else "No option is inside the ceiling")


def latency(a):
    parts = {"waiting for first tokens": a.calls * a.ttft, "writing output": a.output / a.speed, "outside the model": a.outside}
    total = sum(parts.values())
    for name, s in sorted(parts.items(), key=lambda p: -p[1]):
        print(f"{s:7.2f} s  {s / total:4.0%}  {name}")
    print(f"{total:7.2f} s  total. --output is the sum over all calls. Work on the largest part first.")


def cache(a):
    unit = a.price_in / 1e6
    plain = a.requests * (a.prefix + a.tail) * unit
    hit = ((a.prefix * a.write + a.tail) + (a.requests - 1) * (a.prefix * a.read + a.tail)) * unit
    wrong = a.requests * (a.prefix + a.tail) * a.write * unit
    print(f"{plain:10.4f}  no cache\n{hit:10.4f}  marker after the stable prefix, every later request hits\n{wrong:10.4f}  marker after the changing part, nothing is ever read")
    print("Input tokens only. Assumes that requests arrive within the cache lifetime and that the prefix is above the model's minimum.")


def noise(a):
    floor = 1 / math.sqrt(a.cases * a.trials)
    print(f"Noise floor about +/-{floor * 100:.1f} points for {a.cases} cases x {a.trials} trials")
    if a.effect:
        need = math.ceil(1 / (a.cases * (a.effect / 100) ** 2) - 1e-9)
        print(f"A {a.effect:g}-point difference is {'visible' if a.effect / 100 >= floor else 'inside the noise'}. These cases need about {need} trials each.")


def repeat(a):
    print(f"At least one success in {a.k} tries: {1 - (1 - a.p) ** a.k:.1%}\nAll {a.k} succeed: {a.p ** a.k:.1%}")


def loop(a):
    carried = a.per_turn * a.turns * (a.turns - 1) / 2
    print(f"{a.fixed * a.turns:14,.0f}  fixed part, sent {a.turns} times\n{carried:14,.0f}  history, sent again every turn\n{a.fixed * a.turns + carried:14,.0f}  input tokens for the whole loop, before caching")


def main():
    positive = lambda cast: lambda s: cast(s) if cast(s) > 0 else (_ for _ in ()).throw(argparse.ArgumentTypeError("must be above zero"))
    n, x = positive(int), positive(float)
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    def add(name, fn, text, **args):
        c = s.add_parser(name, help=text); c.set_defaults(fn=fn)
        for key, kw in args.items():
            c.add_argument("--" + key.replace("_", "-"), **kw)
    add("bottleneck", bottleneck, "which part reaches its limit first", part=dict(action="append", required=True, help='"name=demand/capacity"'))
    add("task-cost", task_cost, "cost per task with failures included", option=dict(action="append", required=True, help='"name=spend,success"'), failure_cost=dict(type=float, required=True), ceiling=dict(type=float))
    add("latency", latency, "where the time goes", calls=dict(type=n, default=1), ttft=dict(type=float, required=True), output=dict(type=float, required=True), speed=dict(type=x, required=True), outside=dict(type=float, default=0))
    add("cache", cache, "what a cache marker saves", prefix=dict(type=n, required=True), tail=dict(type=float, default=0), requests=dict(type=n, required=True), price_in=dict(type=x, required=True, help="per million tokens"), read=dict(type=float, required=True, help="multiplier"), write=dict(type=float, required=True, help="multiplier"))
    add("noise", noise, "can an eval see this difference", cases=dict(type=n, required=True), trials=dict(type=n, default=1), effect=dict(type=x, help="points"))
    add("repeat", repeat, "pass@k and pass^k", p=dict(type=float, required=True), k=dict(type=n, required=True))
    add("loop", loop, "input tokens of an agent loop", turns=dict(type=n, required=True), fixed=dict(type=float, required=True), per_turn=dict(type=float, required=True))
    a = p.parse_args()
    if a.cmd == "repeat" and not 0 <= a.p <= 1:
        raise SystemExit("--p must be between 0 and 1")
    a.fn(a)


if __name__ == "__main__":
    main()
