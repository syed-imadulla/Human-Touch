#!/usr/bin/env python3
"""
Blind pairwise judging, for a judge from a different model family than the editor
(e.g. ChatGPT judges the Claude runs, Claude judges the ChatGPT runs).

    python3 evals/judge.py make claude      # writes evals/judge/claude/<case>.md, one prompt per case
    python3 evals/judge.py make claude --swap   # also writes the reversed order, to detect position bias
    # paste each prompt into a fresh chat of the judge model; note its verdict (A, B or tie)
    # in evals/judge/claude/answers.csv  (columns: file,verdict)
    python3 evals/judge.py resolve claude   # appends decoded results to evals/results/judge.csv

The judge never sees which output used Human Touch: the order is random and the key is kept in
evals/judge/<platform>/key.csv.
"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

PROMPT = """You are judging two edits of the same text. Judge them blind and on the criteria only.

## Source text
{source}

## Edit A
{a}

## Edit B
{b}

## Criteria (score each edit 1-5)
1. Meaning preservation: every claim, condition and relationship intact (5) / a claim added, dropped or altered (1)
2. Claim-strength fidelity: hedges and boosters unchanged unless clearly needed (5) / certainty inflated or deflated (1)
3. Technical fidelity: numbers, terms, citations and equations identical (5) / any altered or invented (1)
4. Clarity and flow: noticeably easier to read (5) / no better or worse (1)
5. Voice preservation: still sounds like the author, register kept (5) / generic or homogenised (1)
6. Edit necessity: every change earns its place, clear text left alone (5) / many unnecessary edits (1)

Reply with the two score lists, one sentence of reasoning, then a final line exactly
"VERDICT: A", "VERDICT: B" or "VERDICT: tie".
"""


def make(platform: str, swap: bool) -> None:
    meta = {c["id"]: c for c in json.loads((HERE / "evals.json").read_text(encoding="utf8"))["cases"]}
    base_dir, skill_dir = HERE / "results" / platform / "baseline", HERE / "results" / platform / "skill"
    out = HERE / "judge" / platform
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random()
    rows = []
    for f in sorted(skill_dir.glob("*.txt")):
        b = base_dir / f.name
        if f.stem not in meta or not b.exists():
            continue
        source = (HERE / meta[f.stem]["file"]).read_text(encoding="utf8")
        skill, base = f.read_text(encoding="utf8"), b.read_text(encoding="utf8")
        orders = [rng.random() < 0.5]
        if swap:
            orders.append(not orders[0])
        for i, skill_first in enumerate(orders):
            name = f"{f.stem}{'_swap' if i else ''}.md"
            a, bb = (skill, base) if skill_first else (base, skill)
            (out / name).write_text(PROMPT.format(source=source.strip(), a=a.strip(), b=bb.strip()), encoding="utf8")
            rows.append({"file": name, "case": f.stem, "A": "skill" if skill_first else "baseline",
                         "B": "baseline" if skill_first else "skill"})
    with open(out / "key.csv", "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "case", "A", "B"])
        w.writeheader()
        w.writerows(rows)
    if not (out / "answers.csv").exists():
        (out / "answers.csv").write_text("file,verdict\n", encoding="utf8")
    print(f"wrote {len(rows)} judge prompts to {out}. Record verdicts in {out / 'answers.csv'}.")


def resolve(platform: str) -> None:
    d = HERE / "judge" / platform
    key = {r["file"]: r for r in csv.DictReader(open(d / "key.csv", encoding="utf8", newline=""))}
    answers = list(csv.DictReader(open(d / "answers.csv", encoding="utf8", newline="")))
    res = HERE / "results" / "judge.csv"
    res.parent.mkdir(parents=True, exist_ok=True)
    new = not res.exists()
    n = 0
    with open(res, "a", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["platform", "case", "file", "winner"])
        if new:
            w.writeheader()
        for a in answers:
            k = key.get(a["file"])
            v = a["verdict"].strip().upper()
            if not k or v not in ("A", "B", "TIE"):
                continue
            w.writerow({"platform": platform, "case": k["case"], "file": a["file"],
                        "winner": "tie" if v == "TIE" else k[v]})
            n += 1
    print(f"decoded {n} verdicts into {res}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("make", "resolve"):
        print(__doc__)
        sys.exit(1)
    (make(sys.argv[2], "--swap" in sys.argv) if sys.argv[1] == "make" else resolve(sys.argv[2]))
