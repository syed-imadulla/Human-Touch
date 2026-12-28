#!/usr/bin/env python3
"""
human-touch evaluate: one-page scorecard for an edit (original vs revised).

Usage:
    python3 evaluate.py original.docx revised.docx
    python3 evaluate.py original.txt revised.txt --json
    python3 evaluate.py original.txt revised.txt --html scorecard.html

Checks
  meaning      no high-severity meaning flags (numbers, citations, hedges, negation,
               causation, modals, equations/code/links)
  references   the reference list is unchanged
  citations    no citation dropped, none added
  patterns     the edit did not add writing patterns (and how many it removed)
  readability  the edit did not make the text much harder to read
  stance       hedging did not collapse
  consistency  no new mismatches between sections (values, counts, abbreviations, spelling)
  edit size    share of words changed; a heavy rewrite of clear text is over-editing

PASS means none of these automated checks failed. It does not prove the meaning is the same:
read every flagged row in compare.py's table before accepting an edit.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch import __version__  # noqa: E402
from humantouch.metrics import voice_drift  # noqa: E402
from humantouch.reader import InputTooLarge, kind_of, read_text  # noqa: E402
from humantouch.semantic import compare  # noqa: E402
from scan import scan  # noqa: E402


def evaluate(original: str, revised: str, kind: str = "text", cfg: dict | None = None,
             voice_sample: str | None = None) -> dict:
    c = compare(original, revised)
    so = scan(original, kind=kind, cfg=cfg)
    sr = scan(revised, kind=kind, cfg=cfg)
    doc_kinds = {f["kind"] for f in c["document"]["flags"]}
    checks = []

    def add(name, ok, detail, warn=False):
        checks.append({"check": name, "result": "PASS" if ok else ("WARN" if warn else "FAIL"), "detail": detail})

    high = c["flags"]["high"]
    add("meaning", high == 0, "no high-severity meaning flags" if high == 0 else
        f"{high} high-severity flag(s): read those rows in compare.py and confirm or revert")
    add("references", "references" not in doc_kinds,
        "reference list unchanged" if "references" not in doc_kinds else "the reference list was changed")
    lost, new = c["document"]["citations_lost"], c["document"]["citations_new"]
    add("citations", not lost and not new, "same citations" if not (lost or new) else
        f"dropped: {', '.join(lost) or '-'}; added: {', '.join(new) or '-'}")
    d = sr["tells"] - so["tells"]
    change = "no change" if d == 0 else (f"{-d} fewer" if d < 0 else f"{d} more")
    add("patterns", d <= 0, f"{so['tells']} → {sr['tells']} counted patterns ({change})")
    fo = so["metrics"]["readability"]["flesch_reading_ease"]
    fr = sr["metrics"]["readability"]["flesch_reading_ease"]
    add("readability", fr >= fo - 10, f"Flesch {fo} → {fr}", warn=True)
    ho = so["metrics"]["stance"]["hedges"]["per_1000"]
    hr = sr["metrics"]["stance"]["hedges"]["per_1000"]
    add("stance", not (ho >= 5 and hr < ho * 0.5), f"hedges {ho} → {hr} per 1000 words", warn=True)
    new_c = [f for f in c["document"]["flags"] if f["kind"] == "consistency"]
    add("consistency", not new_c, "no new cross-section inconsistencies" if not new_c else
        f"{len(new_c)} new: " + "; ".join(f["detail"].replace("new inconsistency: ", "") for f in new_c)[:300], warn=True)
    er = c["document"]["edit_ratio"]
    if so["tells"] == 0 and er > 0.15:
        add("edit size", False, f"{int(er * 100)}% of words changed on text with 0 counted patterns; "
            "clean prose should stay under ~15% (advisory)", warn=True)
    else:
        add("edit size", er <= 0.4, f"{int(er * 100)}% of words changed" + ("" if er <= 0.4 else
            "; above the standard edit level (~40%): undo changes that weren't needed unless a deep edit was asked for"), warn=True)
    vd = None
    if voice_sample is not None:
        vd = voice_drift(voice_sample, revised, original=original)
        if not vd["reliable"]:
            add("voice", True, "sample or revision under 150 words; voice diagnostics skipped as unreliable (advisory)")
        elif vd["flags"]:
            add("voice", False, "; ".join(vd["flags"]) + " (diagnostic)", warn=True)
        else:
            add("voice", True, "no voice-drift flags (diagnostic only)")
    verdict = "FAIL" if any(x["result"] == "FAIL" for x in checks) else "PASS"
    out = {
        "version": __version__,
        "verdict": verdict,
        "checks": checks,
        "sentences": c["sentences"],
        "flags": c["flags"],
        "compare": c,
        "scan_before": {k: so[k] for k in ("words", "tells", "tells_per_1000_words", "rating")},
        "scan_after": {k: sr[k] for k in ("words", "tells", "tells_per_1000_words", "rating")},
        "note": "PASS means no automated check failed. It does not prove the meaning is unchanged; read flagged rows.",
    }
    if vd is not None:
        out["voice_drift"] = vd
    return out


def print_report(r: dict) -> None:
    print(f"\nhuman-touch evaluate v{r['version']}: {r['verdict']}")
    s = r["sentences"]
    print(f"  {s['changed']} changed, {s['removed']} removed, {s['added']} added sentences; "
          f"flags {r['flags']['high']} high / {r['flags']['medium']} medium\n")
    for x in r["checks"]:
        print(f"  {x['result']:<5} {x['check']:<12} {x['detail']}")
    print(f"\n  {r['note']}\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="evaluate.py", description="scorecard for an edit")
    ap.add_argument("original")
    ap.add_argument("revised")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--html", metavar="OUT")
    ap.add_argument("--voice", metavar="SAMPLE", help="optional author writing sample for diagnostic voice checks")
    a = ap.parse_args(argv)
    try:
        o, rv = read_text(a.original), read_text(a.revised)
        vs = read_text(a.voice) if a.voice else None
    except (InputTooLarge, OSError) as e:
        print(f"human-touch evaluate: {e}", file=sys.stderr)
        return 2
    r = evaluate(o, rv, kind_of(a.original), voice_sample=vs)
    if a.html:
        from report import write_html
        write_html(a.html, evaluate_result=r, title=f"{Path(a.original).name} → {Path(a.revised).name}")
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print_report(r)
        if a.html:
            print(f"  HTML report: {a.html}\n")
    return 0 if r["verdict"] == "PASS" else 1


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
