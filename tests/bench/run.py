#!/usr/bin/env python3
"""Measure the scanner on human-written and AI-style text.

    python3 tests/bench/run.py            # bundled sample (300 human abstracts, 12 AI-style)
    python3 tests/bench/run.py big.json   # your own JSON list of human texts

Human text: abstracts from the ACL 2020 and NAACL 2021 proceedings (ACL Anthology,
CC BY 4.0), written before ChatGPT's release. AI-style text: tests/bench/ai_style.txt,
written by Claude for this purpose. A flagged human abstract is a false positive.
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills" / "human-touch" / "scripts"))
from scan import scan  # noqa: E402


def run(texts, field="academic"):
    flagged = tells = words = 0
    cats = Counter()
    for t in texts:
        r = scan(t, with_metrics=False, field=field)
        flagged += r["tells"] > 0
        tells += r["tells"]
        words += r["words"]
        cats.update(h["type"] for h in r["hits"])
    return {"texts": len(texts), "flagged": flagged, "flagged_share": round(flagged / max(len(texts), 1), 3),
            "per_1000_words": round(tells * 1000 / max(words, 1), 2), "top": cats.most_common(6)}


def main(argv):
    human_path = Path(argv[0]) if argv else HERE / "human_sample.json"
    human = json.loads(human_path.read_text(encoding="utf8"))
    ai_raw = (HERE / "ai_style.txt").read_text(encoding="utf8")
    ai = [b.strip() for b in "\n".join(l for l in ai_raw.splitlines() if not l.startswith("#")).split("\n---\n") if b.strip()]
    h, a = run(human), run(ai)
    print(f"human  ({human_path.name}): {h['flagged']}/{h['texts']} flagged ({h['flagged_share']:.1%}), "
          f"{h['per_1000_words']} patterns per 1000 words")
    print(f"AI-style (ai_style.txt):    {a['flagged']}/{a['texts']} flagged ({a['flagged_share']:.1%}), "
          f"{a['per_1000_words']} patterns per 1000 words")
    print("human top:", h["top"])
    print("AI top:   ", a["top"])
    return 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
