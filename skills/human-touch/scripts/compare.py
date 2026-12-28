#!/usr/bin/env python3
"""
human-touch compare: check a revision against the original for meaning risks.

Usage:
    python3 compare.py original.docx revised.docx           # change table + flags
    python3 compare.py original.txt revised.txt --json      # machine-readable
    python3 compare.py original.md revised.md --out report.md  # write the table to a file
    python3 compare.py original.txt revised.txt --flagged   # only rows with flags

For every changed sentence it shows original, revised and automated checks: numbers,
citations, hedges (uncertainty), boosters (certainty), negations, modal verbs, equations /
code / links, and technical terms. It also confirms the reference list was not edited.

These checks catch common ways an edit changes a scientific claim. They cannot prove that
meaning is preserved, so read every flagged row.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch.metrics import voice_drift  # noqa: E402
from humantouch.reader import InputTooLarge, read_text  # noqa: E402
from humantouch.semantic import compare  # noqa: E402

ICON = {"high": "⚠", "medium": "•", "info": "·"}


def _cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ") or "—"


def to_markdown(r: dict, flagged_only: bool = False) -> str:
    s, f = r["sentences"], r["flags"]
    out = ["# Human Touch change report", "",
           f"Sentences changed: {s['changed']} · removed: {s['removed']} · added: {s['added']}  ",
           f"Flags: {f['high']} high · {f['medium']} medium · {f['info']} info  ",
           f"Edit ratio: {int(r['document']['edit_ratio'] * 100)}% of the original's words changed "
           "(text that was already clear should come back with a low ratio)", ""]
    d = r["document"]
    for fl in d["flags"]:
        out.append(f"- ⚠ **{fl['kind']}**: {fl['detail']}")
    if d["numbers_lost"]:
        out.append(f"- Numbers in the original but not the revision: {', '.join(d['numbers_lost'])}")
    if d["numbers_new"]:
        out.append(f"- Numbers in the revision but not the original: {', '.join(d['numbers_new'])}")
    if d["citations_lost"]:
        out.append(f"- Citations dropped: {', '.join(d['citations_lost'])}")
    if d["citations_new"]:
        out.append(f"- Citations added (verify they exist): {', '.join(d['citations_new'])}")
    out += ["", "| # | Original | Revised | Checks |", "|---|---|---|---|"]
    for p in r["pairs"]:
        if p["op"] == "unchanged":
            continue
        if flagged_only and not any(x["severity"] in ("high", "medium") for x in p["flags"]):
            continue
        checks = "<br>".join(f"{ICON[x['severity']]} {x['kind']}: {x['detail']}" for x in p["flags"]) or "✓ no automated flags"
        out.append(f"| {p['index']} | {_cell(p['original'])} | {_cell(p['revised'])} | {_cell(checks)} |")
    out += ["", f"_{r['note']}_", ""]
    vd = r.get("voice_drift")
    if vd:
        out += ["## Voice diagnostic (advisory)", ""]
        if vd["flags"]:
            out += [f"- {fl}" for fl in vd["flags"]]
        else:
            out.append("- No voice-drift flags.")
        out += ["", f"_{vd['note']}_", ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    voice_path = None
    out_path = None
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--out" and i + 1 < len(argv):
            out_path = argv[i + 1]
            i += 2
        elif argv[i] == "--voice" and i + 1 < len(argv):
            voice_path = argv[i + 1]
            i += 2
        elif argv[i].startswith("--"):
            i += 1
        else:
            args.append(argv[i])
            i += 1
    if len(args) < 2:
        print(__doc__)
        return 1
    try:
        original, revised = read_text(args[0]), read_text(args[1])
        sample = read_text(voice_path) if voice_path else None
    except (InputTooLarge, OSError) as e:
        print(f"human-touch compare: {e}", file=sys.stderr)
        return 1
    r = compare(original, revised)
    if sample is not None:
        r["voice_drift"] = voice_drift(sample, revised, original=original)
    if "--json" in argv:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    md = to_markdown(r, flagged_only="--flagged" in argv)
    if out_path:
        Path(out_path).write_text(md, encoding="utf8")
        f = r["flags"]
        print(f"human-touch compare: wrote {out_path} ({f['high']} high, {f['medium']} medium, {f['info']} info flags)")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
