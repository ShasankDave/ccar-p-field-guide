"""5.4 A gate on the one irreversible step. Approval is bound to the exact call."""
import hashlib
import json

from _kit import check, table

IRREVERSIBLE = {"publish"}
APPROVAL_SECONDS = 900


def fingerprint(tool, args):
    return hashlib.sha256(json.dumps([tool, args], sort_keys=True).encode()).hexdigest()


class Gate:
    def __init__(self):
        self.pending, self.approved, self.log = {}, {}, []

    def request(self, tool, args, now):
        mark = fingerprint(tool, args)
        if tool not in IRREVERSIBLE:
            status = "ran"
        elif mark in self.approved and now - self.approved[mark] <= APPROVAL_SECONDS:
            del self.approved[mark]  # single use
            status = "ran"
        else:
            self.pending[mark] = (tool, args)  # the reviewer sees the exact arguments
            status = "waiting"
        self.log.append((now, tool, status))
        return status

    def approve(self, tool, args, now):
        self.approved[fingerprint(tool, args)] = now
        self.pending.pop(fingerprint(tool, args), None)


g, post = Gate(), {"channel": "blog", "text": "We ship on Monday"}
check([g.request("draft", post, 0), g.request("schedule", post, 1)] == ["ran", "ran"], "reversible steps never wait")
check(g.request("publish", post, 2) == "waiting", "publishing pauses")
g.approve("publish", post, 60)
changed = {**post, "text": "We ship on Friday"}
check(g.request("publish", changed, 61) == "waiting", "changed text needs a new approval")
check(g.request("publish", post, 62) == "ran", "the approved text goes out")
check(g.request("publish", post, 63) == "waiting", "one approval covers one publish")
g.approve("publish", post, 100)
check(g.request("publish", post, 100 + APPROVAL_SECONDS + 1) == "waiting", "an old approval expires, and the default is not to act")
print()
table(("second", "tool", "result"), g.log)
