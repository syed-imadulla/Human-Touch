"""Read documents into plain text, one paragraph per line.

Supported: .txt, .md, .tex (read as text) and .docx (body, tables, footnotes, endnotes).
Refuses files larger than MAX_BYTES, including oversized XML parts inside a .docx.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

MAX_BYTES = 50_000_000  # 50 MB

_ENTITIES = (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&"))


class InputTooLarge(ValueError):
    pass


def _xml_to_text(xml: str) -> str:
    xml = re.sub(r"<w:tab/>", "\t", xml)
    xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
    xml = re.sub(r"</w:p>", "\n", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    for a, b in _ENTITIES:
        text = text.replace(a, b)
    return text


def _read_part(z: zipfile.ZipFile, name: str) -> str:
    try:
        info = z.getinfo(name)
    except KeyError:
        return ""
    if info.file_size > MAX_BYTES:
        raise InputTooLarge(f"{name} is {info.file_size // 1_000_000} MB uncompressed; limit is {MAX_BYTES // 1_000_000} MB")
    return z.read(info).decode("utf8", errors="replace")


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        body = _xml_to_text(_read_part(z, "word/document.xml"))
        extra = []
        for part, label in (("word/footnotes.xml", "Footnotes"), ("word/endnotes.xml", "Endnotes")):
            xml = _read_part(z, part)
            if not xml:
                continue
            # skip Word's built-in separator notes (ids -1 and 0), keep real notes
            notes = re.findall(r"<w:(?:footnote|endnote)\b(?![^>]*w:type=)[^>]*>(.*?)</w:(?:footnote|endnote)>", xml, flags=re.S)
            text = "".join(_xml_to_text(n) for n in notes).strip()
            if text:
                extra.append(f"\n{label}\n{text}\n")
    return body + "".join(extra)


def read_text(path: str) -> str:
    """Return the document as text. '-' reads stdin."""
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    if p.suffix.lower() == ".docx":
        return read_docx(p)
    if p.stat().st_size > MAX_BYTES:
        raise InputTooLarge(f"{p.name} is larger than {MAX_BYTES // 1_000_000} MB")
    return p.read_text(encoding="utf8", errors="replace")


def kind_of(path: str) -> str:
    """'markdown', 'latex', 'docx' or 'text'."""
    s = path.lower()
    if s.endswith((".md", ".markdown")):
        return "markdown"
    if s.endswith(".tex"):
        return "latex"
    if s.endswith(".docx"):
        return "docx"
    return "text"
