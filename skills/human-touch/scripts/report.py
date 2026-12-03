#!/usr/bin/env python3
"""
human-touch report: a single self-contained HTML file (no scripts, no external resources).

Usage:
    python3 report.py paper.docx -o report.html                 # scan + citations
    python3 report.py original.docx revised.docx -o report.html # adds the edit scorecard and change table

Also used by `scan.py --html` and `evaluate.py --html`. Every value from the document is
HTML-escaped. The file can be opened offline and shared.
"""
from __future__ import annotations

import argparse
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch import __version__  # noqa: E402

CSS = """
:root{--ink:#1d1d1f;--mute:#6e6e73;--line:#e5e5ea;--bg:#fbfbfd;--hi:#b42318;--med:#b54708;--ok:#067647}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:1040px;margin:0 auto;padding:40px 24px 80px}h1{font-size:26px;margin:0 0 4px}h2{font-size:18px;margin:36px 0 10px;padding-top:12px;border-top:1px solid var(--line)}
.sub{color:var(--mute);margin:0 0 24px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}.card b{display:block;font-size:22px}.card span{color:var(--mute);font-size:13px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:14px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}th{background:#f5f5f7;font-weight:600}
.PASS,.counted-0{color:var(--ok);font-weight:600}.FAIL,.high{color:var(--hi);font-weight:600}.WARN,.medium{color:var(--med);font-weight:600}
.pill{display:inline-block;padding:2px 10px;border-radius:99px;font-weight:700;font-size:13px}.pill.PASS{background:#ecfdf3}.pill.FAIL{background:#fef3f2}
del{background:#fef3f2;color:#912018}ins{background:#ecfdf3;color:#05603a;text-decoration:none}ul{margin:6px 0;padding-left:20px}
.note{color:var(--mute);font-size:13px;margin-top:28px}code{font:13px ui-monospace,Menlo,Consolas,monospace}
@media print{body{background:#fff}h2{break-after:avoid}tr{break-inside:avoid}}
"""


def _e(x) -> str:
    return escape(str(x), quote=True)


def _card(value, label) -> str:
    return f'<div class="card"><b>{_e(value)}</b><span>{_e(label)}</span></div>'


def _table(head, rows) -> str:
    if not rows:
        return "<p>None.</p>"
    h = "".join(f"<th>{_e(c)}</th>" for c in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>"


def _list(items) -> str:
    return "<ul>" + "".join(f"<li>{_e(i)}</li>" for i in items) + "</ul>" if items else "<p>None.</p>"


def _scan_html(r: dict) -> str:
    out = ["<h2>Writing patterns</h2>", '<div class="cards">',
           _card(r["rating"].upper(), "rating"), _card(r["tells"], "patterns to fix"),
           _card(r["tells_per_1000_words"], "per 1000 words"), _card(r["words"], "words"), "</div>"]
    rows = [[_e(h["line"]), _e(h["type"]), f"<code>{_e(h['match'])}</code>", _e(h["fix"])] for h in r["hits"]]
    out.append("<h3>To fix</h3>" + _table(["Line", "Type", "Text", "Suggestion"], rows))
    if r["checks"]:
        rows = [[_e(h["line"]), _e(h["type"]), f"<code>{_e(h['match'])}</code>", _e(h["fix"])] for h in r["checks"]]
        out.append("<h3>Check (often fine in technical writing)</h3>" + _table(["Line", "Type", "Text", "Note"], rows))
    m = r.get("metrics")
    if m:
        out.append("<h2>Writing characteristics</h2>")
        rh, rd, vo = m["rhythm"], m["readability"], m["voice"]
        cards = [_card(rd["flesch_reading_ease"], "Flesch reading ease"),
                 _card(f"{int(vo['passive_share'] * 100)}%", "passive sentences"),
                 _card(m["lexical_diversity"]["mtld"] or "–", "vocabulary (MTLD)")]
        if "mean_words" in rh:
            cards.insert(0, _card(rh["mean_words"], "mean sentence length"))
        out.append('<div class="cards">' + "".join(cards) + "</div>")
        st = m["stance"]
        rows = [[_e(k.replace("_", "-")), _e(v["per_1000"]), _e(f"{v['range'][0]}–{v['range'][1]}"),
                 f'<span class="{"medium" if v["verdict"] != "typical" else ""}">{_e(v["verdict"])}</span>']
                for k, v in st.items() if isinstance(v, dict)]
        out.append(f"<h3>Stance ({_e(m['field'])})</h3>" + _table(["Marker", "Per 1000 words", "Typical", "Verdict"], rows))
        if m["sections"]:
            rows = [[_e(s["section"]), _e(s["words"]), _e(s["mean_sentence"]), _e(f"{int(s['passive_share'] * 100)}%"),
                     _e(s["tense"]), _e(s.get("note", ""))] for s in m["sections"]]
            out.append("<h3>By section</h3>" + _table(["Section", "Words", "Mean sentence", "Passive", "Tense", "Note"], rows))
        ac = m["acronyms"]
        if ac["undefined"] or ac["used_before_definition"]:
            out.append("<h3>Acronyms</h3>" + _list(
                [f"never defined: {a}" for a in ac["undefined"]] + [f"used before definition: {a}" for a in ac["used_before_definition"]]))
        if m["hardest_sentences"]:
            rows = [[_e(h["line"]), _e(h["words"]), _e(h["sentence"])] for h in m["hardest_sentences"]]
            out.append("<h3>Hardest sentences</h3>" + _table(["Line", "Words", "Sentence"], rows))
    return "\n".join(out)


def _cite_html(c: dict) -> str:
    out = [f"<h2>Citations</h2><p>Style: <b>{_e(c['style'])}</b> · {_e(c['in_text'])} in-text · {_e(c['references'])} references</p>"]
    for title, key in (("Cited but not in the reference list", "missing_references"),
                       ("Never cited", "uncited_references"), ("Did you mean", "did_you_mean"),
                       ("Numbering", "order_issues"), ("Possible duplicates", "duplicates"),
                       ("Style issues", "style_issues"), ("BibTeX fields missing", "bib_missing_fields")):
        if c.get(key):
            out.append(f"<h3>{_e(title)}</h3>" + _list(c[key]))
    if c["dois"]["malformed"]:
        out.append("<h3>Malformed DOIs</h3>" + _list(c["dois"]["malformed"]))
    if c["claims_without_citation"]:
        rows = [[_e(x["line"]), _e(x["sentence"])] for x in c["claims_without_citation"]]
        out.append("<h3>Claims that may need a citation</h3>" + _table(["Line", "Sentence"], rows))
    return "\n".join(out)


def _diff_words(a: str, b: str) -> tuple[str, str]:
    import difflib
    wa, wb = a.split(), b.split()
    oa, ob = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, wa, wb).get_opcodes():
        if op == "equal":
            oa.append(_e(" ".join(wa[i1:i2])))
            ob.append(_e(" ".join(wb[j1:j2])))
        else:
            if i2 > i1:
                oa.append(f"<del>{_e(' '.join(wa[i1:i2]))}</del>")
            if j2 > j1:
                ob.append(f"<ins>{_e(' '.join(wb[j1:j2]))}</ins>")
    return " ".join(oa), " ".join(ob)


def _eval_html(r: dict) -> str:
    out = [f'<h2>Edit scorecard <span class="pill {_e(r["verdict"])}">{_e(r["verdict"])}</span></h2>']
    rows = [[f'<span class="{_e(x["result"])}">{_e(x["result"])}</span>', _e(x["check"]), _e(x["detail"])] for x in r["checks"]]
    out.append(_table(["Result", "Check", "Detail"], rows))
    rows = []
    for p in r["compare"]["pairs"]:
        if p["op"] == "unchanged":
            continue
        o, v = _diff_words(p["original"] or "", p["revised"] or "")
        flags = "".join(f'<div class="{_e(f["severity"])}">{_e(f["detail"])}</div>' for f in p["flags"]) or "✓"
        rows.append([_e(p["index"]), o or "—", v or "—", flags])
    out.append("<h3>Changes</h3>" + _table(["#", "Original", "Revised", "Meaning check"], rows))
    return "\n".join(out)


def build_html(scan_result=None, cite_result=None, evaluate_result=None, title="document") -> str:
    parts = [f"<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
             f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
             f"<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'\">"
             f"<title>Human Touch report: {_e(title)}</title><style>{CSS}</style></head><body><main>",
             "<h1>Human Touch report</h1>", f'<p class="sub">{_e(title)} · human-touch v{_e(__version__)}</p>']
    if evaluate_result:
        parts.append(_eval_html(evaluate_result))
    if scan_result:
        parts.append(_scan_html(scan_result))
    if cite_result:
        parts.append(_cite_html(cite_result))
    parts.append('<p class="note">Counts writing patterns and checks consistency. It does not estimate whether a text '
                 "was written by AI, predict any detector score, or prove that meaning is preserved.</p></main></body></html>")
    return "\n".join(parts)


def write_html(path, **kw) -> None:
    Path(path).write_text(build_html(**kw), encoding="utf8")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="report.py", description="self-contained HTML report")
    ap.add_argument("files", nargs="+", help="document, or original and revised")
    ap.add_argument("-o", "--out", default="human-touch-report.html")
    ap.add_argument("--field")
    a = ap.parse_args(argv)
    from humantouch import config
    from humantouch.citations import check
    from humantouch.reader import kind_of, read_docx_fields, read_text
    from scan import scan
    target = a.files[-1]
    text = read_text(target)
    cfg = config.load(target, {"field": a.field})
    kw = {"scan_result": scan(text, kind=kind_of(target), cfg=cfg),
          "cite_result": check(text, kind_of(target), "",
                               read_docx_fields(target) if target.lower().endswith(".docx") else None),
          "title": " → ".join(Path(f).name for f in a.files)}
    if len(a.files) == 2:
        from evaluate import evaluate
        kw["evaluate_result"] = evaluate(read_text(a.files[0]), text, kind_of(target), cfg)
    write_html(a.out, **kw)
    print(f"human-touch report: wrote {a.out}")
    return 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
