#!/usr/bin/env python3
"""Checks for Human Touch: skill metadata, scanner behaviour, then the full unittest suite.

Run: python3 tests/test_scan.py   (this is what CI runs)
"""
import os
import subprocess
import importlib.util
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _s in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252; we print ✓
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
SKILL = ROOT / "skills" / "human-touch"

spec = importlib.util.spec_from_file_location("scan", SKILL / "scripts" / "scan.py")
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

failures = []


def check(name, cond):
    print(("  ✓ " if cond else "  ✗ ") + name)
    if not cond:
        failures.append(name)


print("Skill metadata")
text = (SKILL / "SKILL.md").read_text(encoding="utf8")
fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
check("SKILL.md has frontmatter", bool(fm))
meta = dict(re.findall(r"^(\w+): (.*)$", fm.group(1), re.M)) if fm else {}
check("name is human-touch", meta.get("name") == "human-touch")
check("description present and ≤ 1024 chars", 0 < len(meta.get("description", "")) <= 1024)
check("SKILL.md under 500 lines", len(text.splitlines()) < 500)
for ref in sorted(set(re.findall(r"`references/([\w-]+\.md)`", text))):
    check(f"referenced file exists: {ref}", (SKILL / "references" / ref).exists())

print("Scanner")
ai = ("In today's fast-paced world, AI plays a pivotal role in healthcare — transforming care. "
      "This study delves into the data, highlighting the importance of robust models. "
      "Moreover, experts agree this may potentially help. I hope this helps!")
r = scan.scan(ai)
types = r["counts"]
check("finds em dash", types.get("em-dash", 0) == 1)
# v2 counts overlapping hits once: "pivotal" inside "plays a pivotal role" is not a second tell
check("finds tell words (delves, moreover)", types.get("tell-word", 0) == 2)
check("finds stock phrases", types.get("stock-phrase", 0) >= 2)
# ", highlighting the importance of" is one tell, counted as the longer stock phrase
check("-ing rider counted once", types.get("ing-tail", 0) + types.get("stock-phrase", 0) == 3)
check("finds hedge stack", types.get("hedge-stack", 0) == 1)
check("finds chatbot residue", types.get("chatbot-residue", 0) == 1)
check("finds vague attribution", types.get("vague-attribution", 0) == 1)
check("robust is a check, not a tell", types.get("check-word", 0) == 1)
check("AI sample rated heavy", r["rating"] == "heavy")

clean = ("We tested whether inoculating wheat with Bacillus strain X raises grain yield. "
         "Across three seasons, inoculated plots yielded 12% more grain than controls (p = 0.03). "
         "The effect was largest in the driest year. We think water retention explains most of it, "
         "although we did not measure soil moisture. Trials on clay soils are the next step.")
r2 = scan.scan(clean)
check("clean sample has zero tells", r2["tells"] == 0)
check("clean sample rated clean", r2["rating"] == "clean")
check("statistics 'significant' not counted as tell",
      scan.scan("The difference was statistically significant (p < 0.01).")["tells"] == 0)

print("Packaging")
subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True, capture_output=True)
skill_zip = ROOT / "docs" / "downloads" / "human-touch.zip"
plugin_zip = ROOT / "docs" / "downloads" / "human-touch-plugin.zip"
with zipfile.ZipFile(skill_zip) as z:
    names = set(z.namelist())
check("human-touch.zip has human-touch/SKILL.md", "human-touch/SKILL.md" in names)
with zipfile.ZipFile(plugin_zip) as z:
    pnames = set(z.namelist())
check("human-touch-plugin.zip has .claude-plugin/plugin.json", ".claude-plugin/plugin.json" in pnames)
check("human-touch-plugin.zip has skills/human-touch/SKILL.md", "skills/human-touch/SKILL.md" in pnames)

print("Protected regions")
doc = open(ROOT / "tests" / "fixtures" / "protected.md", encoding="utf8").read()
r3 = scan.scan(doc, markdown_file=True)
check("code, math, URLs, citation keys and references skipped", r3["tells"] == 3)
check("reports what was skipped", {"code blocks", "inline math", "URLs", "reference list"} <= set(r3["skipped"]))
check("prose tells still found (dash, delves, -ing rider)", r3["counts"].get("em-dash") == 1 and r3["counts"].get("stock-phrase") == 1)
check("'$5' money is not treated as math", "costs $5" in doc and r3["tells"] == 3)
check("headings in .md files are not flagged", r3["counts"].get("markdown/heading", 0) == 0)

for suite in ("test_engine.py", "test_v21.py"):
    print(f"\nUnit tests (tests/{suite})")
    unit = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-p", suite],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    summary = [l for l in unit.stderr.splitlines() if l.startswith(("Ran ", "OK", "FAILED"))]
    print("  " + " · ".join(summary))
    if unit.returncode != 0:
        print(unit.stderr[-4000:])
        failures.append(suite)

print()
if failures:
    print(f"{len(failures)} check(s) failed")
    sys.exit(1)
print("All checks passed")
