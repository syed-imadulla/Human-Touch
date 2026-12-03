"""Document-wide consistency checks.

Sentence-by-sentence checks miss knock-on errors: a value edited in the Results but not in the
Abstract, a sample size that differs between sections, an abbreviation defined twice. These checks
look across the whole document. They are heuristics: every finding is something to look at, not
proof of an error (a subgroup can legitimately have a different n).

check(text)                       -> list of findings for one document
new_issues(original, revised)     -> findings present in the revision but not the original
"""
from __future__ import annotations

import re

from .patterns import rules
from .protect import mask_protected
from .text import sections

# A result-like number: percentages, decimals, p-values, n =, values with units of count.
RESULT_RE = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?\s?%|\d+\.\d+|p\s?[<=>]\s?0?\.\d+|n\s?=\s?\d[\d,]*)", re.I)
COUNT_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)\s+(participants|patients|subjects|respondents|students|"
                      r"children|adults|women|men|images|samples|documents|articles|papers|sentences|records|"
                      r"interviews|households|schools|hospitals|sites|countries|languages)\b", re.I)
DEF_RE = re.compile(r"\b([A-Za-z][A-Za-z\- ]{3,80}?)\s\(([A-Z][A-Za-z0-9]{1,9}s?)\)")
SPELLING = [("analyse", "analyze"), ("behaviour", "behavior"), ("colour", "color"), ("modelling", "modeling"),
            ("centre", "center"), ("optimise", "optimize"), ("organisation", "organization"),
            ("randomised", "randomized"), ("characterise", "characterize"), ("generalise", "generalize"),
            ("labelled", "labeled"), ("favour", "favor"), ("normalise", "normalize"), ("utilise", "utilize")]
SUMMARY_SECTIONS = {"abstract", "conclusion"}
BODY_SECTIONS = {"introduction", "methods", "results", "discussion", "body", "related"}


def _norm_num(s: str) -> str:
    return re.sub(r"\s", "", s.lower()).replace(",", "")


def _by_section(text: str):
    secs = sections(text, rules()["section_names"])
    out = []
    for i, (start, name) in enumerate(secs):
        end = secs[i + 1][0] if i + 1 < len(secs) else len(text)
        out.append((name, text[start:end]))
    return out


def check(text: str, kind: str = "text") -> list:
    masked, _ = mask_protected(text, kind)
    parts = _by_section(masked)
    names = {n for n, _ in parts}
    findings = []

    # 1. Result values stated in the abstract/conclusion but nowhere in the body.
    if names & SUMMARY_SECTIONS and names & (BODY_SECTIONS - {"body"}):
        body_vals = {_norm_num(m.group(1)) for n, t in parts if n in BODY_SECTIONS for m in RESULT_RE.finditer(t)}
        for n, t in parts:
            if n not in SUMMARY_SECTIONS:
                continue
            for m in RESULT_RE.finditer(t):
                v = _norm_num(m.group(1))
                if v not in body_vals:
                    findings.append({"kind": "summary-value", "detail": f"{n} states {m.group(1).strip()} but the body never does; check it matches the results"})

    # 2. The same counted thing with different counts in different sections.
    counts = {}
    for n, t in parts:
        for m in COUNT_RE.finditer(t):
            counts.setdefault(m.group(2).lower().rstrip("s"), {}).setdefault(m.group(1).replace(",", ""), set()).add(n)
    for noun, vals in counts.items():
        if len(vals) > 1:
            secs = {s for v in vals.values() for s in v}
            if len(secs) > 1:
                desc = ", ".join(f"{v} ({'/'.join(sorted(s))})" for v, s in sorted(vals.items(), key=lambda x: int(x[0])))
                findings.append({"kind": "count-mismatch", "detail": f"{noun}s counted differently across sections: {desc}; fine for subgroups, otherwise make them match"})

    # 3. Abbreviations defined more than once, or with different expansions.
    defs = {}
    for m in DEF_RE.finditer(masked):
        acr = m.group(2).rstrip("s") if m.group(2)[:-1].isupper() and m.group(2).endswith("s") else m.group(2)
        words = m.group(1).split()
        expansion = " ".join(words[-len(acr):]).lower() if len(words) >= len(acr) else m.group(1).lower()
        defs.setdefault(acr, []).append(expansion)
    for acr, exps in defs.items():
        if len(exps) > 1:
            if len(set(exps)) > 1:
                findings.append({"kind": "abbreviation", "detail": f"{acr} is defined with different expansions: " + " / ".join(sorted(set(exps)))})
            else:
                findings.append({"kind": "abbreviation", "detail": f"{acr} is defined {len(exps)} times; define it once, at first use"})

    # 4. Mixed British and American spelling.
    low = masked.lower()
    mixed = [f"{uk}/{us}" for uk, us in SPELLING
             if re.search(rf"\b{uk[:-1]}\w*", low) and re.search(rf"\b{us[:-1]}\w*", low)
             and re.search(rf"\b{uk}", low) and re.search(rf"\b{us}", low)]
    if mixed:
        findings.append({"kind": "spelling", "detail": "mixed British and American spelling: " + ", ".join(mixed)})
    return findings


def new_issues(original: str, revised: str, kind: str = "text") -> list:
    before = {(f["kind"], f["detail"]) for f in check(original, kind)}
    return [f for f in check(revised, kind) if (f["kind"], f["detail"]) not in before]
