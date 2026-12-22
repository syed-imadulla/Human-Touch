"""Compare an original and a revised text for meaning risks.

Aligns sentences, then checks each changed pair for:

  numbers      dropped, changed or newly added numbers, percentages, p-values, units
  citations    dropped or newly added citations ([12], (Smith, 2020), \\cite{key})
  hedges       uncertainty removed ("may improve" -> "improves")
  boosters     certainty added ("clearly", "significantly", "proves")
  negations    "not", "no", "without" ... added or removed
  causation    "associated with" -> "caused"
  modals       may/might/could -> will/must/does
  protected    equations, inline code, URLs and DOIs changed
  terms        acronyms, dataset/model names and technical terms dropped
  claim logic  roles reversed, figures swapped, units/scale, bounds, conditions, attribution,
               scope and new endorsements (see claims.py)

These checks catch common ways an edit changes a scientific claim. They cannot prove that
meaning is preserved. Every flagged change needs a human read.
"""
from __future__ import annotations

import difflib
import re
from collections import Counter
from dataclasses import dataclass, field

from . import claims
from .patterns import rules
from .protect import REF_HEADING, reference_section
from .text import sentences

NUM_RE = re.compile(
    r"(?<![\w.])([<>≤≥=±~]\s?)?\d+(?:,\d{3})*(?:\.\d+)?(?:\s?(?:%|‰|°C|mg|kg|g|ml|mL|cm|mm|km|m|s|ms|min|h|Hz|kHz|MHz|GHz|GB|MB|TB|K|M|B)\b)?"
)
CITE_PATTERNS = [
    re.compile(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}"),
    re.compile(r"\[(\d+(?:\s*[-–,]\s*\d+)*)\]"),
    re.compile(r"\(([A-Z][A-Za-z'’-]+(?:\s+(?:et al\.?|and|&)\s*[A-Z]?[A-Za-z'’-]*)?,?\s+\d{4}[a-z]?(?:\s*[;,]\s*[A-Z][A-Za-z'’-]+(?:\s+(?:et al\.?|and|&)\s*[A-Z]?[A-Za-z'’-]*)?,?\s+\d{4}[a-z]?)*)\)"),
    re.compile(r"\b([A-Z][A-Za-z'’-]+(?:\s+et al\.?)?)\s+\((\d{4}[a-z]?)\)"),
]
PROTECTED_RE = re.compile(r"\$[^$\n]+\$|\\\(.*?\\\)|`[^`\n]+`|https?://\S+|\b10\.\d{4,9}/\S+")
TERM_RE = re.compile(
    r"\b(?:[A-Z]{2,}[A-Za-z0-9]*(?:-[A-Za-z0-9]+)*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*|[A-Za-z]+-\d+[A-Za-z0-9-]*)\b"
)
STRONG_MODALS = {"will", "must", "does", "do", "is", "are", "always", "shall"}
WEAK_MODALS = {"may", "might", "could", "can", "would", "should"}


@dataclass
class Flag:
    kind: str
    severity: str   # high | medium | info
    detail: str


@dataclass
class Pair:
    index: int
    op: str          # unchanged | changed | removed | added
    original: str
    revised: str
    flags: list = field(default_factory=list)


def _norm_num(s: str) -> str:
    s = re.sub(r"\s+", "", s)
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)


def numbers(text: str) -> Counter:
    return Counter(_norm_num(m.group(0)) for m in NUM_RE.finditer(text))


def _cite_tokens(text: str) -> Counter:
    out = Counter()
    for m in CITE_PATTERNS[0].finditer(text):
        for k in m.group(1).split(","):
            if k.strip():
                out["key:" + k.strip()] += 1
    for m in CITE_PATTERNS[1].finditer(text):
        for part in re.split(r"\s*,\s*", m.group(1)):
            r = re.split(r"\s*[-–]\s*", part)
            if len(r) == 2 and r[0].isdigit() and r[1].isdigit() and int(r[1]) - int(r[0]) < 200:
                for n in range(int(r[0]), int(r[1]) + 1):
                    out[f"num:{n}"] += 1
            elif part.strip().isdigit():
                out[f"num:{part.strip()}"] += 1
    for m in CITE_PATTERNS[2].finditer(text):
        for item in re.split(r"\s*;\s*", m.group(1)):
            name = re.match(r"[A-Z][A-Za-z'’-]+", item)
            year = re.search(r"\d{4}[a-z]?", item)
            if name and year:
                out[f"ay:{name.group(0).lower()} {year.group(0)}"] += 1
    for m in CITE_PATTERNS[3].finditer(text):
        name = re.match(r"[A-Z][A-Za-z'’-]+", m.group(1))
        if name:
            out[f"ay:{name.group(0).lower()} {m.group(2)}"] += 1
    return out


def citations(text: str) -> Counter:
    return _cite_tokens(text)


def _wordset(text: str, vocab) -> Counter:
    low = text.lower()
    return Counter(w for w in re.findall(r"[a-z]+(?:'[a-z]+)?", low) if w in vocab)


_SAME_STRENGTH = {"critical": "importance", "essential": "importance", "crucial": "importance", "vital": "importance"}


def _booster_key(w: str, vocab: set):
    """Group a word into its booster family, so a change of form ("demonstrating" -> "demonstrates")
    or a swap between equally strong words ("critical" -> "essential") isn't reported as added certainty."""
    if w in _SAME_STRENGTH:
        return _SAME_STRENGTH[w]
    for stem, key in (("demonstrat", "demonstrate"), ("revolution", "revolutionize"), ("transform", "transform"),
                      ("significant", "significant"), ("establish", "establish"), ("confirm", "confirm"),
                      ("guarantee", "guarantee")):
        if w.startswith(stem):
            return key
    if re.fullmatch(r"prov(e|es|ed|en|ing)", w):
        return "prove"
    return w if w in vocab else None


def boosters(text: str) -> Counter:
    vocab = set(rules()["boosters"])
    keys = (_booster_key(w, vocab) for w in re.findall(r"[a-z]+", text.lower()))
    return Counter(k for k in keys if k)


MD_ESCAPE_RE = re.compile(r"\\[_~*#]|\\\\[{}]")
DISPLAY_RE = re.compile(r"\\\[|\\\(")


def format_damage(original: str, revised: str) -> list:
    """Chat apps sometimes return LaTeX formatted for the chat window, not the document."""
    out = []
    added_esc = len(MD_ESCAPE_RE.findall(revised)) - len(MD_ESCAPE_RE.findall(original))
    if added_esc > 0:
        out.append(f"Markdown escapes inserted ({added_esc}: e.g. \\_ \\~ \\\\{{): the text was formatted for a chat window and will not compile")
    if "$" in original and len(DISPLAY_RE.findall(revised)) > len(DISPLAY_RE.findall(original)):
        out.append("maths delimiters changed ($...$ became \\[...\\] or \\(...\\)): keep the author's delimiters")
    return out


_NOTE_RE = re.compile(r"\[(?=[^\]]*[A-Za-z]{2})(?![A-Z][^\]]*\d{4})[^\]\n]{2,80}\]")


def _strip_latex(text: str) -> str:
    text = re.sub(r"\$[^$]*\$", " ", text)
    return re.sub(r"\\[A-Za-z]+(\[[^\]]*\])?(\{[^}]*\})*", " ", text)


def inserted_notes(original: str, revised: str) -> list:
    """Bracketed notes or placeholders the editor added inside the text ("[add a citation]", "[X]")."""
    before = set(_NOTE_RE.findall(_strip_latex(original)))
    return [n for n in _NOTE_RE.findall(_strip_latex(revised)) if n not in before]


def terms(text: str) -> Counter:
    R = rules()
    tech = set(R["technical_words"])
    c = Counter(m.group(0) for m in TERM_RE.finditer(text))
    c.update(w for w in re.findall(r"[A-Za-z]+", text) if w.lower() in tech)
    return c


def _strip_refs(text: str) -> str:
    out, cut = [], False
    for line in text.split("\n"):
        if REF_HEADING.match(line):
            cut = True
        if not cut:
            out.append(line)
    return "\n".join(out)


def _norm_sentence(s: str) -> str:
    return re.sub(r"\W+", " ", s.lower()).strip()


def align(original: str, revised: str) -> list[Pair]:
    a = [s.text for s in sentences(original)]
    b = [s.text for s in sentences(revised)]
    sm = difflib.SequenceMatcher(None, [_norm_sentence(x) for x in a], [_norm_sentence(x) for x in b], autojunk=False)
    pairs: list[Pair] = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                pairs.append(Pair(0, "unchanged", a[i1 + k], b[j1 + k]))
        elif op == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                pairs.append(Pair(0, "changed", a[i1 + k], b[j1 + k]))
        elif op == "replace":
            pairs.extend(_match_block(a[i1:i2], b[j1:j2]))
        elif op == "delete":
            pairs.append(Pair(0, "removed", " ".join(a[i1:i2]), ""))
        elif op == "insert":
            pairs.append(Pair(0, "added", "", " ".join(b[j1:j2])))
    for i, p in enumerate(pairs, 1):
        p.index = i
    return pairs


def _sim(x: str, y: str) -> float:
    return difflib.SequenceMatcher(None, _norm_sentence(x).split(), _norm_sentence(y).split(), autojunk=False).ratio()


def _match_block(A: list[str], B: list[str], floor: float = 0.3) -> list[Pair]:
    """Pair sentences inside a changed block in order, so one changed sentence doesn't drag its
    neighbours into a single giant pair. Handles one sentence split in two and two merged in one."""
    out: list[Pair] = []
    j = 0
    for a in A:
        best, bj = 0.0, -1
        for k in range(j, len(B)):
            s = _sim(a, B[k])
            if s > best:
                best, bj = s, k
        prev = out[-1] if out and out[-1].op == "changed" else None
        if prev is not None and _sim(prev.original + " " + a, prev.revised) > max(best, _sim(prev.original, prev.revised)) + 0.05:
            prev.original += " " + a      # two sentences merged into one
            continue
        if bj < 0 or best < floor:
            out.append(Pair(0, "removed", a, ""))
            continue
        for k in range(j, bj):
            out.append(Pair(0, "added", "", B[k]))
        rev, j = B[bj], bj + 1
        if j < len(B) and _sim(a, rev + " " + B[j]) > best + 0.05:
            rev, j = rev + " " + B[j], j + 1   # one sentence split in two
        out.append(Pair(0, "changed", a, rev))
    for k in range(j, len(B)):
        out.append(Pair(0, "added", "", B[k]))
    return out


def _diff(a: Counter, b: Counter) -> tuple[list, list]:
    return sorted((a - b).elements()), sorted((b - a).elements())


def check_pair(p: Pair, doc_orig: dict, doc_rev: dict) -> list[Flag]:
    R = rules()
    o, r = p.original, p.revised
    flags: list[Flag] = []
    if p.op == "removed":
        lost_nums = [n for n in numbers(o) if n not in doc_rev["numbers"]]
        lost_cites = [c for c in citations(o) if c not in doc_rev["citations"]]
        detail = "sentence removed"
        if lost_nums or lost_cites:
            detail += f"; lost numbers {lost_nums or '-'}; lost citations {[c.split(':', 1)[1] for c in lost_cites] or '-'}"
            flags.append(Flag("content", "high", detail))
        else:
            flags.append(Flag("content", "medium", detail + ": confirm no claim was lost"))
        return flags
    if p.op == "added":
        for d in claims.endorsement_added("", r):
            flags.append(Flag("endorsement", "high", d))
        new_nums = [n for n in numbers(r) if n not in doc_orig["numbers"]]
        new_cites = [c for c in citations(r) if c not in doc_orig["citations"]]
        sev = "high" if new_nums or new_cites else "medium"
        flags.append(Flag("content", sev, "new sentence: confirm it adds no unsupported claim"
                          + (f"; new numbers {new_nums}" if new_nums else "")
                          + (f"; new citations {[c.split(':', 1)[1] for c in new_cites]}" if new_cites else "")))
        return flags

    # numbers and citations: only flag what is missing/new in the whole other document
    lost, new = _diff(numbers(o), numbers(r))
    lost = [n for n in lost if n not in doc_rev["numbers"]]
    new = [n for n in new if n not in doc_orig["numbers"]]
    if lost:
        flags.append(Flag("numbers", "high", f"number(s) dropped or changed: {', '.join(lost)}"))
    if new:
        flags.append(Flag("numbers", "high", f"new number(s) not in the original: {', '.join(new)}"))
    lost, new = _diff(citations(o), citations(r))
    lost = [c for c in lost if c not in doc_rev["citations"]]
    new = [c for c in new if c not in doc_orig["citations"]]
    if lost:
        flags.append(Flag("citations", "high", "citation(s) dropped: " + ", ".join(c.split(":", 1)[1] for c in lost)))
    if new:
        flags.append(Flag("citations", "high", "new citation(s), verify they exist: " + ", ".join(c.split(":", 1)[1] for c in new)))

    ho, hr = _wordset(o, set(R["hedges"])), _wordset(r, set(R["hedges"]))
    if sum(ho.values()) and not sum(hr.values()):
        flags.append(Flag("hedges", "high", f"uncertainty removed: {', '.join(sorted(ho))} no longer present"))
    elif sum(hr.values()) < sum(ho.values()):
        flags.append(Flag("hedges", "medium", f"fewer hedges ({', '.join(sorted((ho - hr).elements()))} removed); fine only if it was a stacked hedge"))

    bo, br = boosters(o), boosters(r)
    added = sorted((br - bo).elements())
    if added:
        flags.append(Flag("boosters", "high", f"certainty added: {', '.join(added)}"))

    assoc_o = _wordset(o, set(R["association_words"]))
    cause_new = _wordset(r, set(R["causal_words"])) - _wordset(o, set(R["causal_words"]))
    if assoc_o and cause_new and sum(_wordset(r, set(R["association_words"])).values()) < sum(assoc_o.values()):
        flags.append(Flag("causation", "high", f"association became causation: {', '.join(sorted(assoc_o))} -> {', '.join(sorted(cause_new))}"))

    no, nr = _wordset(o, set(R["negations"])), _wordset(r, set(R["negations"]))
    if sum(no.values()) != sum(nr.values()):
        flags.append(Flag("negations", "high", f"negation changed: {dict(no) or 'none'} -> {dict(nr) or 'none'}"))

    mo, mr = _wordset(o, WEAK_MODALS), _wordset(r, WEAK_MODALS)
    if sum(mo.values()) > sum(mr.values()) and (_wordset(r, STRONG_MODALS) - _wordset(o, STRONG_MODALS)):
        flags.append(Flag("modals", "high", f"modal strengthened: {', '.join(sorted(mo - mr))} -> {', '.join(sorted(_wordset(r, STRONG_MODALS) - _wordset(o, STRONG_MODALS)))}"))

    po, pr = Counter(PROTECTED_RE.findall(o)), Counter(PROTECTED_RE.findall(r))
    if po != pr:
        lostp, newp = _diff(po, pr)
        flags.append(Flag("protected", "high", f"equation/code/link changed: removed {lostp or '-'}, added {newp or '-'}"))

    to, tr = terms(o), terms(r)
    lost_terms = [t for t in sorted((to - tr).elements()) if t not in doc_rev["terms"]]
    if lost_terms:
        flags.append(Flag("terms", "medium", f"term(s) no longer present: {', '.join(lost_terms)}"))

    new_strong = sorted(set(_wordset(r, {"will", "must", "always", "never"})) - set(_wordset(o, {"will", "must", "always", "never"})))
    if new_strong and not any(f.kind == "modals" for f in flags):
        flags.append(Flag("modals", "medium", f"stronger wording added: {', '.join(new_strong)}"))

    for kind, sev, detail in claims.check(o, r):
        flags.append(Flag(kind, sev, detail))

    sim = difflib.SequenceMatcher(None, _norm_sentence(o).split(), _norm_sentence(r).split(), autojunk=False).ratio()
    if sim < 0.35:
        flags.append(Flag("rewrite", "medium", f"sentence substantially rewritten (word overlap {int(sim * 100)}%); confirm it makes the same claim"))

    lo, lr = len(o.split()), len(r.split())
    if lo >= 12 and lr < lo * 0.5:
        flags.append(Flag("length", "info", f"sentence shortened from {lo} to {lr} words; check nothing was lost"))
    return flags


def edit_ratio(original: str, revised: str) -> float:
    """Share of the original's words that were replaced, deleted or moved (0 = untouched).
    A high ratio on text that was already clear means over-editing."""
    a, b = original.split(), revised.split()
    if not a:
        return 0.0
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    touched = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")
    return round(min(touched / len(a), 1.0), 3)


def compare(original: str, revised: str) -> dict:
    o_body, r_body = _strip_refs(original), _strip_refs(revised)
    doc_o = {"numbers": numbers(o_body), "citations": citations(o_body), "terms": terms(o_body)}
    doc_r = {"numbers": numbers(r_body), "citations": citations(r_body), "terms": terms(r_body)}
    pairs = align(o_body, r_body)
    for p in pairs:
        if p.op != "unchanged":
            p.flags = check_pair(p, doc_o, doc_r)
    by_index = {p.index: p for p in pairs}
    for idx, detail in claims.figures_swapped_across([(p.index, p.original, p.revised) for p in pairs if p.op == "changed"]):
        by_index[idx].flags.append(Flag("figures", "high", detail))

    ref_o, ref_r = reference_section(original).strip(), reference_section(revised).strip()
    doc_flags = []
    if ref_o and ref_o != ref_r:
        doc_flags.append(Flag("references", "high", "the reference list was changed; Human Touch should never rewrite it"))
    lost_n, new_n = _diff(doc_o["numbers"], doc_r["numbers"])
    lost_c, new_c = _diff(doc_o["citations"], doc_r["citations"])

    notes = inserted_notes(original, revised)
    if notes:
        doc_flags.append(Flag("protected", "high", f"notes or placeholders inserted into the text ({len(notes)}): "
                              + ", ".join(notes[:4]) + "; questions for the author belong outside the text"))
    for msg in format_damage(original, revised):
        doc_flags.append(Flag("protected", "high", msg))
    from .consistency import new_issues
    for issue in new_issues(original, revised):
        doc_flags.append(Flag("consistency", "medium", "new inconsistency: " + issue["detail"]))

    changed = [p for p in pairs if p.op != "unchanged"]
    all_flags = [f for p in changed for f in p.flags] + doc_flags
    sev = Counter(f.severity for f in all_flags)
    return {
        "sentences": {"original": sum(1 for p in pairs if p.original), "revised": sum(1 for p in pairs if p.revised),
                      "changed": sum(1 for p in pairs if p.op == "changed"),
                      "removed": sum(1 for p in pairs if p.op == "removed"),
                      "added": sum(1 for p in pairs if p.op == "added")},
        "flags": {"high": sev.get("high", 0), "medium": sev.get("medium", 0), "info": sev.get("info", 0)},
        "document": {
            "numbers_lost": lost_n, "numbers_new": new_n,
            "citations_lost": [c.split(":", 1)[1] for c in lost_c],
            "citations_new": [c.split(":", 1)[1] for c in new_c],
            "flags": [f.__dict__ for f in doc_flags],
            "edit_ratio": edit_ratio(o_body, r_body),
        },
        "pairs": [{"index": p.index, "op": p.op, "original": p.original, "revised": p.revised,
                   "flags": [f.__dict__ for f in p.flags]} for p in pairs],
        "note": ("Automated checks cover numbers, citations, hedges, boosters, negations, modal verbs, "
                 "protected content, technical terms and claim logic (roles, figures, units, bounds, conditions, "
                 "attribution, scope). They cannot confirm that meaning is preserved: "
                 "read every flagged change."),
    }
