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

    def test_lessons_are_complete(self):
        self.assertEqual([l["id"] for l in hub.LESSONS], hub.ORDER)
        for l in hub.LESSONS:
            for phase in ("run", "brk", "fix"):
                nodes, steps = l[phase]["nodes"], l[phase]["steps"]
                self.assertEqual(len({(n[1], n[2]) for n in nodes.values()}), len(nodes), l["id"])
                for s in steps:
                    self.assertTrue({s[0], s[1], *(s[4] if len(s) > 4 else {})} <= set(nodes), (l["id"], s))
                    self.assertTrue(s[3].strip())
                linked = {k for s in steps + l[phase].get("links", []) if s[0] != s[1] for k in s[:2]}
                self.assertEqual(linked, set(nodes), f"{l['id']} {phase}: a box has no line")
            self.assertTrue(any(s[4][k][1:] == ["bad"] for s in l["brk"]["steps"] if len(s) > 4 for k in s[4]), l["id"])
            self.assertEqual(len(l["quiz"]["options"]), 3)
            self.assertEqual(hub.lesson(1, l).count("data-right"), 1)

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
