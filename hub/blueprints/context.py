"""Pinned facts plus recent turns. History is cut in batches, so the cache keeps working."""
KEEP, CUT_AT = 10, 20

class Session:
    def __init__(self, instructions):
        self.instructions, self.facts, self.turns, self.cuts = instructions, {}, [], 0

    def fact(self, name, value, turn):  # called by code, from tool results
        self.facts[name] = {"value": value, "turn": turn}

    def add(self, turn):
        self.turns.append(turn)
        if len(self.turns) >= CUT_AT:
            self.turns = self.turns[-KEEP:]
            self.cuts += 1
            self.pinned = dict(self.facts)  # the block changes only here, when the cache breaks anyway

    pinned = {}

    def prompt(self, question):
        new = {k: v for k, v in self.facts.items() if self.pinned.get(k) != v}
        return [self.instructions, self.pinned, *self.turns, {"facts since then": new, "question": question}]

s = Session("You handle refunds.")
s.fact("refund", "EUR 84.20", turn=1)
for i in range(60):
    s.add(f"turn {i}")
assert s.prompt("How much was it?")[1]["refund"]["value"] == "EUR 84.20"
assert s.cuts == 5 and len(s.turns) < CUT_AT
