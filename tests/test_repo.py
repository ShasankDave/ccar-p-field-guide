"""python -m unittest discover tests"""
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

TRACKER = ROOT / "skills/ccar-p-learn/scripts/learn.py"


class Content(unittest.TestCase):
    def test_blueprint(self):
        domains = [build.parse_domain(k) for k in build.WEIGHTS]
        self.assertEqual(sum(d["weight"] for d in domains), 100)
        self.assertEqual([len(d["objectives"]) for d in domains], [6, 6, 8, 7, 6, 3, 3])
        for d in domains:
            for o in d["objectives"]:
                self.assertTrue((ROOT / "recipes" / o["file"]).exists(), o["file"])
                self.assertGreater(len(o["idea"].split()), 70, o["id"])
                self.assertGreater(len(o["example"].split()), 20, o["id"])
                self.assertRegex(o["file"], rf"^r{o['id'].replace('.', '_')}_")

    def test_every_fact_names_a_known_source(self):
        for path in (ROOT / "content").glob("*.md"):
            text = path.read_text()
            self.assertLessEqual(set(re.findall(r"\[([a-z]+)\]", text)), set(build.SOURCES), path.name)
            for line in re.findall(r"^- .+$", text, re.M):
                self.assertRegex(line, r"\[[a-z]+\]$", f"{path.name}: {line[:60]}")

    def test_code_on_the_page_is_the_real_code(self):
        page = (ROOT / "docs/index.html").read_text()
        for path in (ROOT / "recipes").glob("r[0-9]_*.py"):
            shown = build.colour(path.read_text())
            self.assertIn(shown, page, path.name)
            self.assertEqual(html.unescape(re.sub(r"</?span[^>]*>", "", shown)), path.read_text().rstrip(), path.name)

    def test_every_recipe_is_a_figure_with_its_own_numbers(self):
        """Each number drawn in a figure must come from the recipe's code or output."""
        # the same value in another form (0.98 as 98%), a scale mark, a count or a sum
        derived = {"1.2": {"100"}, "1.4": {"3"}, "2.1": {"98"}, "2.4": {"1", "210,000"}, "3.4": {"13"}, "3.7": {"100"}, "4.3": {"2"}, "4.6": {"92"}}
        bare = lambda n: n.replace(",", "").replace("_", "").rstrip(".").removesuffix(".0")
        for k in build.WEIGHTS:
            for o in build.parse_domain(k)["objectives"]:
                f = build.FIGURES[o["id"]]
                svg = (ROOT / "figures" / f["file"]).read_text()
                self.assertEqual(f["kind"] == "motion", "data-seconds" in svg)
                drawn = set(re.findall(r"\d[\d,]*(?:\.\d+)?", " ".join(html.unescape(t) for t in re.findall(r"<text[^>]*>([^<]*)</text>", svg))))
                known = (ROOT / "recipes" / o["file"]).read_text() + build.run_recipe(o["file"])
                known = {bare(n) for n in re.findall(r"\d[\d,_]*(?:\.\d+)?", known)}
                with self.subTest(o["id"]):
                    self.assertEqual({n for n in drawn - derived.get(o["id"], set()) if bare(n) not in known}, set())

    def test_architectures_are_complete(self):
        _, shapes, quiz, terms = build.architectures()
        self.assertEqual(len(terms), 5)
        self.assertEqual(len(shapes), 7)
        for a in shapes:
            self.assertEqual(set(a), {"id", "name", "what", "How it works", "Why it helps", "In the picture", "Example", "Use it when", "Choose another when", "How it breaks", "Cost", "Path"}, a["id"])
            self.assertGreater(len(a["How it works"].split()), 40, a["id"])
            self.assertRegex(a["How it works"], r"\[[a-z]+\]", a["id"])
            for field in ("what", "Example", "Use it when"):
                if (a["id"], field) != ("augmented", "Example"):
                    self.assertRegex(a[field], r"\[[a-z]+\]$", f"{a['id']}: {field} needs a source")
            self.assertIn("data-seconds", (ROOT / f"figures/shape-{a['id']}.svg").read_text())
        self.assertEqual({key for _, key, _ in quiz}, {a["id"] for a in shapes})

    def test_page_has_search(self):
        page = (ROOT / "docs/index.html").read_text()
        self.assertIn("data-search", page)
        self.assertIn((ROOT / "shared/search.js").read_text(), page)

    def test_links_inside_the_page(self):
        page = (ROOT / "docs/index.html").read_text()
        ids = set(re.findall(r'\bid="([^"]+)"', page))
        self.assertEqual({h for h in re.findall(r'href="#([^"]+)"', page)} - ids, set())


class Questions(unittest.TestCase):
    everything = json.loads((ROOT / "content/questions.json").read_text())
    bank = [q for q in everything if "set" not in q]

    def test_bank_follows_the_blueprint(self):
        ids = {o["id"] for k in build.WEIGHTS for o in build.parse_domain(k)["objectives"]}
        self.assertEqual({q["o"] for q in self.bank}, ids)
        for key, weight in build.WEIGHTS.items():
            share = 100 * sum(q["o"][0] == key[1] for q in self.bank) / len(self.bank)
            self.assertLess(abs(share - weight), 1.5, key)

    def test_foundations_cover_all_30_statements(self):
        text = (ROOT / "content/foundations.md").read_text()
        self.assertEqual([sum(i[0] == d for i in re.findall(r"^### (\d)\.\d", text, re.M)) for d in "12345"], [7, 5, 6, 6, 6])
        self.assertEqual(text.count("**Trap.**"), 30)

    def test_every_topic_links_to_official_reading(self):
        want = [f"{o['id']}" for k in build.WEIGHTS for o in build.parse_domain(k)["objectives"]]
        want += ["F" + i for i in re.findall(r"^### (\d\.\d)", (ROOT / "content/foundations.md").read_text(), re.M)]
        shapes = ["shape-" + a["id"] for a in build.architectures()[1]]
        self.assertEqual(sorted(want + shapes), sorted(build.READING))
        for i in want[:39] + shapes:
            self.assertGreaterEqual(len(build.READING[i]), 2, i)

    def test_options_are_fair(self):
        longest = 0
        for q in self.everything:
            options = q["a"] + q["x"]
            self.assertEqual(len(set(options)), len(options), q["q"])
            self.assertEqual(len(q["a"]), q.get("n", 1), q["q"])
            self.assertTrue(q["why"])
            longest += len(q["a"][0]) == max(map(len, options))
        self.assertLess(longest / len(self.everything), 0.35, "the right answer is too often the longest")


class Architect(unittest.TestCase):
    skill = ROOT / "skills/ccar-p"

    def run_it(self, name, *args, code=0):
        done = subprocess.run([sys.executable, str(self.skill / "scripts" / name), *map(str, args)], capture_output=True, text=True)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout

    def test_skill_file(self):
        text = (self.skill / "SKILL.md").read_text()
        self.assertTrue(text.startswith("---\nname: ccar-p\n"))
        self.assertLessEqual(len(re.search(r"^description: (.+)$", text, re.M)[1]), 1024)
        for path in re.findall(r"`((?:references|assets)/[\w.-]+)`", text):
            self.assertTrue((self.skill / path).exists(), path)
        for path in (self.skill / "references").glob("*.md"):
            self.assertIn(f"references/{path.name}", text)
            self.assertNotRegex(path.read_text().partition("## Sources")[0], r"\b[Tt]he exam\b|[Tt]he guide", path.name)

    def test_download_matches_the_folder(self):
        for name in ("ccar-p", "ccar-p-learn", "ccar-p-tracker"):
            skill = ROOT / "skills" / name
            with zipfile.ZipFile(ROOT / f"docs/{name}.skill") as z:
                self.assertEqual(z.testzip(), None)
                self.assertEqual({n: z.read(n) for n in z.namelist()},
                                 {name + "/" + p.relative_to(skill).as_posix(): p.read_bytes() for p in skill.rglob("*") if p.is_file() and "__pycache__" not in p.parts})
        self.assertIn('href="#skills"', (ROOT / "docs/index.html").read_text())

    def test_adr_from_new_to_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            first = self.run_it("adr.py", "new", "Run our own loop: yes/no?", "--dir", folder).strip()
            self.assertTrue(first.endswith("0001-run-our-own-loop-yes-no.md"))
            second = self.run_it("adr.py", "new", "Second", "--dir", folder).strip()
            self.assertIn("0002-second", second)
            self.assertIn("still say TODO", self.run_it("adr.py", "check", first, code=1))
            example = (self.skill / "references/example-adr.md").read_text().partition("---\n\n")[2]
            pathlib.Path(second).write_text(example)
            self.assertIn("passes", self.run_it("adr.py", "check", second))
            for old, new, finding in (("| Security lead |", "| |", "without an owner"), ("noise floor", "number", "no margin"), ("## Review", "## Later", "missing section: Review"),
                                      ("We gain control", "Claude won't hallucinate. We gain control", "false certainty")):
                pathlib.Path(second).write_text(example.replace(old, new))
                self.assertIn(finding, self.run_it("adr.py", "check", second, code=1))
            self.run_it("adr.py", "index", "--dir", folder)
            self.assertIn("| 0002 |", (pathlib.Path(folder) / "README.md").read_text())

    def test_calculator(self):
        self.assertIn("inside the ceiling: B", self.run_it("calc.py", "task-cost", "--option", "A=0.06,0.94", "--option", "B=0.15,0.98", "--failure-cost", 4, "--ceiling", 0.2))
        self.assertIn("0.1680", self.run_it("calc.py", "cache", "--prefix", 20000, "--tail", 200, "--requests", 50, "--price-in", 2, "--read", 0.05, "--write", 1.25))
        self.assertIn("about 4 trials", self.run_it("calc.py", "noise", "--cases", 200, "--trials", 2, "--effect", 4))


class Tracker(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.file = pathlib.Path(self.folder.name) / "p.json"

    def tearDown(self):
        self.folder.cleanup()

    def run_it(self, *args, text=None):
        return subprocess.run([sys.executable, str(TRACKER), "--file", str(self.file), *args], input=text, capture_output=True, text=True)

    def test_stages_and_review(self):
        self.assertIn("3.", self.run_it("status").stdout)
        self.run_it("read", "3.8")
        self.assertEqual(self.run_it("lab", "3.8").returncode, 0)
        self.run_it("defend", "3.8")
        self.run_it("missed", "3.8")
        item = json.loads(self.file.read_text())["objectives"]["3.8"]
        self.assertEqual((item["read"], item["lab"], item["defend"], item["missed"]), (True, True, False, 1))
        self.assertTrue(self.run_it("next").stdout.startswith("3.8"))

    def test_every_question_can_be_asked_and_graded(self):
        bank = json.loads((TRACKER.parent.parent / "references/questions.json").read_text())
        self.assertEqual(len(bank), len(json.loads((ROOT / "content/questions.json").read_text())))
        seen = 0
        for name, size in (("diagnostic", 14), ("found", 12), ("artifact", 10), ("hard", 14)):
            for _ in range(size):
                shown = self.run_it("ask", "--set", name).stdout
                q = bank[int(re.search(r"Question (\d+)", shown)[1]) - 1]
                self.assertNotIn(q["why"], shown)
                letters = {text: letter for letter, text in re.findall(r"^  ([A-H])\. (.+)$", shown, re.M)}
                self.assertEqual(set(letters), {*q["a"], *q["x"]})
                good = seen % 2 == 0
                pick = q["a"] if good else q["x"][:len(q["a"])]
                said = self.run_it("reply", str(q["id"]), ",".join(letters[a] for a in pick)).stdout
                self.assertTrue(said.startswith("Right." if good else "Not right."), said)
                seen += 1
            self.assertIn("Nothing left", self.run_it("ask", "--set", name).stdout)
            self.assertIn(f"of {size} right, 0 not answered", self.run_it("score", "--set", name).stdout)

    def test_plan_survives_an_import(self):
        self.run_it("day", "2", "--done")
        self.run_it("exam", "2027-01-15")
        self.run_it("import", "-", text='{"exam":"CCAR-P","objectives":{"1.1":{"read":true}}}')
        self.assertTrue(self.run_it("day").stdout.startswith("Day 3"))
        self.assertIn("2027-01-15", self.run_it("status").stdout)
        self.assertNotIn("exam_date", self.run_it("export").stdout)

    def test_save_code_carries_everything(self):
        for step in (["read", "2.5"], ["missed", "4.4"], ["day", "2", "--done"], ["exam", "2027-01-15"], ["reply", "1", "C"]):
            self.assertEqual(self.run_it(*step).returncode, 0, step)
        before, code = json.loads(self.file.read_text()), self.run_it("save").stdout.strip()
        self.assertNotIn("\n", code)
        self.file.unlink()
        self.assertEqual(self.run_it("resume", "-", text="my code:\n" + code[:40] + "\n" + code[40:]).returncode, 0)
        self.assertEqual(json.loads(self.file.read_text()), before)
        for bad in (code[:-8], "CCARP1.abc", "hello"):
            self.assertNotEqual(self.run_it("resume", bad).returncode, 0, bad)
        self.assertEqual(json.loads(self.file.read_text()), before)

    def test_skill_and_marketplace(self):
        skill = TRACKER.parent.parent
        text = (skill / "SKILL.md").read_text()
        self.assertLessEqual(len(re.search(r"^description: (.+)$", text, re.M)[1]), 1024)
        commands = {"status", "day", "exam", "ask", "reply", "score", "show", "read", "lab", "question", "answer", "defend", "missed", "next", "export", "import", "save", "resume"}
        self.assertLessEqual(set(re.findall(r"`learn (\w+)", text)), commands)
        self.assertEqual(len(list((skill / "references/notes").glob("*.md"))), 9)
        plugin = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"][0]
        for path in plugin["skills"]:
            self.assertTrue((ROOT / path / "SKILL.md").exists(), path)

    def test_tracker_shares_the_record_and_works_alone(self):
        self.run_it("read", "3.8")
        with tempfile.TemporaryDirectory() as folder:
            alone = shutil.copytree(ROOT / "skills/ccar-p-tracker", pathlib.Path(folder) / "ccar-p-tracker") / "scripts/tracker.py"
            call = lambda *a: subprocess.run([sys.executable, str(alone), "--file", str(self.file), *a], capture_output=True, text=True, cwd=folder)
            self.assertIn("3.8 (run the recipe)", call("day", "2").stdout)
            before = self.file.read_text()
            self.assertIn("ccar-p-learn", call("lab", "3.8").stderr)
            self.assertEqual(self.file.read_text(), before)
            shutil.copytree(TRACKER.parent.parent, pathlib.Path(folder) / "ccar-p-learn")
            self.assertEqual(call("lab", "3.8").returncode, 0)
        commands = set(re.findall(r"\| `(\w+)", (ROOT / "skills/ccar-p-tracker/SKILL.md").read_text()))
        self.assertGreaterEqual(len(commands), 10)
        for c in commands:
            self.assertEqual(self.run_it(c, "--help").returncode, 0, c)

    def test_bad_input_changes_nothing(self):
        self.run_it("read", "1.1")
        before = self.file.read_text()
        self.assertNotEqual(self.run_it("import", "-", text='{"exam":"other"}').returncode, 0)
        self.assertNotEqual(self.run_it("read", "9.9").returncode, 0)
        self.assertEqual(self.file.read_text(), before)

    def test_export_import_round_trip(self):
        self.run_it("read", "2.5")
        line = self.run_it("export").stdout
        self.file.unlink()
        self.run_it("import", "-", text=line)
        self.assertEqual(self.run_it("export").stdout, line)


if __name__ == "__main__":
    unittest.main()
