"""Blank out content that Human Touch never edits, so it isn't analysed as prose.

Protected spans are replaced with spaces (newlines kept) so line numbers stay correct.
Protected: YAML frontmatter, code blocks, inline code, display and inline maths, LaTeX
environments and comments, citation keys, URLs, DOIs, and the reference list (an
appendix after the references is analysed again).
"""
from __future__ import annotations

import re

REF_HEADING = re.compile(
    r"^\s*(#+\s*|\\section\*?\{|\d+\.?\s+)?(references|bibliography|works cited|literature cited|reference list|sources)\}?\s*:?\s*$",
    re.I,
)
RESUME_HEADING = re.compile(
    r"^\s*(#+\s*|\\section\*?\{|\\appendix\b)?\s*(appendix|appendices|supplementary|supplemental|annex|\\appendix)\b",
    re.I,
)

RULES = [
    ("frontmatter", r"\A---\n.*?\n---\n"),
    ("code blocks", r"```.*?```|~~~.*?~~~"),
    ("bibliography", r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}"),
    ("equations", r"\$\$.*?\$\$|\\\[.*?\\\]|\\begin\{(equation|align|gather|multline|math|displaymath|eqnarray)\*?\}.*?\\end\{\1\*?\}"),
    ("latex comments", r"(?<!\\)%[^\n]*"),
    ("inline code", r"`[^`\n]+`"),
    ("inline math", r"(?<![\\$\w])\$(?=\S)[^$\n]+?(?<=\S)\$(?!\d)|\\\(.*?\\\)"),
    ("citation keys", r"\\(cite[a-z]*|ref|eqref|autoref|cref|label|bibitem)\*?(\[[^\]]*\])*\{[^}]*\}"),
    ("URLs", r"https?://\S+|www\.\S+"),
    ("DOIs", r"\bdoi:\s*\S+|\b10\.\d{4,9}/\S+"),
]


def _blank(m: re.Match) -> str:
    return re.sub(r"[^\n]", " ", m.group(0))


def mask_protected(text: str, kind: str = "text") -> tuple[str, list[str]]:
    """Return (masked_text, names_of_what_was_skipped)."""
    skipped: list[str] = []
    for name, pat in RULES:
        if name == "latex comments" and kind not in ("latex",):
            continue
        new = re.sub(pat, _blank, text, flags=re.S)
        if new != text:
            skipped.append(name)
        text = new
    lines = text.split("\n")
    in_refs = False
    for i, line in enumerate(lines):
        if not in_refs and REF_HEADING.match(line):
            in_refs = True
            if "reference list" not in skipped:
                skipped.append("reference list")
            continue
        if in_refs:
            if RESUME_HEADING.match(line):
                in_refs = False
                continue
            lines[i] = " " * len(line)
    return "\n".join(lines), skipped


def reference_section(text: str) -> str:
    """Return the raw text of the reference list (empty if none found)."""
    lines = text.split("\n")
    out, in_refs = [], False
    for line in lines:
        if not in_refs and REF_HEADING.match(line):
            in_refs = True
            continue
        if in_refs:
            if RESUME_HEADING.match(line):
                break
            out.append(line)
    if out:
        return "\n".join(out)
    m = re.search(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", text, flags=re.S)
    return m.group(0) if m else ""
