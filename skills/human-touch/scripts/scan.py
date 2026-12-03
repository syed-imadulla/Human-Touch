#!/usr/bin/env python3
"""
human-touch scan: writing-pattern and writing-characteristics report.

Usage:
    python3 scan.py paper.docx              # .txt, .md, .tex or .docx
    python3 scan.py paper.docx --json       # machine-readable output
    python3 scan.py paper.tex --brief       # patterns only, no characteristics
    python3 scan.py paper.md --genre general  # em dashes count as weak outside academic writing
    cat draft.txt | python3 scan.py -       # read from stdin

Standard library only. Skips code, equations, citation keys, URLs, DOIs and the reference
list. Reports writing patterns with line numbers plus writing characteristics (rhythm,
openers, repetition, paragraphs, readability, generic phrasing, transitions).

It counts style patterns. It does NOT estimate whether a text was written by AI and does
not predict any AI-detector result.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch import __version__  # noqa: E402
from humantouch.metrics import analyse  # noqa: E402
from humantouch.patterns import find_hits  # noqa: E402
from humantouch.reader import InputTooLarge, kind_of, read_text  # noqa: E402
from humantouch.text import words  # noqa: E402

NOTE = "Counts writing patterns only. It does not estimate whether a text was written by AI or predict any detector score."


def _rate(n_counted: int, n_words: int) -> tuple[str, float]:
    per_1000 = round(n_counted * 1000 / max(n_words, 1), 1)
    if n_words < 150:  # short texts: rate by count, density is unstable
        rating = "clean" if n_counted == 0 else "light" if n_counted <= 2 else "heavy"
    else:
        rating = "clean" if per_1000 < 3 else "light" if per_1000 < 8 else "heavy"
    return rating, per_1000


def scan(text: str, markdown_file: bool = False, kind: str | None = None, genre: str = "academic",
         with_metrics: bool = True) -> dict:
    """Scan text. Returns a dict (stable keys: words, tells, tells_per_1000_words, rating,
    counts, hits, minor, checks, skipped, metrics, rhythm, note)."""
    kind = kind or ("markdown" if markdown_file else "text")
    hits, skipped, masked = find_hits(text, kind)
    if genre != "academic":
        for h in hits:
            if h.cat in ("em-dash", "en-dash-as-em") and h.status == "counted":
                others = {x.cat for x in hits if x.paragraph == h.paragraph and x.status != "check"} - {h.cat}
                h.status = "counted" if others else "minor"
    counted = [h for h in hits if h.status == "counted"]
    minor = [h for h in hits if h.status == "minor"]
    checks = [h for h in hits if h.status == "check"]
    n_words = len(words(masked))
    rating, per_1000 = _rate(len(counted), n_words)
    counts = Counter(h.cat for h in counted)
    counts.update(h.cat for h in checks if h.cat == "check-word")
    result = {
        "version": __version__,
        "words": n_words,
        "tells": len(counted),
        "tells_per_1000_words": per_1000,
        "rating": rating,
        "counts": dict(counts),
        "hits": [h.as_dict() for h in counted],
        "minor": [h.as_dict() for h in minor],
        "checks": [h.as_dict() for h in checks],
        "skipped": skipped,
        "note": NOTE,
    }
    if with_metrics:
        m = analyse(masked)
        result["metrics"] = m
        result["rhythm"] = m["rhythm"]  # backwards-compatible key
    return result


def print_report(r: dict) -> None:
    print(f"\nhuman-touch scan v{r['version']}: {r['words']} words, {r['tells']} patterns to fix "
          f"({r['tells_per_1000_words']}/1000 words) → {r['rating'].upper()}")
    if r["counts"]:
        print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(r["counts"].items(), key=lambda x: -x[1])))
    if r["minor"]:
        print(f"  left alone (weak, not clustered): {len(r['minor'])}")
    if r["skipped"]:
        print("  skipped (never edited): " + ", ".join(r["skipped"]))
    if r["hits"]:
        print("\n  Patterns to fix")
        for h in r["hits"]:
            print(f"  L{h['line']:<5} {h['type']:<18} “{h['match']}”  → {h['fix']}")
    if r["checks"]:
        print("\n  Check (often fine in technical or field-specific writing)")
        for h in r["checks"]:
            print(f"  L{h['line']:<5} {h['type']:<18} “{h['match']}”  → {h['fix']}")
    m = r.get("metrics")
    if m:
        print("\n  Writing characteristics")
        rh = m["rhythm"]
        if "mean_words" in rh:
            print(f"  rhythm        {rh['sentences']} sentences, mean {rh['mean_words']} words, "
                  f"variation {rh['variation']} ({rh['verdict']}), {rh['long_sentences']} over 35 words")
        op = m["openers"]
        if op.get("repeated"):
            print("  openers       repeated: " + ", ".join(f"'{w}' ×{c}" for w, c in op["repeated"].items()))
        if op.get("runs_of_three"):
            print("  openers       3 in a row: " + ", ".join(op["runs_of_three"]))
        tr = m["transitions"]
        print(f"  connectors    {tr['sentences_starting_with_connector']} sentences start with one "
              f"({int(tr['share'] * 100)}%, {tr['verdict']})")
        rp = m["repetition"]
        if rp["frequent_words"]:
            print("  frequent      " + ", ".join(f"{w} ×{c}" for w, c in rp["frequent_words"][:8]))
        if rp["repeated_phrases"]:
            print("  phrases       " + ", ".join(f"'{g}' ×{c}" for g, c in rp["repeated_phrases"][:6]))
        pa = m["paragraphs"]
        if pa:
            print(f"  paragraphs    {pa['paragraphs']}, mean {pa['mean_words']} words, {pa['very_long']} over 250 words, "
                  f"{pa['one_sentence']} one-sentence" + (", lengths very similar" if pa["similar_length"] else ""))
        gp = m["generic_phrasing"]
        if gp["openings"] or gp["closings"]:
            items = [f"L{x['line']} '{x['match']}'" for x in gp["openings"] + gp["closings"]]
            print("  generic       " + ", ".join(items[:6]))
        rd = m["readability"]
        print(f"  readability   Flesch {rd['flesch_reading_ease']}, grade {rd['flesch_kincaid_grade']} "
              "(academic text is usually 10-30)")
    print(f"\n  {r['note']}\n")


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    src = args[0]
    genre = "academic"
    if "--genre" in argv:
        i = argv.index("--genre")
        genre = argv[i + 1] if i + 1 < len(argv) else "academic"
        if genre in args:
            args.remove(genre)
    try:
        text = read_text(src)
    except InputTooLarge as e:
        print(f"human-touch scan: {e}", file=sys.stderr)
        return 1
    kind = kind_of(src) if src != "-" else "text"
    result = scan(text, kind=kind, genre=genre, with_metrics="--brief" not in argv)
    if "--json" in argv:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_report(result)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
