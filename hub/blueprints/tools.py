"""One payment, safely: check, key, retry, look up, and a person for the unusual."""
import hashlib

BIG = 5_000

def pay(invoice, order, api, approve, tries=3):
    if invoice["payee"] != order["payee"] or invoice["amount"] > order["amount"]:
        return {"status": "refused", "why": "doesn't match the order"}  # code decides, not the model
    if (invoice["amount"] >= BIG or order["new_payee"]) and not approve(invoice, order):
        return {"status": "refused", "why": "not approved"}
    key = hashlib.sha256(f'{invoice["id"]}|{invoice["amount"]}'.encode()).hexdigest()  # made once, before the first try
    for _ in range(tries):
        try:
            return api.pay(key=key, **{k: invoice[k] for k in ("payee", "amount")})
        except TimeoutError:
            continue  # add growing, random waits here
    return api.status(key) or {"status": "unknown", "why": "ask a person, don't pay again"}

class Api:  # pays, then loses the first reply
    def __init__(self): self.done, self.calls = {}, 0
    def pay(self, key, payee, amount):
        self.calls += 1
        self.done.setdefault(key, {"status": "paid", "amount": amount})
        if self.calls == 1: raise TimeoutError
        return self.done[key]
    def status(self, key): return self.done.get(key)

api, order = Api(), {"payee": "S-1", "amount": 450, "new_payee": False}
assert pay({"id": "118", "payee": "S-1", "amount": 450}, order, api, None)["status"] == "paid"
assert api.calls == 2 and len(api.done) == 1  # two calls, one payment
assert pay({"id": "119", "payee": "S-2", "amount": 450}, order, api, None)["status"] == "refused"
