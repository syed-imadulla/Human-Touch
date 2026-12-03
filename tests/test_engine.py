"""Unit tests for the Human Touch engine. Standard library only.

Run:  python3 -m unittest discover -s tests      (or: python3 tests/test_scan.py)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "human-touch" / "scripts"
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(SCRIPTS))

from humantouch import citations, metrics, protect, reader, semantic, text  # noqa: E402
from humantouch.patterns import rules  # noqa: E402
from scan import scan  # noqa: E402


def fx(name: str) -> str:
    return (FIX / name).read_text(encoding="utf8")


class TestSentenceSplitting(unittest.TestCase):
    def test_academic_abbreviations(self):
        s = [x.text for x in text.sentences(fx("human_methods.txt"))]
        self.assertEqual(len(s), 9)
        self.assertTrue(s[1].endswith("Smith et al. (2021)."))
        self.assertIn("e.g. the sandwich", s[4])

    def test_figures_equations_decimals(self):
        s = text.sentences("As shown in Fig. 3 and Eq. (2), accuracy rose by 4.5%. It held.")
        self.assertEqual(len(s), 2)

    def test_line_and_paragraph_numbers(self):
        s = text.sentences("One. Two.\n\nThree.")
        self.assertEqual([(x.paragraph, x.line) for x in s], [(0, 1), (0, 1), (1, 3)])


class TestProtection(unittest.TestCase):
    def test_latex_comments_equations_bibliography(self):
        masked, skipped = protect.mask_protected(fx("paper.tex"), "latex")
        self.assertNotIn("moreover", masked)
        self.assertNotIn("crucial", masked)
        self.assertNotIn("Nobody", masked)
        self.assertIn("latex comments", skipped)
        self.assertIn("bibliography", skipped)

    def test_percent_kept_outside_latex(self):
        masked, _ = protect.mask_protected("Accuracy rose 5% overall.", "text")
        self.assertIn("5% overall", masked)

    def test_appendix_after_references_is_scanned(self):
        t = "Intro.\n\nReferences\n\nSmith 2020 delves.\n\nAppendix A\n\nThis section delves into data."
        masked, _ = protect.mask_protected(t)
        self.assertNotIn("Smith", masked)
        self.assertIn("This section delves", masked)

    def test_line_numbers_preserved(self):
        t = fx("protected.md")
        masked, _ = protect.mask_protected(t, "markdown")
        self.assertEqual(t.count("\n"), masked.count("\n"))


class TestPatterns(unittest.TestCase):
    def test_lone_weak_tell_left_alone(self):
        r = scan("We measured soil weekly. Moreover, we logged rainfall at each plot.", with_metrics=False)
        self.assertEqual(r["tells"], 0)
        self.assertEqual(len(r["minor"]), 1)
        self.assertEqual(r["rating"], "clean")

    def test_weak_tells_cluster(self):
        r = scan("This section delves into data. Moreover it is long.", with_metrics=False)
        self.assertEqual(r["tells"], 2)

    def test_no_double_counting(self):
        r = scan("Soil moisture plays a pivotal role in yield.", with_metrics=False)
        self.assertEqual(r["tells"], 1)
        self.assertEqual(r["counts"], {"stock-phrase": 1})

    def test_field_terms_are_checks_not_tells(self):
        for t in ("We mapped the agricultural landscape of Punjab.",
                  "The robot must navigate narrow corridors.",
                  "Children in foster care were interviewed."):
            r = scan(t, with_metrics=False)
            self.assertEqual(r["tells"], 0, t)

    def test_cited_attribution_not_flagged(self):
        for t in ("Studies show [12] that sleep matters.", "Research shows (Smith, 2020) that sleep matters."):
            self.assertEqual(scan(t, with_metrics=False)["tells"], 0, t)

    def test_uncited_attribution_flagged(self):
        r = scan("Experts agree that sleep matters.", with_metrics=False)
        self.assertEqual(r["counts"].get("vague-attribution"), 1)

    def test_em_dash_weak_outside_academic(self):
        t = "We left early — it was raining."
        self.assertEqual(scan(t, with_metrics=False)["tells"], 1)
        self.assertEqual(scan(t, with_metrics=False, genre="general")["tells"], 0)

    def test_short_text_rating_is_stable(self):
        r = scan("Soil moisture plays a pivotal role in yield.", with_metrics=False)
        self.assertEqual(r["rating"], "light")

    def test_latex_file(self):
        r = scan(fx("paper.tex"), kind="latex", with_metrics=False)
        cats = r["counts"]
        self.assertEqual(cats.get("stock-phrase"), 1)       # highlighting the importance
        self.assertNotIn("chatbot-residue", cats)
        self.assertTrue(all(h["line"] != 2 or h["type"] != "tell-word" for h in r["hits"]))  # comment skipped

    def test_rules_json_is_js_compatible(self):
        for r in rules()["phrases"]:
            self.assertNotIn("(?P<", r["re"])  # named groups differ between Python and JS
            self.assertNotIn("(?i)", r["re"])


class TestMetrics(unittest.TestCase):
    def test_characteristics_present(self):
        r = scan(fx("human_methods.txt"))
        m = r["metrics"]
        for key in ("rhythm", "openers", "repetition", "paragraphs", "readability", "generic_phrasing", "transitions"):
            self.assertIn(key, m)
        self.assertIn("not estimate whether a text was written by AI", r["note"])

    def test_repeated_openers_and_connectors(self):
        t = " ".join(["Moreover, the model works."] * 4 + ["The end is near.", "We stop here."])
        m = metrics.analyse(t)
        self.assertIn("moreover", m["openers"]["repeated"])
        self.assertEqual(m["transitions"]["verdict"][:5], "heavy")

    def test_generic_openings(self):
        m = metrics.analyse("In recent years, deep learning has attracted increasing attention. We test it.")
        self.assertTrue(m["generic_phrasing"]["openings"])


class TestSemantic(unittest.TestCase):
    def setUp(self):
        self.bad = semantic.compare(fx("compare_original.txt"), fx("compare_bad.txt"))
        self.good = semantic.compare(fx("compare_original.txt"), fx("compare_good.txt"))

    def kinds(self, idx):
        return {f["kind"] for f in self.bad["pairs"][idx - 1]["flags"]}

    def test_hedge_removed_and_booster_added(self):
        self.assertTrue({"hedges", "boosters"} <= self.kinds(1))

    def test_number_citation_term_changes(self):
        self.assertTrue({"numbers", "citations", "terms"} <= self.kinds(2))

    def test_negation_flip(self):
        self.assertIn("negations", self.kinds(3))

    def test_invented_citation(self):
        self.assertIn("14", self.bad["document"]["citations_new"])

    def test_equation_change(self):
        self.assertIn("protected", self.kinds(5))

    def test_unrelated_rewrite(self):
        self.assertIn("rewrite", self.kinds(6))

    def test_reference_list_edit(self):
        self.assertTrue(any(f["kind"] == "references" for f in self.bad["document"]["flags"]))

    def test_good_edit_has_no_flags(self):
        self.assertEqual(self.good["flags"], {"high": 0, "medium": 0, "info": 0})

    def test_moved_number_not_flagged(self):
        r = semantic.compare("Accuracy was 91%. It was tested twice.", "It was tested twice. Accuracy was 91%.")
        self.assertEqual(r["flags"]["high"], 0)

    def test_stacked_hedge_reduction_is_medium_not_high(self):
        r = semantic.compare("The method may potentially help.", "The method may help.")
        sev = {f["severity"] for p in r["pairs"] for f in p["flags"] if f["kind"] == "hedges"}
        self.assertEqual(sev, {"medium"})


class TestDocumentedExamples(unittest.TestCase):
    """references/examples.md promises compare.py flags every incorrect edit in its table."""

    def test_every_incorrect_example_is_flagged(self):
        import re
        md = (ROOT / "skills" / "human-touch" / "references" / "examples.md").read_text(encoding="utf8")
        rows = [r for r in md.splitlines() if re.match(r"^\| \d+ \|", r)]
        self.assertGreaterEqual(len(rows), 10)
        for r in rows:
            cells = [c.strip().replace("\\\\", "\\") for c in r.strip("|").split(" | ")]
            result = semantic.compare(cells[1], cells[2])
            n = result["flags"]["high"] + result["flags"]["medium"]
            self.assertGreater(n, 0, f"example {cells[0]} not flagged: {cells[2]}")

    def test_causation(self):
        r = semantic.compare("Screen time was associated with poorer sleep.", "Screen time caused poorer sleep.")
        self.assertTrue(any(f["kind"] == "causation" for p in r["pairs"] for f in p["flags"]))


class TestCitations(unittest.TestCase):
    def test_author_year(self):
        r = citations.check(fx("cites_author_year.md"), "markdown")
        self.assertEqual(r["style"], "author-year")
        self.assertEqual(sorted(r["missing_references"]), ["Lee (2020)", "Smith (2019)"])
        self.assertEqual(len(r["uncited_references"]), 1)
        self.assertEqual(len(r["dois"]["malformed"]), 1)
        self.assertIn("'et al' without a full stop", r["style_issues"])
        self.assertEqual(len(r["claims_without_citation"]), 2)

    def test_numeric(self):
        r = citations.check(fx("cites_numeric.txt"))
        self.assertEqual(r["missing_references"], ["[7]"])
        self.assertEqual(r["uncited_references"], ["[6]"])

    def test_latex_bibitems(self):
        r = citations.check(fx("paper.tex"), "latex")
        self.assertIn("\\cite{smith2020}", r["missing_references"])
        self.assertIn("unused", r["uncited_references"])


class TestReader(unittest.TestCase):
    def _docx(self, body, foot=None):
        tmp = Path(tempfile.mkdtemp()) / "t.docx"
        with zipfile.ZipFile(tmp, "w") as z:
            z.writestr("word/document.xml", f'<w:document xmlns:w="w"><w:body>{body}</w:body></w:document>')
            if foot:
                z.writestr("word/footnotes.xml", f'<w:footnotes xmlns:w="w">{foot}</w:footnotes>')
        return tmp

    def test_split_runs_tables_and_footnotes(self):
        p = self._docx('<w:p><w:r><w:t>The study del</w:t></w:r><w:r><w:t>ves into soil.</w:t></w:r></w:p>'
                       '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Cell text</w:t></w:r></w:p></w:tc></w:tr></w:tbl>',
                       '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:t>SEP</w:t></w:r></w:p></w:footnote>'
                       '<w:footnote w:id="1"><w:p><w:r><w:t>A footnote showcases things.</w:t></w:r></w:p></w:footnote>')
        t = reader.read_text(str(p))
        self.assertIn("The study delves into soil.", t)
        self.assertIn("Cell text", t)
        self.assertIn("A footnote showcases things.", t)
        self.assertNotIn("SEP", t)

    def test_size_guard(self):
        p = Path(tempfile.mkdtemp()) / "big.docx"
        with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("word/document.xml", "a" * (reader.MAX_BYTES + 10))
        with self.assertRaises(reader.InputTooLarge):
            reader.read_text(str(p))


class TestCLIs(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, *args], capture_output=True, text=True, timeout=60,
                              encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    def test_scan_json(self):
        out = self.run_cli(str(SCRIPTS / "scan.py"), str(FIX / "human_methods.txt"), "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(json.loads(out.stdout)["tells"], 0)

    def test_compare_cli(self):
        out = self.run_cli(str(SCRIPTS / "compare.py"), str(FIX / "compare_original.txt"), str(FIX / "compare_bad.txt"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("| # | Original | Revised | Checks |", out.stdout)

    def test_cite_cli(self):
        out = self.run_cli(str(SCRIPTS / "cite.py"), str(FIX / "cites_numeric.txt"), "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(json.loads(out.stdout)["missing_references"], ["[7]"])


class TestPackaging(unittest.TestCase):
    def test_built_zips_are_readable_and_well_formed(self):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], capture_output=True, text=True, timeout=60,
                             encoding="utf-8", errors="replace")
        self.assertEqual(out.returncode, 0, out.stderr)
        z = ROOT / "dist" / "human-touch.zip"
        with zipfile.ZipFile(z) as f:
            names = f.namelist()
            tops = {n.split("/")[0] for n in names}
            self.assertEqual(tops, {"human-touch"})
            self.assertIn("human-touch/SKILL.md", names)
            self.assertIn("human-touch/scripts/humantouch/rules.json", names)
            for i in f.infolist():
                mode = (i.external_attr >> 16) & 0o777
                self.assertTrue(mode & 0o044 == 0o044, f"{i.filename} is not world-readable ({oct(mode)})")
            self.assertFalse(any("__pycache__" in n or n.endswith(".pyc") for n in names))


if __name__ == "__main__":
    unittest.main()
