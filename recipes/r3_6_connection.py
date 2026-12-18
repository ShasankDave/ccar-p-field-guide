"""3.6 Choose a connection mechanism, and keep state safely in a stateless protocol."""
import hashlib
import hmac
import secrets

from _kit import check, table


def mechanism(clients, latency_ms, needs_own_judgment=False, private_network=False):
    if needs_own_judgment:
        return "agent-to-agent"
    if clients == 1 or latency_ms < 100:
        return "direct API or CLI"
    return "custom tool run by your app" if private_network else "MCP server"


CASES = [
    ("Customer lookup for 5 agents", dict(clients=5, latency_ms=800), "MCP server"),
    ("Same lookup in checkout", dict(clients=5, latency_ms=50), "direct API or CLI"),
    ("One nightly script", dict(clients=1, latency_ms=5_000), "direct API or CLI"),
    ("Legal review of a contract", dict(clients=3, latency_ms=60_000, needs_own_judgment=True), "agent-to-agent"),
    ("Mainframe behind the firewall", dict(clients=4, latency_ms=900, private_network=True), "custom tool run by your app"),
]
rows = [(name, mechanism(**facts)) for name, facts, _ in CASES]
table(("need", "mechanism"), rows)
check([r[1] for r in rows] == [c[2] for c in CASES], "constraints pick the mechanism")

# MCP 2026-07-28 has no protocol sessions. A server that needs state returns a
# handle, and the client passes it back as an ordinary argument.
KEY, CARTS = secrets.token_bytes(32), {}


def sign(user, cart_id):
    return hmac.new(KEY, f"{user}:{cart_id}".encode(), hashlib.sha256).hexdigest()[:32]


def create_cart(user):
    cart_id = secrets.token_urlsafe(16)
    CARTS[cart_id] = []
    return f"{cart_id}.{sign(user, cart_id)}"


def add_item(user, handle, item):
    cart_id, _, signature = handle.partition(".")
    if not hmac.compare_digest(sign(user, cart_id), signature):
        return "denied"
    CARTS[cart_id].append(item)
    return f"{len(CARTS[cart_id])} item(s)"


handle = create_cart("ana")
check(add_item("ana", handle, "pump") == "1 item(s)", "the owner can use the handle on any server instance")
check(add_item("eve", handle, "pump") == "denied", "a stolen handle is useless to another user")
