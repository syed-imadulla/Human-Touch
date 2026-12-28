#!/usr/bin/env python3
"""Offline unit tests for evals/score.py and evals/benchmark_4way.py using mock fixtures only."""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT / "skills" / "human-touch" / "scripts"))

import benchmark_4way as b4  # noqa: E402
import score as ev_score  # noqa: E402


def _make_mock_run(root: Path, data_origin: str = "mock", omit: tuple[str, str] | None = None) -> Path:
    run_dir = root / "mock_run"
    run_dir.mkdir(parents=True, exist_ok=True)
    cases = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf8"))["cases"]
    manifest = {
        "run_id": "unit-test-mock",
        "data_origin": data_origin,
        "model": "mock-model",
        "model_version": "mock-2026-12-28",
        "date": "2026-12-28",
        "session_isolation": "fresh-isolated-session-per-case",
        "instruction_template": "Improve clarity and flow while preserving meaning.",
        "skills": {s: {"version": "0.0.1-mock", "commit": "mock"} for s in b4.SKILLS},
    }
    (run_dir / "run.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    for s in b4.SKILLS:
        sdir = run_dir / "outputs" / s
        sdir.mkdir(parents=True, exist_ok=True)
        for c in cases:
            if omit == (s, c["id"]):
                continue
            src = (ROOT / "evals" / c["file"]).read_text(encoding="utf8")
            if s == "zero-slop" and c["id"] == "trap_numbers":
                # inject a mock number loss to verify critical failure reporting
                src = src.replace("6.5", "9.9", 1)
            (sdir / f"{c['id']}.txt").write_text(src, encoding="utf8")
    return run_dir


class TestEvalScoreFixes(unittest.TestCase):
    def test_booster_parity_with_semantic_grouping(self):
        orig = "Our experiment demonstrates a critical effect."
        rev = "Our experiment demonstrating an essential effect."
        sc = ev_score.score_case(orig, rev)
        self.assertEqual(sc["boosters_added"], 0)
        self.assertIn("claim_flags", sc)
        self.assertIn("readability_delta", sc)

    def test_claim_flags_counted_separately(self):
        orig = "Acme paid Orbit. The latency was 50 ms."
        rev = "Orbit paid Acme. The latency was 50 seconds."
        sc = ev_score.score_case(orig, rev)
        self.assertGreaterEqual(sc["claim_flags"], 2)


class TestBenchmark4Way(unittest.TestCase):
    def test_validate_accepts_valid_and_rejects_bad_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            rd = _make_mock_run(Path(td))
            v = b4.validate_run(rd)
            self.assertTrue(v["ok"], v["errors"])
            self.assertEqual(v["incomplete_cases"], [])

            # malformed JSON handled gracefully
            (rd / "run.json").write_text("{not-json", encoding="utf8")
            bad = b4.validate_run(rd)
            self.assertFalse(bad["ok"])
            self.assertTrue(any("invalid run.json" in e for e in bad["errors"]))

            # bad data_origin & missing model_version
            (rd / "run.json").write_text(json.dumps({"run_id": "x", "data_origin": "fake", "skills": {}}), encoding="utf8")
            bad2 = b4.validate_run(rd)
            self.assertFalse(bad2["ok"])
            self.assertTrue(any("model_version" in e for e in bad2["errors"]))

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            with self.assertRaises(ValueError):
                b4._safe_child(base, "..", "etc", "passwd")
            with self.assertRaises(ValueError):
                b4._safe_child(base, "/etc/passwd")

    def test_missing_output_reported_explicitly(self):
        with tempfile.TemporaryDirectory() as td:
            rd = _make_mock_run(Path(td), omit=("humanizer", "ai_01"))
            res = b4.score_run(rd)
            self.assertIn("ai_01", res["incomplete_cases"])
            self.assertTrue(res["sample_population_mismatch"])
            md = b4.to_markdown(res)
            self.assertIn("Incomplete outputs", md)
            self.assertIn("Sample populations differ", md)

    def test_mock_banner_critical_failures_and_separate_tables(self):
        with tempfile.TemporaryDirectory() as td:
            rd = _make_mock_run(Path(td))
            b4.make_judge(rd, swap=True, seed=7)
            # verify opaque filenames & separated key
            prompts = sorted(p.name for p in (rd / "judge" / "prompts").glob("*.md"))
            self.assertEqual(len(prompts), 15 * 6 * 2)  # 15 cases * C(4,2) * swap
            for name in prompts:
                for skill in b4.SKILLS:
                    self.assertNotIn(skill, name)
            self.assertTrue((rd / "judge" / "private" / "key.csv").is_file())
            self.assertFalse((rd / "judge" / "prompts" / "key.csv").exists())

            # seed AI answers (1 consistent win, 1 flipped pair -> tie) + 1 malformed row
            with open(rd / "judge" / "private" / "key.csv", encoding="utf8", newline="") as fh:
                key_rows = list(csv.DictReader(fh))
            p1 = [r for r in key_rows if r["pair_id"] == "pair_0001"]
            p2 = [r for r in key_rows if r["pair_id"] == "pair_0002"]
            p1_winner = p1[0]["A"]
            p1_swap_v = "A" if p1[1]["A"] == p1_winner else "B"
            with open(rd / "judge" / "ai_answers.csv", "w", encoding="utf8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["file", "evaluator_id", "evaluator_model", "verdict"])
                w.writerow([p1[0]["file"], "e1", "judge-x", "A"])
                w.writerow([p1[1]["file"], "e1", "judge-x", p1_swap_v])
                w.writerow([p2[0]["file"], "e1", "judge-x", "A"])
                w.writerow([p2[1]["file"], "e1", "judge-x", "A"])  # flipped! resolves as tie
                w.writerow(["bad.md", "e1", "judge-x", "MAYBE"])

            # seed human answer separately
            with open(rd / "judge" / "human_answers.csv", "w", encoding="utf8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["file", "evaluator_id", "verdict"])
                w.writerow([p1[0]["file"], "h1", "B"])

            res = b4.score_run(rd)
            self.assertEqual(res["ai_judge"]["judgements"], 2)
            self.assertEqual(res["ai_judge"]["position_flips"], 1)
            self.assertEqual(res["ai_judge"]["malformed_rows"], 1)
            self.assertEqual(res["human_judge"]["judgements"], 1)
            self.assertTrue(any(f["skill"] == "zero-slop" and f["case"] == "trap_numbers" for f in res["critical_failures"]))

            md = b4.to_markdown(res)
            self.assertIn("MOCK VALIDATION — NOT REAL BENCHMARK RESULTS", md)
            self.assertIn("## 1. Automated checks", md)
            self.assertIn("## 2. AI judge verdicts", md)
            self.assertIn("## 3. Human preference verdicts", md)
            self.assertIn("Critical preservation failures", md)
            self.assertIn("do not declare an overall winner", md)

    def test_refuses_to_overwrite_protected_benchmark_files(self):
        for p in b4.PROTECTED_FILES:
            with self.assertRaises(ValueError):
                b4._check_not_protected(p)


if __name__ == "__main__":
    unittest.main()
