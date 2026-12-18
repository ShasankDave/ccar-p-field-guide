"""3.2 A toy MCP server that checks audience, scope and ownership.

Tokens are signed with a demo key to keep this runnable. Use your identity
provider and a maintained OAuth library in real systems.
"""
import base64
import hashlib
import hmac
import json

from _kit import check, table

KEY = b"demo-key-for-this-recipe-only"
ME = "https://mcp.example.internal"
NEEDS = {"read_leave": "leave:read", "approve_leave": "leave:approve"}
MANAGER_OF = {"ana": {"ben"}}


def issue(sub, aud, scope):
    body = base64.urlsafe_b64encode(json.dumps({"sub": sub, "aud": aud, "scope": scope}).encode())
    return body + b"." + hmac.new(KEY, body, hashlib.sha256).hexdigest().encode()


def handle(token, tool, employee):
    body, _, signature = token.partition(b".")
    if not hmac.compare_digest(hmac.new(KEY, body, hashlib.sha256).hexdigest().encode(), signature):
        return 401, "bad signature"
    claims = json.loads(base64.urlsafe_b64decode(body))
    if claims["aud"] != ME:
        return 401, "token was issued for another service"
    if NEEDS[tool] not in claims["scope"].split():
        return 403, f'WWW-Authenticate: Bearer error="insufficient_scope", scope="{NEEDS[tool]}"'
    if tool == "approve_leave" and employee not in MANAGER_OF.get(claims["sub"], set()):
        return 403, "scope is present, but this user does not manage that employee"
    downstream = issue("mcp-server", "https://hr.example.internal", NEEDS[tool])
    assert downstream != token  # never forward the caller's token
    return 200, "called HR with the server's own narrow token"


SSO = issue("ana", "https://sso.example.internal", "leave:read")
READ = issue("ana", ME, "leave:read")
FULL = issue("ana", ME, "leave:read leave:approve")
tests = [
    ("SSO token passed through", SSO, "read_leave", "ben"),
    ("read with the base scope", READ, "read_leave", "ben"),
    ("approve with the base scope", READ, "approve_leave", "ben"),
    ("approve after step-up", FULL, "approve_leave", "ben"),
    ("approve for someone else's report", FULL, "approve_leave", "cho"),
    ("forged scope", FULL[:-1] + b"0" if FULL[-1:] != b"0" else FULL[:-1] + b"1", "approve_leave", "ben"),
]
results = [(name, *handle(token, tool, who)) for name, token, tool, who in tests]
table(("request", "status", "reason"), results)
check([r[1] for r in results] == [401, 200, 403, 200, 403, 401], "audience, scope, ownership and signature are all enforced")
