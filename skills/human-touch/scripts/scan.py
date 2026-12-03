#!/usr/bin/env python3
"""
human-touch scan: finds common AI-writing tells in a text.

Usage:
    python3 scan.py paper.txt            # .txt, .md, .tex or .docx
    python3 scan.py paper.docx --json    # machine-readable output
    cat draft.txt | python3 scan.py -    # read from stdin

Standard library only. Reports line numbers and a summary score.
The score shows how many tells remain. It is NOT a prediction of any AI-detector result.
"""
import json
import re
import statistics
import sys
import zipfile
from pathlib import Path

MAX_BYTES = 50_000_000  # refuse files (or document.xml) larger than 50 MB

# ---------------------------------------------------------------- word lists
TELL_WORDS = {
    "delve": "examine / study", "delves": "examines", "delved": "examined", "delving": "examining",
    "underscore": "show", "underscores": "shows", "underscored": "showed", "underscoring": "showing",
    "showcase": "show", "showcases": "shows", "showcased": "showed", "showcasing": "showing",
    "pivotal": "important / key", "crucial": "important (or say why)", "vital": "important",
    "paramount": "most important", "intricate": "complex", "multifaceted": "complex (name the parts)",
    "nuanced": "detailed (or say how)", "meticulous": "careful", "meticulously": "carefully",
    "comprehensive": "full / detailed", "notably": "(delete) / in particular",
    "utilize": "use", "utilizes": "uses", "utilized": "used", "utilizing": "using",
    "facilitate": "help / enable", "facilitates": "helps", "bolster": "support", "foster": "support / build",
    "fosters": "supports", "enhance": "improve", "enhances": "improves", "enhancing": "improving",
    "realm": "field / area", "landscape": "field (unless technical)", "tapestry": "(delete)",
    "insights": "findings", "garner": "receive", "garnered": "received / attracted",
    "boasts": "has", "commendable": "(say what was done)", "noteworthy": "(say why)",
    "remarkable": "(say what)", "seamless": "(describe behaviour)", "seamlessly": "(delete)",
    "groundbreaking": "new (show evidence)", "cutting-edge": "recent", "revolutionary": "new", "revolutionize": "change (say how)", "revolutionise": "change (say how)", "transformative": "(say what changed)",
    "holistic": "(describe approach)", "synergy": "(describe interaction)",
    "embark": "begin", "unveil": "show / present", "unlock": "enable", "harness": "use",
    "myriad": "many", "plethora": "many", "navigate": "handle / manage", "navigating": "handling",
    "moreover": "also / (delete)", "furthermore": "also / (delete)", "additionally": "also / (delete)",
    "arguably": "(state your claim)", "invaluable": "useful (say how)", "testament": "(rewrite)",
}
# words that are fine when used technically: reported as "check", not "tell"
TECHNICAL_OK = {"robust", "significant", "significantly", "leverage", "paradigm", "framework", "novel"}

STOCK_PHRASES = [
    r"in today'?s (fast[- ]paced|ever[- ]evolving|digital|modern) (world|era|landscape)",
    r"it is (important|worth|crucial) (to note|noting|mentioning) that",
    r"it should be noted that", r"plays? an? (crucial|pivotal|vital|key|significant) role",
    r"a testament to", r"(stands|serves) as a (testament|reminder|cornerstone)",
    r"rich tapestry", r"intricate interplay", r"at the end of the day", r"when it comes to",
    r"in the (realm|landscape|arena) of", r"let'?s (dive|delve)", r"shed(s|ding)? light on",
    r"pav(e|es|ed|ing) the way", r"opens? (up )?new avenues", r"a growing body of (literature|research|evidence)",
    r"garnered (significant|considerable|increasing) attention", r"bridg(e|es|ing) the gap",
    r"valuable insights", r"underscores? the (need|importance)", r"highlight(s|ing)? the importance",
    r"in conclusion,? (this|it is clear)", r"a comprehensive (analysis|overview|review|study)",
    r"ever[- ]evolving", r"fast[- ]paced", r"game[- ]changer", r"double[- ]edged sword",
    r"navigat(e|ing) the complexities",
]
CHATBOT_RESIDUE = [
    r"\bcertainly!", r"great question", r"i hope this helps", r"let me know if",
    r"as an ai( language model)?", r"(as of|since) my (last|knowledge) (update|cutoff)",
    r"here(’|')?s (a|the) (revised|rewritten|improved) (version|paragraph)",
    r"\[(insert|add|citation needed|your)[^\]]*\]", r"feel free to",
]
HEDGE_STACK = r"\b(may|might|could) (potentially|possibly|perhaps|conceivably)\b"
NOT_ONLY = r"\bnot only\b.{0,80}\bbut also\b|\bit'?s not (just|merely|only)\b|\bnot just\b.{0,60}\bbut\b"
ING_TAIL = r"(,|\s[—–])\s+(highlighting|underscoring|emphasizing|emphasising|showcasing|reflecting|demonstrating|illustrating|signaling|signalling|marking|reinforcing|cementing)\b"
SERVES_AS = r"\b(serves|stands|acts) as\b"
VAGUE_ATTR = r"\b(experts|researchers|scholars|studies|research) (agree|argue|suggest|show|have shown|indicate)\b(?![^.]*[\(\[]\d|[^.]*\([A-Z][a-z]+)"
MARKDOWN = r"(\*\*[^*]+\*\*|^#{1,6}\s|^\s*[-*]\s\*\*|^---$)"
UNICODE_ODD = "→←✓✔✅•▪►★🚀✨💡📌"


def read_text(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    if p.suffix.lower() == ".docx":
        with zipfile.ZipFile(p) as z:
            info = z.getinfo("word/document.xml")
            if info.file_size > MAX_BYTES:
                sys.exit(f"document.xml is {info.file_size // 1_000_000} MB uncompressed; limit is {MAX_BYTES // 1_000_000} MB")
            xml = z.read(info).decode("utf8", errors="replace")
        xml = re.sub(r"</w:p>", "\n", xml)
        xml = re.sub(r"<w:tab/>", "\t", xml)
        text = re.sub(r"<[^>]+>", "", xml)
        for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'")):
            text = text.replace(a, b)
        return text
    if p.stat().st_size > MAX_BYTES:
        sys.exit(f"{p.name} is larger than {MAX_BYTES // 1_000_000} MB")
    return p.read_text(encoding="utf8", errors="replace")


REF_HEADING = re.compile(r"^\s*(#+\s*|\\section\*?\{)?(references|bibliography|works cited|literature cited|reference list)\}?\s*:?\s*$", re.I)


def _blank(m: re.Match) -> str:
    """Replace a protected span with spaces, keeping newlines so line numbers stay right."""
    return re.sub(r"[^\n]", " ", m.group(0))


def mask_protected(text: str) -> tuple[str, list[str]]:
    """Blank out code, equations, URLs, frontmatter, citation keys and the reference list.

    These are never edited by the skill, so they shouldn't be counted as tells.
    Returns the masked text and a list of what was skipped.
    """
    skipped = []
    rules = [
        ("frontmatter", r"\A---\n.*?\n---\n"),
        ("code blocks", r"```.*?```|~~~.*?~~~"),
        ("equations", r"\$\$.*?\$\$|\\\[.*?\\\]|\\begin\{(equation|align|gather|math|displaymath)\*?\}.*?\\end\{\1\*?\}"),
        ("inline code", r"`[^`\n]+`"),
        ("inline math", r"(?<![\\$\w])\$(?=\S)[^$\n]+?(?<=\S)\$(?!\d)"),
        ("citation keys", r"\\(cite|citep|citet|ref|eqref|label)\{[^}]*\}"),
        ("URLs", r"https?://\S+|www\.\S+"),
    ]
    for name, pat in rules:
        new = re.sub(pat, _blank, text, flags=re.S)
        if new != text:
            skipped.append(name)
        text = new
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if REF_HEADING.match(line):
            lines[i + 1:] = [""] * (len(lines) - i - 1)
            skipped.append("reference list")
            break
    return "\n".join(lines), skipped


def scan(text: str, markdown_file: bool = False) -> dict:
    text, skipped = mask_protected(text)
    lines = text.splitlines()
    hits = []

    def add(kind, line_no, match, fix=""):
        hits.append({"type": kind, "line": line_no, "match": match.strip()[:80], "fix": fix})

    for i, line in enumerate(lines, 1):
        low = line.lower()
        for ch in "—":
            for _ in range(line.count(ch)):
                add("em-dash", i, ch, "comma, colon, parentheses or new sentence")
        for m in re.finditer(r"\s–\s", line):
            add("en-dash-as-em", i, m.group(), "comma, colon or new sentence")
        for w in re.findall(r"[a-z][a-z-]+", low):
            if w in TELL_WORDS:
                add("tell-word", i, w, TELL_WORDS[w])
            elif w in TECHNICAL_OK:
                add("check-word", i, w, "keep only if used in its technical sense")
        for pat in STOCK_PHRASES:
            for m in re.finditer(pat, low):
                add("stock-phrase", i, m.group(), "state the actual subject, result or citation")
        for pat in CHATBOT_RESIDUE:
            for m in re.finditer(pat, low):
                add("chatbot-residue", i, m.group(), "delete")
        for m in re.finditer(HEDGE_STACK, low):
            add("hedge-stack", i, m.group(), "use one hedge")
        for m in re.finditer(NOT_ONLY, low):
            add("not-only/not-just", i, m.group(), "max one per paper")
        for m in re.finditer(ING_TAIL, low):
            add("ing-tail", i, m.group(), "delete or make a separate evidenced sentence")
        for m in re.finditer(SERVES_AS, low):
            add("serves-as", i, m.group(), "use 'is'")
        for m in re.finditer(VAGUE_ATTR, line, flags=re.I):
            add("vague-attribution", i, m.group(), "add a citation or cut")
        for m in re.finditer(MARKDOWN, line):
            if markdown_file and not m.group(0).startswith("**"):
                continue  # headings and rules are normal in .md files
            add("markdown/bold", i, m.group(), "remove formatting")
        for ch in UNICODE_ODD:
            if ch in line:
                add("odd-unicode", i, ch, "plain text")
        if ("“" in line or "”" in line) and '"' in line:
            add("mixed-quotes", i, line[:40], "make quotes consistent")

    # sentence-level rhythm
    body = re.sub(r"\s+", " ", text)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"“(])", body) if len(s.split()) > 2]
    lengths = [len(s.split()) for s in sentences]
    rhythm = {}
    if len(lengths) >= 5:
        mean = statistics.mean(lengths)
        sd = statistics.pstdev(lengths)
        rhythm = {
            "sentences": len(lengths),
            "mean_words": round(mean, 1),
            "stdev_words": round(sd, 1),
            "variation": round(sd / mean, 2) if mean else 0,
            "verdict": "uniform: vary sentence length" if mean and sd / mean < 0.3 else "ok",
        }
        # triads: "X, Y, and Z"
        triads = len(re.findall(r"\b\w+, \w+(?: \w+)?,? and \w+\b", body))
        rhythm["triads"] = triads
        # repeated openers
        openers = [s.split()[0].lower() for s in sentences]
        rep = [openers[k] for k in range(2, len(openers)) if openers[k] == openers[k - 1] == openers[k - 2]]
        if rep:
            rhythm["repeated_openers"] = sorted(set(rep))

    words = max(len(body.split()), 1)
    real_tells = [h for h in hits if h["type"] != "check-word"]
    per_1000 = round(len(real_tells) * 1000 / words, 1)
    counts = {}
    for h in hits:
        counts[h["type"]] = counts.get(h["type"], 0) + 1
    return {
        "words": words,
        "tells": len(real_tells),
        "tells_per_1000_words": per_1000,
        "rating": "clean" if per_1000 < 2 else "light" if per_1000 < 6 else "heavy",
        "counts": counts,
        "rhythm": rhythm,
        "hits": hits,
        "skipped": skipped,
        "note": "Counts style tells only. It does not predict any AI-detector score.",
    }


def print_report(r: dict) -> None:
    print(f"\nhuman-touch scan: {r['words']} words, {r['tells']} tells "
          f"({r['tells_per_1000_words']}/1000 words) → {r['rating'].upper()}")
    if r["counts"]:
        print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(r["counts"].items(), key=lambda x: -x[1])))
    if r["rhythm"]:
        rh = r["rhythm"]
        print(f"  rhythm: {rh['sentences']} sentences, mean {rh['mean_words']} words, "
              f"variation {rh['variation']} ({rh['verdict']}), triads {rh['triads']}"
              + (f", repeated openers {rh['repeated_openers']}" if rh.get("repeated_openers") else ""))
    if r.get("skipped"):
        print("  skipped (never edited): " + ", ".join(r["skipped"]))
    print()
    for h in r["hits"]:
        print(f"  L{h['line']:<5} {h['type']:<18} “{h['match']}”" + (f"  → {h['fix']}" if h["fix"] else ""))
    print(f"\n  {r['note']}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = sys.argv[1]
    result = scan(read_text(src), markdown_file=src.lower().endswith((".md", ".markdown")))
    if "--json" in sys.argv:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_report(result)
