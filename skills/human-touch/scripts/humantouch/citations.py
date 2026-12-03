"""Citation and reference-list checks. Format and consistency only.

Checks
  matching     in-text citations with no reference entry, and entries never cited
               (numeric [1], author-year (Smith, 2020) / Smith et al. (2020), LaTeX \\cite)
  dois         DOI strings that are malformed (spaces, trailing punctuation, bad prefix)
  style        mixed citation styles, "et al" without a full stop, "&" vs "and"
  claims       sentences that make a general research claim with no citation
  entries      reference fields parsed (authors, year, title, venue, volume, pages, DOI)
  order        numeric citations in order of first appearance; gaps and repeats in numbering
  duplicates   the same work listed twice (same DOI or near-identical title)
  did you mean a near match for a citation with no entry (year off by one, misspelt name)
  bib          required BibTeX fields that are missing
  managed      Zotero / Mendeley / EndNote citations found in Word field codes

Nothing here confirms that a reference exists, is correct, or supports the claim. DOIs are
checked for format only, never looked up.
"""
from __future__ import annotations

import re
from collections import Counter

from . import refs as R
from .patterns import rules
from .protect import mask_protected, reference_section
from .semantic import CITE_PATTERNS
from .text import sentences

DOI_RE = re.compile(r"(?:doi:\s*|https?://(?:dx\.)?doi\.org/)?(10\.[^\s,;]*)", re.I)
DOI_VALID = re.compile(r"^10\.\d{4,9}/[-._;()/:<>A-Za-z0-9]+$")
YEAR_RE = re.compile(r"\b(1[89]\d{2}|20\d{2})[a-z]?\b")


def _numeric_cites(text: str) -> Counter:
    out = Counter()
    for m in CITE_PATTERNS[1].finditer(text):
        for part in re.split(r"\s*,\s*", m.group(1)):
            r = re.split(r"\s*[-–]\s*", part)
            if len(r) == 2 and r[0].isdigit() and r[1].isdigit() and 0 <= int(r[1]) - int(r[0]) < 200:
                for n in range(int(r[0]), int(r[1]) + 1):
                    out[n] += 1
            elif part.strip().isdigit():
                out[int(part.strip())] += 1
    return out


def _author_year_cites(text: str) -> Counter:
    out = Counter()
    for m in CITE_PATTERNS[2].finditer(text):
        for item in re.split(r"\s*;\s*", m.group(1)):
            name = re.match(r"[A-Z][A-Za-z'’-]+", item)
            year = re.search(r"\d{4}[a-z]?", item)
            if name and year:
                out[(name.group(0).lower(), year.group(0))] += 1
    for m in CITE_PATTERNS[3].finditer(text):
        name = re.match(r"[A-Z][A-Za-z'’-]+", m.group(1))
        if name and name.group(0).lower() not in {"table", "figure", "fig", "section", "equation", "eq", "in", "see", "and"}:
            out[(name.group(0).lower(), m.group(2))] += 1
    return out


def _latex_keys(text: str) -> Counter:
    out = Counter()
    for m in CITE_PATTERNS[0].finditer(text):
        for k in m.group(1).split(","):
            if k.strip():
                out[k.strip()] += 1
    return out


def _ref_entries(refs: str) -> list[str]:
    if "\\bibitem" in refs:
        return re.findall(r"\\bibitem(?:\[[^\]]*\])?\{[^}]*\}[^\\]*", refs)
    entries, cur = [], []
    for line in refs.split("\n"):
        if not line.strip():
            if cur:
                entries.append(" ".join(cur))
                cur = []
            continue
        starts_new = re.match(r"^\s*(\[\d+\]|\d+\.\s|[A-Z][A-Za-z'’-]+,\s)", line)
        if starts_new and cur:
            entries.append(" ".join(cur))
            cur = []
        cur.append(line.strip())
    if cur:
        entries.append(" ".join(cur))
    return [e for e in entries if len(e) > 10]


def _parse_bib(bib_text: str) -> set:
    return set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib_text))


def _numeric_first_seen(text: str) -> list[int]:
    seen = []
    for m in CITE_PATTERNS[1].finditer(text):
        for part in re.split(r"\s*,\s*", m.group(1)):
            r = re.split(r"\s*[-–]\s*", part)
            nums = list(range(int(r[0]), int(r[1]) + 1)) if len(r) == 2 and r[0].isdigit() and r[1].isdigit() and 0 <= int(r[1]) - int(r[0]) < 200 else ([int(part)] if part.strip().isdigit() else [])
            for n in nums:
                if n not in seen:
                    seen.append(n)
    return seen


def check(text: str, kind: str = "text", bib_text: str = "", fields: list | None = None) -> dict:
    refs_raw = reference_section(text)
    masked_body, _ = mask_protected(text, kind)  # masks the reference list
    # keep citation keys in the body for matching: rebuild body without reference section
    body = text[: text.find(refs_raw)] if refs_raw and refs_raw in text else text
    entries = _ref_entries(refs_raw) if refs_raw else []

    report = {"style": None, "in_text": 0, "references": len(entries),
              "missing_references": [], "uncited_references": [],
              "dois": {"found": 0, "malformed": []}, "style_issues": [], "claims_without_citation": [],
              "did_you_mean": [], "order_issues": [], "duplicates": [], "bib_missing_fields": [],
              "managed": None, "entries": [],
              "note": "Format and consistency checks only. Nothing here confirms that a reference supports the claim."}

    parsed = [R.parse(e) for e in entries]
    report["entries"] = parsed
    num, ay, keys = _numeric_cites(body), _author_year_cites(body), _latex_keys(body)
    styles = [s for s, c in (("numeric", num), ("author-year", ay), ("latex", keys)) if c]
    report["style"] = styles[0] if len(styles) == 1 else ("mixed: " + " + ".join(styles) if styles else "none found")
    if len(styles) > 1 and "latex" not in styles:
        report["style_issues"].append("mixed numeric and author-year citations")
    report["in_text"] = sum(num.values()) + sum(ay.values()) + sum(keys.values())

    if num and entries and (any(p.get("number") for p in parsed) or not ay):
        listed = set()
        for i, e in enumerate(entries, 1):
            m = re.match(r"^\s*\[?(\d+)[\].]", e)
            listed.add(int(m.group(1)) if m else i)
        report["missing_references"] += [f"[{n}]" for n in sorted(set(num) - listed)]
        report["uncited_references"] += [f"[{n}]" for n in sorted(listed - set(num))]
        listed_seq = [p.get("number") for p in parsed if p.get("number")]
        report["order_issues"] += R.numeric_order(_numeric_first_seen(body), listed_seq)
    if ay and entries:
        low_entries = [e.lower() for e in entries]
        for (name, year) in sorted(ay):
            if not any(name in e[:120] and year[:4] in e for e in low_entries):
                report["missing_references"].append(f"{name.title()} ({year})")
                hint = R.did_you_mean(name, year, parsed)
                if hint:
                    report["did_you_mean"].append(hint)
        for e in entries:
            first = re.match(r"\s*([A-Z][A-Za-z'’-]+)", e)
            year = YEAR_RE.search(e)
            if first and year and (first.group(1).lower(), year.group(0)) not in ay \
                    and not any(n == first.group(1).lower() and y[:4] == year.group(0)[:4] for n, y in ay):
                report["uncited_references"].append(e[:70] + ("…" if len(e) > 70 else ""))
    if keys:
        defined = set(re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]*)\}", text)) | _parse_bib(bib_text)
        if defined:
            report["missing_references"] += [f"\\cite{{{k}}}" for k in sorted(set(keys) - defined)]
            report["uncited_references"] += [k for k in sorted(defined - set(keys))]
        else:
            report["style_issues"].append("LaTeX citation keys found but no .bib or \\bibitem list to check against (pass --bib refs.bib)")
    if bib_text:
        report["bib_missing_fields"] = R.bib_missing(R.bib_entries(bib_text))
    if parsed:
        report["style_issues"] += R.style_issues(parsed)
        report["duplicates"] = R.duplicates(parsed)
    if fields:
        mg = R.managed(fields)
        if mg["total"] or mg["bibliography_field"]:
            report["managed"] = mg
            if mg["total"] and not entries:
                report["style_issues"].append("citations come from a reference manager; refresh its bibliography before checking")
    if (num or ay) and not entries and not (report["managed"] and report["managed"]["total"]):
        report["style_issues"].append("in-text citations found but no reference list was detected")

    for m in DOI_RE.finditer(re.sub(r"https?://(?!(?:dx\.)?doi\.org)\S+", " ", text)):
        doi = m.group(1)
        report["dois"]["found"] += 1
        clean = doi.rstrip(".,;:)]")
        if not DOI_VALID.match(clean):
            report["dois"]["malformed"].append(doi)
    if re.search(r"\bet al(?!\.)\b", body):
        report["style_issues"].append("'et al' without a full stop")
    amp = len(re.findall(r"\([A-Z][^()]*&[^()]*\d{4}\)", body))
    andc = len(re.findall(r"\([A-Z][^()]* and [^()]*\d{4}\)", body))
    if amp and andc:
        report["style_issues"].append("both '&' and 'and' used inside parenthetical citations")

    cues = [re.compile(p, re.I) for p in rules()["claim_cues"]]
    for s in sentences(masked_body):
        if any(c.search(s.text) for c in cues):
            raw = text[s.start: s.start + len(s.text) + 3]
            if not (CITE_PATTERNS[1].search(raw) or CITE_PATTERNS[2].search(raw) or CITE_PATTERNS[3].search(raw) or "\\cite" in raw):
                report["claims_without_citation"].append({"line": s.line, "sentence": s.text[:160]})
    return report
