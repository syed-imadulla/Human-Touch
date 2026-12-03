#!/usr/bin/env python3
"""
human-touch track: put a revision into the original Word file as tracked changes.

Usage:
    python3 track.py paper.docx revised.txt          # writes paper.edited.docx
    python3 track.py paper.docx revised.docx -o out.docx
    python3 track.py paper.docx revised.md --author "Human Touch"

The revised text is matched to the original paragraph by paragraph. Each changed paragraph
gets word-level insertions and deletions that the author accepts or rejects in Word
(Review → Track Changes). The original file is never modified.

For safety a paragraph is left untouched, and listed in the output, when it contains a
field (Zotero/Mendeley/EndNote citations, cross-references), an equation, an image or text
box, a footnote reference, a hyperlink, existing tracked changes, tabs or line breaks, or
mixed formatting (for example one bold word). Paragraphs added or removed by the revision
are listed, not applied. Edit those by hand.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
import zipfile
from datetime import datetime, timezone
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch.reader import MAX_BYTES, InputTooLarge, read_text  # noqa: E402

_P_TAG = re.compile(r"<w:p\b[^>]*/>|<w:p\b[^>]*>|</w:p>")
_UNSAFE = re.compile(r"<w:(?:fldChar|fldSimple|instrText|drawing|pict|object|footnoteReference|endnoteReference|"
                     r"hyperlink|ins|del|moveFrom|moveTo|tab|br|cr|sym|txbxContent|commentReference)\b|<m:oMath|<mc:AlternateContent")
_ENT = (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&"))


def _unesc(s: str) -> str:
    for a, b in _ENT:
        s = s.replace(a, b)
    return s


def _esc(s: str) -> str:
    return escape(s, quote=False)


def paragraphs(xml: str) -> list[tuple[int, int, str]]:
    """Top-level <w:p> elements as (start, end, xml)."""
    out, depth, start = [], 0, None
    for m in _P_TAG.finditer(xml):
        tag = m.group(0)
        if tag.endswith("/>"):
            if depth == 0:
                out.append((m.start(), m.end(), tag))
            continue
        if tag.startswith("</"):
            depth -= 1
            if depth == 0 and start is not None:
                out.append((start, m.end(), xml[start:m.end()]))
                start = None
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    return out


def para_text(p: str) -> str:
    return _unesc("".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", p)))


def _runs(p: str) -> list[str]:
    return re.findall(r"<w:r\b[^>]*>.*?</w:r>", p, re.S)


def unsafe_reason(p: str) -> str | None:
    m = _UNSAFE.search(p)
    if m:
        return "contains " + m.group(0).strip("<").split()[0]
    if p.count("<w:p") > 1:
        return "contains nested paragraphs"
    rprs = set()
    for r in _runs(p):
        if "<w:t" not in r:
            continue
        rp = re.search(r"<w:rPr>.*?</w:rPr>", r, re.S)
        rprs.add(rp.group(0) if rp else "")
    if len(rprs) > 1:
        return "mixed formatting"
    return None


def rewrite(p: str, new_text: str, author: str, date: str, next_id) -> str:
    old_text = para_text(p)
    head = re.match(r"<w:p\b[^>]*>", p).group(0)
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
    rpr = ""
    for r in _runs(p):
        if "<w:t" in r:
            m = re.search(r"<w:rPr>.*?</w:rPr>", r, re.S)
            rpr = m.group(0) if m else ""
            break
    a, b = re.findall(r"\s+|\S+", old_text), re.findall(r"\s+|\S+", new_text)
    out = [head, ppr.group(0) if ppr else ""]
    attrs = lambda: f'w:id="{next_id()}" w:author="{_esc(author)}" w:date="{date}"'  # noqa: E731
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{_esc("".join(a[i1:i2]))}</w:t></w:r>')
            continue
        if i2 > i1:
            out.append(f'<w:del {attrs()}><w:r>{rpr}<w:delText xml:space="preserve">{_esc("".join(a[i1:i2]))}</w:delText></w:r></w:del>')
        if j2 > j1:
            out.append(f'<w:ins {attrs()}><w:r>{rpr}<w:t xml:space="preserve">{_esc("".join(b[j1:j2]))}</w:t></w:r></w:ins>')
    out.append("</w:p>")
    return "".join(out)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def track(original: Path, revised_paras: list[str], out: Path, author: str = "Human Touch") -> dict:
    with zipfile.ZipFile(original) as z:
        info = z.getinfo("word/document.xml")
        if info.file_size > MAX_BYTES:
            raise InputTooLarge("word/document.xml is too large")
        xml = z.read(info).decode("utf8")
        items = [(i, z.read(i)) for i in z.infolist()]
    paras = paragraphs(xml)
    texts = [_norm(para_text(p)) for _, _, p in paras]
    idx = [k for k, t in enumerate(texts) if t]  # only non-empty original paragraphs take part
    orig = [texts[k] for k in idx]
    rev = [_norm(r) for r in revised_paras if _norm(r)]
    report = {"changed": 0, "unchanged": 0, "skipped": [], "not_applied": [], "output": str(out)}
    edits: dict[int, str] = {}
    sm = difflib.SequenceMatcher(None, orig, rev, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            report["unchanged"] += i2 - i1
            continue
        o_block, r_block = list(range(i1, i2)), list(range(j1, j2))
        pairs, used = [], set()
        for oi in o_block:  # pair each original with its best revised paragraph, in order
            best, score = None, 0.0
            for rj in r_block:
                if rj in used or (pairs and rj < pairs[-1][1]):
                    continue
                s = difflib.SequenceMatcher(None, orig[oi].split(), rev[rj].split(), autojunk=False).ratio()
                if s > score:
                    best, score = rj, s
            if best is not None and score >= 0.4:
                pairs.append((oi, best))
                used.add(best)
            else:
                report["not_applied"].append(f"paragraph {idx[oi] + 1} removed or rewritten beyond recognition: “{orig[oi][:70]}”")
        for rj in r_block:
            if rj not in used:
                report["not_applied"].append(f"new paragraph not inserted: “{rev[rj][:70]}”")
        for oi, rj in pairs:
            k = idx[oi]
            reason = unsafe_reason(paras[k][2])
            if reason:
                report["skipped"].append(f"paragraph {k + 1} ({reason}): “{orig[oi][:60]}”")
            else:
                edits[k] = rev[rj]
    counter = iter(range(9000, 10 ** 9))
    date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    parts, last = [], 0
    for k, (s, e, p) in enumerate(paras):
        if k in edits:
            parts.append(xml[last:s])
            parts.append(rewrite(p, edits[k], author, date, lambda: next(counter)))
            last = e
            report["changed"] += 1
    parts.append(xml[last:])
    new_xml = "".join(parts)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in items:
            z.writestr(info, new_xml.encode("utf8") if info.filename == "word/document.xml" else data)
    return report


def revised_paragraphs(path: str) -> list[str]:
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf8")
        return [para_text(p) for _, _, p in paragraphs(xml)]
    text = read_text(path)
    if path.lower().endswith((".md", ".markdown")):
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    return text.split("\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="track.py", description="revision → Word tracked changes")
    ap.add_argument("original", help="original .docx")
    ap.add_argument("revised", help="revised .docx, .txt or .md (one paragraph per line)")
    ap.add_argument("-o", "--out")
    ap.add_argument("--author", default="Human Touch")
    a = ap.parse_args(argv)
    src = Path(a.original)
    if src.suffix.lower() != ".docx":
        print("human-touch track: the original must be a .docx file", file=sys.stderr)
        return 2
    out = Path(a.out) if a.out else src.with_name(src.stem + ".edited.docx")
    if out.resolve() == src.resolve():
        print("human-touch track: refusing to overwrite the original", file=sys.stderr)
        return 2
    try:
        r = track(src, revised_paragraphs(a.revised), out, a.author)
    except (InputTooLarge, OSError, KeyError, zipfile.BadZipFile) as e:
        print(f"human-touch track: {e}", file=sys.stderr)
        return 2
    print(f"\nhuman-touch track: {r['changed']} paragraph(s) with tracked changes, {r['unchanged']} unchanged → {r['output']}")
    for title, key in (("Left untouched (edit by hand)", "skipped"), ("Not applied", "not_applied")):
        if r[key]:
            print(f"\n  {title} ({len(r[key])})")
            for s in r[key][:40]:
                print(f"  - {s}")
    print("\n  Open the file in Word and use Review → Accept / Reject for each change.\n")
    return 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
