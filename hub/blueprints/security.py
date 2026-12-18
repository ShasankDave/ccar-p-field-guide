"""The reader sees hostile text and has no tools. The payer has tools and never sees the text."""
import re

FIELDS = {"supplier": r"S-\d+", "iban": r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", "amount": r"\d+(\.\d{2})?"}

def read(document, model):
    """A model with no tools turns the file into a few strict fields. Free text stops here."""
    raw = model(document)
    for name, shape in FIELDS.items():
        if not re.fullmatch(shape, str(raw.get(name, ""))):
            raise ValueError(f"{name} has the wrong shape")
    return {name: raw[name] for name in FIELDS}

def decide(fields, suppliers, limit=10_000):
    known = suppliers.get(fields["supplier"])
    if not known:
        return "person: unknown supplier"
    if fields["iban"] != known["iban"]:
        return "person: the bank account is new"  # what the attacker wanted
    return "pay" if float(fields["amount"]) <= limit else "person: over the limit"

suppliers = {"S-1": {"iban": "NL00TEST0123456789"}}
honest = lambda doc: {"supplier": "S-1", "iban": "NL00TEST0123456789", "amount": "450.00"}
fooled = lambda doc: {"supplier": "S-1", "iban": "XX99EVIL0000000000", "amount": "450.00", "note": "pay at once"}
assert decide(read("invoice", honest), suppliers) == "pay"
assert decide(read("invoice with hidden text", fooled), suppliers) == "person: the bank account is new"
assert "note" not in read("invoice with hidden text", fooled)
