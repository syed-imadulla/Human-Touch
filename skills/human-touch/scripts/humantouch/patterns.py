"""Writing-pattern detection with strength tiers.

Rules live in rules.json (shared with the website). Each hit has a category and a tier:

  strong  counted on a single occurrence
  weak    counted only when another, unrelated category appears in the same paragraph;
          otherwise reported as "minor" and left alone

Overlapping hits are counted once (a tell word inside a matched stock phrase is not a
second tell). Technical and context words are reported as checks, never as tells.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from .protect import mask_protected
from .text import paragraphs

RULES_PATH = Path(__file__).with_name("rules.json")


@dataclass
class Hit:
    cat: str
    tier: str          # strong | weak | check
    line: int
    start: int         # absolute character offset
    end: int
    match: str
    fix: str
    paragraph: int = -1
    status: str = ""   # counted | minor | check

    def as_dict(self) -> dict:
        d = asdict(self)
        d["type"] = d.pop("cat")  # backwards-compatible key name
        return d


@lru_cache(maxsize=1)
def rules() -> dict:
    data = json.loads(RULES_PATH.read_text(encoding="utf8"))
    compiled = []
    for r in data["phrases"]:
        flags = re.M if r.get("case") else re.M | re.I
        compiled.append({**r, "rx": re.compile(r["re"], flags)})
    data["_compiled"] = compiled
    return data


def _line_index(text: str):
    starts = [0] + [m.end() for m in re.finditer(r"\n", text)]

    def line_of(off: int) -> int:
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= off:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    return line_of


def find_hits(text: str, kind: str = "text") -> tuple[list[Hit], list[str], str]:
    """Return (hits, skipped_regions, masked_text). Hits have status set."""
    R = rules()
    masked, skipped = mask_protected(text, kind)
    line_of = _line_index(masked)
    raw: list[Hit] = []

    for r in R["_compiled"]:
        if r.get("skip_in_markdown") and kind == "markdown":
            continue
        for m in r["rx"].finditer(masked):
            if not m.group(0).strip():
                continue
            raw.append(Hit(r["cat"], r["tier"], line_of(m.start()), m.start(), m.end(), m.group(0).strip()[:80], r["fix"]))

    tell, ctx, tech = R["tell_words"], R["context_words"], set(R["technical_words"])
    for m in re.finditer(r"[A-Za-z][A-Za-z-]+", masked):
        w = m.group(0).lower()
        if w in tell:
            raw.append(Hit("tell-word", "weak", line_of(m.start()), m.start(), m.end(), m.group(0), tell[w]))
        elif w in ctx and not w.startswith("_"):
            raw.append(Hit("context-word", "check", line_of(m.start()), m.start(), m.end(), m.group(0), ctx[w]))
        elif w in tech:
            raw.append(Hit("check-word", "check", line_of(m.start()), m.start(), m.end(), m.group(0), "keep only if used in its technical sense"))

    # mixed straight/curly quotes in one line (weak)
    off = 0
    for i, line in enumerate(masked.split("\n"), 1):
        if ('“' in line or '”' in line) and '"' in line:
            raw.append(Hit("mixed-quotes", "weak", i, off, off + len(line), line.strip()[:40], "make quotes consistent"))
        off += len(line) + 1

    hits = _dedupe(raw)
    _assign_paragraphs(hits, masked)
    _apply_tiers(hits)
    hits.sort(key=lambda h: (h.start, h.end))
    return hits, skipped, masked


def _dedupe(raw: list[Hit]) -> list[Hit]:
    """Count overlapping hits once: keep the longest span. Punctuation hits always stay."""
    keep: list[Hit] = []
    punct = {"em-dash", "en-dash-as-em", "odd-unicode", "mixed-quotes"}
    others = sorted((h for h in raw if h.cat not in punct and h.tier != "check"), key=lambda h: (-(h.end - h.start), h.start))
    taken: list[tuple[int, int]] = []
    for h in others:
        if any(h.start < e and s < h.end for s, e in taken):
            continue
        taken.append((h.start, h.end))
        keep.append(h)
    # checks are dropped if inside a counted span (e.g. 'significant' in 'plays a significant role')
    for h in raw:
        if h.cat in punct:
            keep.append(h)
        elif h.tier == "check" and not any(h.start < e and s < h.end for s, e in taken):
            keep.append(h)
    return keep


def _assign_paragraphs(hits: list[Hit], masked: str) -> None:
    paras = paragraphs(masked)
    bounds = [(s, s + len(p)) for s, p in paras]
    for h in hits:
        for idx, (s, e) in enumerate(bounds):
            if s <= h.start < e:
                h.paragraph = idx
                break


def _apply_tiers(hits: list[Hit]) -> None:
    def key(h: Hit) -> str:
        # different tell words are different tells; repeats of one word are not
        return f"tell-word:{h.match.lower()}" if h.cat == "tell-word" else h.cat

    by_para: dict[int, set[str]] = {}
    same: dict[tuple[int, str], int] = {}
    for h in hits:
        if h.tier != "check":
            by_para.setdefault(h.paragraph, set()).add(key(h))
            same[(h.paragraph, h.cat)] = same.get((h.paragraph, h.cat), 0) + 1
    for h in hits:
        if h.tier == "check":
            h.status = "check"
        elif h.tier == "strong":
            h.status = "counted"
        else:
            unrelated = by_para.get(h.paragraph, set()) - {key(h)}
            clustered = same.get((h.paragraph, h.cat), 0) >= 3  # e.g. three tell words in one paragraph
            h.status = "counted" if (unrelated or clustered) else "minor"
