"""Checks for the architecture hub. Standard library only."""
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import unittest

HUB = pathlib.Path(__file__).parent.parent / "hub"
spec = importlib.util.spec_from_file_location("hub_build", HUB / "build.py")
hub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hub)


class Hub(unittest.TestCase):
    def test_every_area_is_complete(self):
        for key in hub.ORDER:
            a = hub.parse(key)
            self.assertIn(len(a["decisions"]), (4, 5), key)
            for d in a["decisions"]:
                self.assertEqual(set(d), {"title", "Choose", "Switch", "Avoid", "Evidence"}, d["title"])
            self.assertGreaterEqual(len(a["practices"]), 3)
            self.assertTrue(all(a[f] for f in ("finding", "method", "limits", "portable", "kind")))
            self.assertTrue(set(a["sources"]) <= set(hub.SOURCES))
            self.assertIn(a["pick"], [o["name"] for o in hub.RESULTS[key]["options"]])

    def test_every_source_is_used(self):
        text = "".join(p.read_text() for p in (HUB / "content").glob("*.md")) + (HUB / "build.py").read_text()
        for k in hub.SOURCES:
            self.assertRegex(text, rf"\b{k}\b")

    def test_frontier_is_right(self):
        for lab in hub.RESULTS.values():
            (x, mx), (y, my) = list(lab["metrics"].items())[:2]
            at = lambda o: (o["m"][x] * (1 if mx[1] == "low" else -1), o["m"][y] * (1 if my[1] == "low" else -1))
            for o in lab["options"]:
                beaten = any(at(b)[0] <= at(o)[0] and at(b)[1] <= at(o)[1] and at(b) != at(o) for b in lab["options"])
                self.assertEqual(o["front"], not beaten, o["name"])

    def test_records_have_every_part(self):
        records = hub.records()
        self.assertEqual(sorted(records), sorted(hub.ORDER))
        for r in records.values():
            self.assertNotIn("{{", r["text"])
            self.assertEqual(re.findall(r"^## (.+)$", r["text"], re.M), ["Context", "What matters", "Options", "Decision", "Consequences", "How we'll check", "Evidence to keep", "Revisit when"])

    def test_blueprints_run(self):
        for key in hub.ORDER:
            done = subprocess.run([sys.executable, HUB / f"blueprints/{key}.py"], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, key + done.stderr)
            a = hub.parse(key)
            self.assertEqual(len(a["start"]), 4, key)
            self.assertNotIn("assert ", hub.blueprint(a))

    def test_both_sites_have_search(self):
        for page in (hub.page(), (HUB.parent / "docs/index.html").read_text()):
            self.assertIn("data-search", page)
            self.assertIn("window.SEARCH = {", page)
            self.assertIn((HUB.parent / "shared/search.js").read_text(), page)

    def test_page_links(self):
        page = hub.page()
        ids = set(re.findall(r'id="([^"]+)"', page))
        self.assertLessEqual(set(re.findall(r'href="#([^"]+)"', page)), ids)
        json.loads(re.search(r'<script type="application/json" id="data">(.+?)</script>', page, re.S)[1].replace("<\\/", "</"))


if __name__ == "__main__":
    unittest.main()
