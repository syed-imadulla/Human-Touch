#!/usr/bin/env python3
"""
human-touch cite: citation and reference-list checks (format and consistency only).

Usage:
    python3 cite.py paper.docx                 # .txt, .md, .tex or .docx
    python3 cite.py paper.tex --bib refs.bib   # check \\cite keys against a .bib file
    python3 cite.py paper.docx --json
    python3 cite.py paper.docx --verify        # OPTIONAL: look DOIs up on Crossref (sends DOIs only)

Reports: citation style, in-text citations with no reference entry, references never cited,
malformed DOIs, style inconsistencies, and general research claims with no citation.

Also: reference fields, numbering order, duplicates, "did you mean" hints, missing BibTeX
fields, and Zotero/Mendeley/EndNote citations in Word files.

Offline by default. Nothing here confirms that a reference supports the claim. With --verify,
DOIs (and nothing else) are sent to api.crossref.org to check that they exist.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch.citations import check  # noqa: E402
from humantouch.reader import InputTooLarge, kind_of, read_docx_fields, read_text  # noqa: E402


def print_report(r: dict) -> None:
    print(f"\nhuman-touch cite: style {r['style']}, {r['in_text']} in-text citations, {r['references']} reference entries")
    sections = [
        ("Cited but not in the reference list", r["missing_references"]),
        ("In the reference list but never cited", r["uncited_references"]),
        ("Malformed DOIs", r["dois"]["malformed"]),
        ("Did you mean", r.get("did_you_mean", [])),
        ("Numbering", r.get("order_issues", [])),
        ("Possible duplicates", r.get("duplicates", [])),
        ("BibTeX entries missing required fields", r.get("bib_missing_fields", [])),
        ("Style issues", r["style_issues"]),
    ]
    mg = r.get("managed")
    if mg:
        src = ", ".join(f"{k.title()} {mg[k]}" for k in ("zotero", "mendeley", "endnote") if mg[k])
        print(f"\n  Reference manager fields: {src or 'bibliography only'}; {len(mg['items'])} distinct works")
        print("  Edit these citations in Zotero/Mendeley/EndNote, not by hand: a refresh overwrites manual edits.")
    v = r.get("verify")
    if v:
        sections += [("DOIs not found on Crossref", v["not_found"]), ("DOIs whose Crossref record differs", v["mismatch"]),
                     ("DOIs not checked (offline or blocked)", v["unchecked"])]
    for title, items in sections:
        if items:
            print(f"\n  {title} ({len(items)})")
            for it in items[:30]:
                print(f"  - {it}")
    if r["claims_without_citation"]:
        print(f"\n  Claims that may need a citation ({len(r['claims_without_citation'])})")
        for c in r["claims_without_citation"][:20]:
            print(f"  L{c['line']:<5} {c['sentence']}")
    if not any(items for _, items in sections) and not r["claims_without_citation"]:
        print("\n  No citation problems found by these checks.")
    if v:
        print(f"\n  DOIs found: {r['dois']['found']}; looked up on Crossref: {v['checked']}, matched: {len(v['found'])}")
    else:
        print(f"\n  DOIs found: {r['dois']['found']} (format checked; add --verify to look them up)")
    print(f"  {r['note']}\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="cite.py", description="human-touch citation checks")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--bib", help="BibTeX file for \\cite keys and field checks")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--verify", action="store_true", help="look DOIs up on api.crossref.org (sends DOIs only)")
    ap.add_argument("--timeout", type=float, default=8.0)
    a = ap.parse_args(argv)
    if not a.file:
        print(__doc__)
        return 1
    try:
        text = read_text(a.file)
        bib_text = Path(a.bib).read_text(encoding="utf8", errors="replace") if a.bib else ""
    except InputTooLarge as e:
        print(f"human-touch cite: {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"human-touch cite: {e}", file=sys.stderr)
        return 1
    fields = read_docx_fields(a.file) if a.file.lower().endswith(".docx") else None
    r = check(text, kind_of(a.file), bib_text, fields)
    if a.verify:
        from humantouch.verify import verify  # noqa: E402
        r["verify"] = verify(r["entries"], timeout=a.timeout)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print_report(r)
    return 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
