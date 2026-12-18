"""3.8 Retries, backoff and idempotency against a flaky payment server."""
import random
import uuid

from _kit import check, table

RETRYABLE = {429, 500, 529}


class Server:
    """Charges the card, then loses some replies. That is what a timeout looks like."""

    def __init__(self, seed=3):
        self.random, self.charges, self.seen = random.Random(seed), 0, {}

    def pay(self, key=None):
        if key is not None and key in self.seen:
            return 200
        self.charges += 1
        if key is not None:
            self.seen[key] = True
        return "timeout" if self.random.random() < 0.3 else 200


def client(server, style, invoice):
    key = {"no key": lambda: None, "new key per try": lambda: uuid.uuid4().hex,
           "key per invoice": lambda: f"invoice-{invoice}"}[style]
    for attempt in range(6):
        if server.pay(key()) == 200:
            return True
        # in real code: sleep(min(30, 2 ** attempt) * random.uniform(0.5, 1))
    return False


rows = {}
for style in ("no key", "new key per try", "key per invoice"):
    server = Server()
    paid = sum(client(server, style, n) for n in range(200))
    rows[style] = (paid, server.charges)
table(("client", "invoices paid", "real charges"), [(s, *r) for s, r in rows.items()])
check(rows["no key"][1] > 200 and rows["new key per try"][1] > 200, "retries without a stable key charge people twice")
check(rows["key per invoice"] == (200, 200), "a key per invoice gives exactly one charge each")


def decide(status, retry_after=None, spend_cap=False):
    if status == 429 and spend_cap:
        return "stop and alert: retries fail until access resumes"
    if status in RETRYABLE:
        return f"wait {retry_after}s" if retry_after else "back off with jitter, then fall back"
    return "fix the request, do not retry"


table(("response", "action"), [
    ("429 with retry-after 12", decide(429, 12)), ("429 spend cap", decide(429, spend_cap=True)),
    ("529 overloaded", decide(529)), ("400 invalid request", decide(400)),
])
check(decide(429, spend_cap=True).startswith("stop"), "not every 429 is worth retrying")

calls = 0
for _ in range(3):      # your wrapper
    for _ in range(3):  # the SDK: one try plus max_retries=2
        calls += 1      # every call returns 529
check(calls == 9, f"a 3-try wrapper around the SDK's own retries sends {calls} requests")
