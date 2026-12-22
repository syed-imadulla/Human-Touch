"""Sentence and paragraph splitting that survives academic abbreviations.

Handles "et al.", "e.g.", "i.e.", "Fig. 2", "Eq. (3)", "vs.", "approx.", "No. 4",
initials ("J. Smith"), decimals ("0.82") and ellipses, which naive splitters break on.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

ABBREVIATIONS = [
    "et al", "e.g", "i.e", "cf", "vs", "etc", "approx", "ca", "resp", "viz", "incl", "esp",
    "fig", "figs", "eq", "eqs", "ref", "refs", "sec", "secs", "tab", "no", "nos", "vol", "vols",
    "pp", "p", "ch", "chap", "ed", "eds", "dr", "prof", "mr", "mrs", "st", "jr", "sr",
    "dept", "univ", "inc", "ltd", "co", "corp", "jan", "feb", "mar", "apr", "jun", "jul", "aug",
    "sep", "sept", "oct", "nov", "dec", "approx", "avg", "std", "est",
]
# "Ms." (title) only when capitalised; "min." / "max." only mid-sentence. "50 ms." and "took 5 min."
# end their sentence.
_TITLE_UNIT_RE = re.compile(r"\b(Ms)\.|\b(min|max)\.(?=\s*[a-z0-9(])")
_SAFE = "\u0000"  # placeholder for a protected full stop

_ABBR_RE = re.compile(
    r"\b(" + "|".join(sorted((re.escape(a).replace(r"\ ", r"\s") for a in set(ABBREVIATIONS)), key=len, reverse=True)) + r")\.",
    re.I,
)
_INITIAL_RE = re.compile(r"\b([A-Z])\.(?=\s?[A-Z])")          # J. Smith, U.S.
_DECIMAL_RE = re.compile(r"(\d)\.(\d)")                        # 0.82
_ELLIPSIS_RE = re.compile(r"\.\.\.|…")
_SPLIT_RE = re.compile(r"(?<=[.!?])[\"”’)\]]*\s+(?=[\"“‘(\[]?[A-Z0-9])")


@dataclass
class Sentence:
    text: str
    start: int      # character offset in the original text
    line: int       # 1-based line number where the sentence starts
    paragraph: int  # 0-based paragraph index


def _protect(text: str) -> str:
    t = _ABBR_RE.sub(lambda m: m.group(1) + _SAFE, text)
    t = _TITLE_UNIT_RE.sub(lambda m: (m.group(1) or m.group(2)) + _SAFE, t)
    t = _INITIAL_RE.sub(lambda m: m.group(1) + _SAFE, t)
    t = _DECIMAL_RE.sub(lambda m: m.group(1) + _SAFE + m.group(2), t)
    t = _ELLIPSIS_RE.sub(lambda m: _SAFE * len(m.group(0)), t)
    return t


def paragraphs(text: str) -> list[tuple[int, str]]:
    """Return [(start_offset, paragraph_text)].

    Paragraphs are separated by blank lines. If the text has no blank lines (e.g. a
    .docx, where each paragraph is one line), each non-empty line is a paragraph.
    """
    if re.search(r"\n\s*\n", text):
        parts = [(m.start(), m.group(0)) for m in re.finditer(r"(?:[^\n]|\n(?!\s*\n))+", text)]
    else:
        parts = [(m.start(), m.group(0)) for m in re.finditer(r"[^\n]+", text)]
    return [(s, p) for s, p in parts if p.strip()]


def sentences(text: str) -> list[Sentence]:
    """Split text into sentences with offsets, line numbers and paragraph indices."""
    out: list[Sentence] = []
    line_starts = [0] + [m.end() for m in re.finditer(r"\n", text)]

    def line_of(offset: int) -> int:
        lo, hi = 0, len(line_starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if line_starts[mid] <= offset:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    for p_idx, (p_start, para) in enumerate(paragraphs(text)):
        safe = _protect(para)
        pos = 0
        for m in list(_SPLIT_RE.finditer(safe)) + [None]:
            end = m.start() if m else len(safe)
            chunk = para[pos:end]
            lead = len(chunk) - len(chunk.lstrip())
            body = re.sub(r"\s+", " ", chunk).strip()
            if body:
                out.append(Sentence(body, p_start + pos + lead, line_of(p_start + pos + lead), p_idx))
            if m:
                pos = m.end()
    return out


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z'’-]*", text)


def syllables(word: str) -> int:
    """Rough English syllable count (good enough for readability estimates)."""
    w = word.lower().strip("'’-")
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


# ---------------------------------------------------------------- sections
_HEAD_MD = re.compile(r"^\s*#{1,6}\s+(.+?)\s*#*\s*$")
_HEAD_TEX = re.compile(r"^\s*\\(?:sub)*section\*?\{([^}]*)\}")
_HEAD_NUM = re.compile(r"^\s*(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s+([A-Z][A-Za-z &-]{2,60})\s*$")
_HEAD_PLAIN = re.compile(r"^\s*([A-Z][A-Za-z &-]{2,40})\s*:?\s*$")


def section_of_heading(line: str, names: dict) -> str | None:
    """Return a canonical section name if the line is a recognised heading."""
    for rx in (_HEAD_MD, _HEAD_TEX, _HEAD_NUM, _HEAD_PLAIN):
        m = rx.match(line)
        if not m:
            continue
        title = re.sub(r"[^a-z &]", "", m.group(1).lower()).strip()
        for canon, variants in names.items():
            if title in variants or any(title.startswith(v + " ") for v in variants):
                return canon
        if rx is not _HEAD_PLAIN:
            return "other"
    return None


def sections(text: str, names: dict) -> list[tuple[int, str]]:
    """Return [(start_offset, section_name)], always starting at offset 0 ('body' if no heading)."""
    out = [(0, "body")]
    off = 0
    for line in text.split("\n"):
        name = section_of_heading(line, names)
        if name:
            out.append((off, name))
        off += len(line) + 1
    return out


def section_at(offset: int, secs: list[tuple[int, str]]) -> str:
    name = secs[0][1]
    for start, n in secs:
        if start <= offset:
            name = n
        else:
            break
    return name
