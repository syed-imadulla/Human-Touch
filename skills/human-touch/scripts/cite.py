#!/usr/bin/env python3
"""
human-touch cite: citation and reference-list checks (format and consistency only).

Usage:
    python3 cite.py paper.docx                 # .txt, .md, .tex or .docx
    python3 cite.py paper.tex --bib refs.bib   # check \\cite keys against a .bib file
    python3 cite.py paper.docx --json

Reports: citation style, in-text citations with no reference entry, references never cited,
malformed DOIs, style inconsistencies, and general research claims with no citation.

Nothing here confirms that a reference exists, is accurate, or supports the claim. DOIs are
checked for format only and are never looked up.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch.citations import check  # noqa: E402
from humantouch.reader import InputTooLarge, kind_of, read_text  # noqa: E402


def print_report(r: dict) -> None:
    print(f"\nhuman-touch cite: style {r['style']}, {r['in_text']} in-text citations, {r['references']} reference entries")
    sections = [
        ("Cited but not in the reference list", r["missing_references"]),
        ("In the reference list but never cited", r["uncited_references"]),
        ("Malformed DOIs", r["dois"]["malformed"]),
        ("Style issues", r["style_issues"]),
    ]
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
    print(f"\n  DOIs found: {r['dois']['found']} (format checked, not looked up)")
    print(f"  {r['note']}\n")


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    bib_text = ""
    if "--bib" in argv:
        i = argv.index("--bib")
        if i + 1 < len(argv):
            bib = argv[i + 1]
            if bib in args:
                args.remove(bib)
            bib_text = Path(bib).read_text(encoding="utf8", errors="replace")
    if not args:
        print(__doc__)
        return 1
    try:
        text = read_text(args[0])
    except InputTooLarge as e:
        print(f"human-touch cite: {e}", file=sys.stderr)
        return 1
    r = check(text, kind_of(args[0]), bib_text)
    if "--json" in argv:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print_report(r)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
