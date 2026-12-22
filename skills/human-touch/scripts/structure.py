#!/usr/bin/env python3
"""
human-touch structure: a read-only map of how a document is organised, before any line edit.

Usage:
    python3 structure.py paper.docx            # outline + questions for the author
    python3 structure.py essay.md --json       # machine-readable

It shows each section with the first sentence of every paragraph (the "topic sentence"), then
asks about: where the paper first says what it does, how often that is restated, research
questions or hypotheses that are never answered, figures stated only in the abstract or
conclusion, a missing limitations statement, and paragraph shape. It never edits the text and
gives no score: structure is the author's decision.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch import __version__  # noqa: E402
from humantouch.patterns import rules  # noqa: E402
from humantouch.protect import mask_protected  # noqa: E402
from humantouch.reader import InputTooLarge, kind_of, read_text  # noqa: E402
from humantouch.text import paragraphs, section_at, sections, sentences  # noqa: E402

AIM = re.compile(r"(?i)\b(?:we (?:propose|present|introduce|investigate|examine|study|explore|describe|report|develop|evaluate|argue)|"
                 r"this (?:paper|study|article|work|thesis|chapter|report|essay) (?:proposes|presents|introduces|investigates|examines|"
                 r"studies|explores|describes|reports|develops|evaluates|argues|aims|addresses|asks)|"
                 r"(?:the )?(?:aim|goal|purpose|objective)s? of (?:this|the present|our) (?:paper|study|work|article|thesis)|"
                 r"our (?:main )?contributions? (?:is|are)|here,? we\b)")
RQ = re.compile(r"\b(RQ\s?\d+|H\s?\d+[a-z]?)\b")
LIMIT = re.compile(r"(?i)\blimitation|\bcaveat|\bshortcoming|\bthreats? to validity\b")
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?%?")


def _short(s: str, n: int = 18) -> str:
    s = re.sub(r"\\(?:sub)*section\*?\{[^}]*\}|^#+\s.*?$", " ", s, flags=re.M)
    w = re.sub(r"\s+([.,;:])", r"\1", s).split()
    return " ".join(w[:n]) + (" …" if len(w) > n else "")


def analyse(text: str, kind: str = "text") -> dict:
    masked, _ = mask_protected(text, kind)
    R = rules()
    secs = sections(masked, R["section_names"])
    paras = paragraphs(masked)
    sents = sentences(masked)
    n = max(len(masked), 1)
    total_words = len(masked.split())

    outline: list[dict] = []
    for start, para in paras:
        sec = section_at(start, secs)
        ps = [s for s in sents if start <= s.start < start + len(para)]
        if not ps:
            continue
        words = len(para.split())
        if words < 4 and len(ps) == 1 and not ps[0].text.rstrip().endswith((".", "?", "!")):
            continue  # a heading line
        if not outline or outline[-1]["section"] != sec:
            outline.append({"section": sec, "words": 0, "paragraphs": []})
        outline[-1]["words"] += words
        outline[-1]["paragraphs"].append({"line": ps[0].line, "words": words, "sentences": len(ps),
                                          "topic": _short(ps[0].text)})

    questions: list[str] = []
    aims = [s for s in sents if AIM.search(s.text)]
    if not aims:
        questions.append("No sentence says what this piece does (for example 'This paper examines…' or 'We propose…'). "
                         "Would a reader know the aim after the first paragraph?")
    else:
        first = aims[0]
        share = first.start / n
        where = section_at(first.start, secs)
        if share > 0.3:
            questions.append(f"The aim is first stated at {int(share * 100)}% of the text (line {first.line}, {where}). "
                             "Readers usually expect it in the abstract or introduction. Move it earlier?")
        if len(aims) > 4:
            questions.append(f"The aim is restated {len(aims)} times (lines {', '.join(str(a.line) for a in aims[:6])}). "
                             "Does each restatement add something?")

    intro_end = next((s for s, name in secs if name not in ("body", "abstract", "introduction")), n)
    early = {m.group(1).replace(" ", "").upper() for m in RQ.finditer(masked[:intro_end])}
    later = {m.group(1).replace(" ", "").upper() for m in RQ.finditer(masked[intro_end:])}
    if intro_end < n:
        missing = sorted(early - later)
        if missing:
            questions.append(f"{', '.join(missing)} {'is' if len(missing) == 1 else 'are'} set up early but never mentioned "
                             "again. Where is each one answered?")

    by_sec: dict = {}
    for s in sents:
        by_sec.setdefault(section_at(s.start, secs), []).append(s.text)
    names = set(by_sec)
    if {"abstract", "conclusion"} & names and len(names - {"abstract", "conclusion", "body"}) >= 1:
        body_nums = {m.group(0) for k, v in by_sec.items() if k not in ("abstract", "conclusion") for x in v for m in NUM.finditer(x)}
        only = []
        for k in ("abstract", "conclusion"):
            for x in by_sec.get(k, []):
                only += [m.group(0) for m in NUM.finditer(x) if m.group(0) not in body_nums and not re.fullmatch(r"(19|20)\d\d|\d", m.group(0))]
        if only:
            questions.append(f"Figure(s) {', '.join(sorted(set(only))[:6])} appear only in the abstract or conclusion. "
                             "Where in the body is each one reported?")

    academic = bool(names & {"methods", "results", "discussion", "introduction"})
    if academic and total_words > 1500 and not LIMIT.search(masked):
        questions.append("No limitations are stated. Reviewers usually look for them in the discussion. What are the main ones?")

    long_p = [p for sec in outline for p in sec["paragraphs"] if p["words"] > 250]
    if long_p:
        questions.append(f"{len(long_p)} paragraph(s) run over 250 words (line {', '.join(str(p['line']) for p in long_p[:5])}). "
                         "Does each still make one point?")
    single = [p for sec in outline for p in sec["paragraphs"] if p["sentences"] == 1 and p["words"] > 8]
    if academic and len(single) >= 3:
        questions.append(f"{len(single)} one-sentence paragraphs (line {', '.join(str(p['line']) for p in single[:5])}). "
                         "Do they belong with a neighbour?")

    return {"version": __version__, "words": total_words, "sections": outline, "aim_lines": [a.line for a in aims],
            "questions": questions,
            "note": "A read-only map for the author. It gives no score and never edits; structure is the author's decision."}


def print_report(r: dict) -> None:
    print(f"\nhuman-touch structure v{r['version']}: {r['words']} words, {len(r['sections'])} section(s)\n")
    for sec in r["sections"]:
        print(f"  {sec['section'].upper()}  ({sec['words']} words, {len(sec['paragraphs'])} paragraph(s))")
        for p in sec["paragraphs"]:
            print(f"    L{p['line']:<5} {p['topic']}")
    print("\n  Questions for the author")
    for q in r["questions"] or ["Nothing stands out."]:
        print(f"  - {q}")
    print(f"\n  {r['note']}\n")


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    try:
        text = read_text(args[0])
    except (OSError, InputTooLarge) as e:
        print(f"human-touch structure: {e}", file=sys.stderr)
        return 1
    r = analyse(text, kind_of(args[0]) if args[0] != "-" else "text")
    if "--json" in argv:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print_report(r)
    return 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
