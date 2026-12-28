"""Writing characteristics: rhythm, openers, repetition, paragraphs, readability, generic
phrasing and transitions.

These describe how a text is written. They are NOT evidence of who or what wrote it, and
none of them is an AI probability. Many careful human writers score "uniform" or
"repetitive" on some of these, and that's fine; they are prompts for revision, not verdicts.
"""
from __future__ import annotations

import re
import statistics
from collections import Counter

from .patterns import rules
from .text import paragraphs, section_at, sections, sentences, syllables, words


def _round(x: float, n: int = 1) -> float:
    return round(x, n)


def rhythm(sents) -> dict:
    lengths = [len(words(s.text)) for s in sents if len(words(s.text)) > 2]
    if len(lengths) < 5:
        return {"sentences": len(lengths), "note": "too few sentences for rhythm statistics"}
    mean = statistics.mean(lengths)
    sd = statistics.pstdev(lengths)
    cv = sd / mean if mean else 0
    return {
        "sentences": len(lengths),
        "mean_words": _round(mean),
        "stdev_words": _round(sd),
        "variation": _round(cv, 2),
        "shortest": min(lengths),
        "longest": max(lengths),
        "long_sentences": sum(1 for n in lengths if n > 35),
        "verdict": "uniform: vary sentence length" if cv < 0.3 else "ok",
    }


def openers(sents) -> dict:
    firsts = []
    for s in sents:
        ws = words(s.text)
        if ws:
            firsts.append(ws[0].lower())
    if not firsts:
        return {}
    counts = Counter(firsts)
    n = len(firsts)
    repeated = {w: c for w, c in counts.most_common() if c >= 3 and c / n >= 0.15}
    runs = sorted({firsts[i] for i in range(2, n) if firsts[i] == firsts[i - 1] == firsts[i - 2]})
    return {"most_common": counts.most_common(5), "repeated": repeated, "runs_of_three": runs}


def repetition(text: str) -> dict:
    R = rules()
    stop = set(R["stopwords"])
    ws = [w.lower().strip("'’-") for w in words(text)]
    content = [w for w in ws if w not in stop and len(w) > 3]
    total = max(len(ws), 1)
    counts = Counter(content)
    threshold = max(4, round(total * 0.01))
    top = [(w, c) for w, c in counts.most_common(15) if c >= threshold]
    grams = Counter()
    for n in (2, 3):
        for i in range(len(ws) - n + 1):
            g = ws[i:i + n]
            if g[0] in stop and g[-1] in stop:
                continue
            if sum(1 for x in g if x not in stop) == 0:
                continue
            grams[" ".join(g)] += 1
    phrases = [(g, c) for g, c in grams.most_common(40) if c >= 3][:10]
    return {"frequent_words": top, "repeated_phrases": phrases,
            "note": "Repeated technical terms are expected; look for repeated non-technical words and phrases."}


def paragraph_shape(text: str) -> dict:
    paras = paragraphs(text)
    if not paras:
        return {}
    info = []
    for _, p in paras:
        n_words = len(words(p))
        n_sents = max(1, len([s for s in sentences(p)]))
        info.append((n_words, n_sents))
    wl = [w for w, _ in info if w > 0]
    return {
        "paragraphs": len(info),
        "mean_words": _round(statistics.mean(wl)) if wl else 0,
        "very_long": sum(1 for w, _ in info if w > 250),
        "one_sentence": sum(1 for w, s in info if s == 1 and w > 0),
        "similar_length": bool(len(wl) >= 4 and statistics.pstdev(wl) / max(statistics.mean(wl), 1) < 0.15),
    }


def readability(text: str, sents) -> dict:
    ws = words(text)
    n_s = max(len(sents), 1)
    n_w = max(len(ws), 1)
    syl = sum(syllables(w) for w in ws)
    fre = 206.835 - 1.015 * (n_w / n_s) - 84.6 * (syl / n_w)
    fkgl = 0.39 * (n_w / n_s) + 11.8 * (syl / n_w) - 15.59
    return {
        "flesch_reading_ease": _round(fre),
        "flesch_kincaid_grade": _round(fkgl),
        "avg_words_per_sentence": _round(n_w / n_s),
        "note": "Academic writing normally scores 10-30 on reading ease. Use this to spot unusually dense passages, not as a target.",
    }


def generic_phrasing(text: str, sents) -> dict:
    R = rules()
    out = {"openings": [], "closings": []}
    for key, pats in (("openings", R["generic_openings"]), ("closings", R["generic_closings"])):
        for s in sents:
            for p in pats:
                m = re.search(p, s.text, re.I)
                if m:
                    out[key].append({"line": s.line, "match": m.group(0)})
                    break
    return out


def transitions(sents) -> dict:
    R = rules()
    starts = Counter()
    for s in sents:
        low = s.text.lower()
        for t in R["transitions"]:
            if low.startswith(t + ",") or low.startswith(t + " "):
                starts[t] += 1
                break
    n = max(len(sents), 1)
    share = sum(starts.values()) / n
    return {
        "sentences_starting_with_connector": sum(starts.values()),
        "share": _round(share, 2),
        "by_connector": starts.most_common(),
        "verdict": "heavy: cut connectors that only add rhythm" if share > 0.25 and n >= 6 else "ok",
    }


def triads(text: str) -> int:
    return len(re.findall(r"\b[\w-]+, [\w-]+(?: [\w-]+)?,? and [\w-]+\b", text))


PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(?:\w+ed|\w+en|built|done|made|found|shown|given|known|seen|taken|held|led|set|put|run|kept|thought|brought|taught|sought|understood|chosen|drawn|grown|written)\b",
    re.I)
# Finite-verb tense, roughly: auxiliaries plus simple-past "-ed" verbs not preceded by an auxiliary
# (so "is scored" counts as present, "was scored" and "we scored" as past).
PAST_RE = re.compile(r"\b(?:was|were|did|had)\b|(?<!\bis )(?<!\bare )(?<!\bbe )(?<!\bbeen )(?<!\bhas )(?<!\bhave )(?<!\bwas )(?<!\bwere )(?<!\bhad )\b\w{3,}ed\b", re.I)
PRESENT_RE = re.compile(r"\b(?:is|are|does|do|has|have)\b|\b(?:we|they|I)\s+(?!(?:was|were|had|did|will|would|could|should|may|might|can|also)\b)(?!\w+ed\b)[a-z]+\b", re.I)
ACRO_RE = re.compile(r"\b([A-Z][A-Z0-9]{1,9}s?)\b")


def stance(text: str, field: str = "academic") -> dict:
    R = rules()
    ws = [w.lower() for w in words(text)]
    n = max(len(ws), 1)
    hedges = sum(1 for w in ws if w in set(R["hedges"]))
    boosters = sum(1 for w in ws if w in set(R["boosters"]))
    selfm = sum(1 for w in ws if w in set(R["self_mention"]))
    prof = R["profiles"].get(field, R["profiles"]["academic"])["stance"]
    out = {}
    for name, count in (("hedges", hedges), ("boosters", boosters), ("self_mention", selfm)):
        per = round(count * 1000 / n, 1)
        lo, hi = prof[name]
        out[name] = {"per_1000": per, "range": [lo, hi],
                     "verdict": "low" if per < lo else "high" if per > hi else "typical"}
    out["note"] = ("Typical ranges for published research writing in this field (approximate). "
                   "AI-polished drafts often run low on hedges and self-mention.")
    if n < 300:
        out["note"] += " Under 300 words these rates are unreliable."
    return out


def acronyms(text: str) -> dict:
    R = rules()
    common = set(R["common_acronyms"])
    first_use, defined_at = {}, {}
    for m in ACRO_RE.finditer(text):
        a = m.group(1).rstrip("s") if m.group(1).endswith("s") and m.group(1)[:-1].isupper() else m.group(1)
        if a in common or a.isdigit() or len(a) < 2 or re.fullmatch(r"[IVXLC]+", a):
            continue
        first_use.setdefault(a, m.start())
        before = text[max(0, m.start() - 2): m.start()]
        after = text[m.end(): m.end() + 1]
        if before.endswith("(") and after == ")":
            defined_at.setdefault(a, m.start())
        elif after == " " and re.match(r"\s*\(", text[m.end():m.end() + 3]):
            defined_at.setdefault(a, m.start())  # "ACR (expanded form)"
    undefined = sorted(a for a in first_use if a not in defined_at)
    late = sorted(a for a in first_use if a in defined_at and defined_at[a] - first_use[a] > 60)
    return {"found": len(first_use), "undefined": undefined[:20], "used_before_definition": late[:20],
            "note": "Acronyms should be spelled out at first use, e.g. 'convolutional neural network (CNN)'. Common ones (DNA, GPU, WHO…) are skipped."}


def mtld(ws: list[str], threshold: float = 0.72) -> float:
    """Measure of Textual Lexical Diversity (McCarthy & Jarvis, 2010), forward+backward mean."""
    def one(seq):
        factors, types, count = 0.0, set(), 0
        for w in seq:
            count += 1
            types.add(w)
            if len(types) / count <= threshold:
                factors += 1
                types, count = set(), 0
        if count:
            ttr = len(types) / count
            factors += (1 - ttr) / (1 - threshold) if ttr < 1 else 0
        return len(seq) / factors if factors else float(len(seq))
    if len(ws) < 50:
        return 0.0
    return round((one(ws) + one(list(reversed(ws)))) / 2, 1)


def voice_and_style(sents) -> dict:
    R = rules()
    n = max(len(sents), 1)
    passive = sum(1 for s in sents if PASSIVE_RE.search(s.text))
    frames = [re.compile(p, re.I) for p in R["nominalisation_frames"]]
    noms = sum(len(f.findall(s.text)) for f in frames for s in sents)
    return {"passive_sentences": passive, "passive_share": round(passive / n, 2),
            "nominalisation_frames": noms,
            "note": "Passive voice is normal in methods; 'the measurement of X' can often become 'we measured X'."}


def hardest(sents, k: int = 5) -> list:
    scored = []
    for s in sents:
        ws = words(s.text)
        if len(ws) < 8:
            continue
        syl = sum(syllables(w) for w in ws) / len(ws)
        score = len(ws) + 12 * syl + 2 * s.text.count(",") + 3 * len(re.findall(r"\b\w+(?:tion|sion|ment|ance|ence)\b", s.text))
        scored.append((round(score, 1), s.line, s.text))
    scored.sort(reverse=True)
    return [{"line": ln, "words": len(words(tx)), "sentence": tx[:220]} for _, ln, tx in scored[:k]]


def by_section(masked_text: str, sents, field: str) -> list:
    R = rules()
    secs = sections(masked_text, R["section_names"])
    names = [n for _, n in secs]
    if len(set(names) - {"body"}) < 2:
        return []
    groups: dict = {}
    for s in sents:
        groups.setdefault(section_at(s.start, secs), []).append(s)
    out = []
    order = []
    for _, n in secs:
        if n not in order:
            order.append(n)
    for name in order:
        ss = groups.get(name)
        if not ss:
            continue
        txt = " ".join(s.text for s in ss)
        ws = words(txt)
        lens = [len(words(s.text)) for s in ss]
        past, present = len(PAST_RE.findall(txt)), len(PRESENT_RE.findall(txt))
        st = stance(txt, field)
        row = {"section": name, "sentences": len(ss), "words": len(ws),
               "mean_sentence": round(statistics.mean(lens), 1) if lens else 0,
               "passive_share": round(sum(1 for s in ss if PASSIVE_RE.search(s.text)) / len(ss), 2),
               "hedges_per_1000": st["hedges"]["per_1000"], "boosters_per_1000": st["boosters"]["per_1000"],
               "tense": "past" if past > present * 1.5 else "present" if present > past * 1.5 else "mixed"}
        if name in ("methods", "results") and row["tense"] == "present" and len(ss) >= 3:
            row["note"] = f"{name} are usually reported in the past tense"
        out.append(row)
    return out


def analyse(masked_text: str, field: str = "academic") -> dict:
    """All metrics for already-masked text."""
    sents = sentences(masked_text)
    ws = [w.lower() for w in words(masked_text)]
    return {
        "rhythm": rhythm(sents),
        "openers": openers(sents),
        "repetition": repetition(masked_text),
        "paragraphs": paragraph_shape(masked_text),
        "readability": readability(masked_text, sents),
        "generic_phrasing": generic_phrasing(masked_text, sents),
        "transitions": transitions(sents),
        "lists_of_three": triads(masked_text),
        "stance": stance(masked_text, field),
        "voice": voice_and_style(sents),
        "acronyms": acronyms(masked_text),
        "lexical_diversity": {"mtld": mtld(ws), "note": "MTLD; published academic prose is usually 60-110. Low values mean the same words recur."},
        "hardest_sentences": hardest(sents),
        "sections": by_section(masked_text, sents, field),
        "field": field,
        "note": "Writing characteristics only. Nothing here estimates whether a text was written by AI.",
    }


def _spelling_variety(text: str) -> str:
    """Return 'uk', 'us', 'mixed' or 'unknown' using consistency.SPELLING."""
    from .consistency import SPELLING
    low = text.lower()
    uk = sum(1 for u, _ in SPELLING if re.search(rf"\b{re.escape(u)}(?:s|d|ed|ing)?\b", low))
    us = sum(1 for _, a in SPELLING if re.search(rf"\b{re.escape(a)}(?:s|d|ed|ing)?\b", low))
    if uk > 0 and us == 0:
        return "uk"
    if us > 0 and uk == 0:
        return "us"
    if uk > 0 and us > 0:
        return "mixed"
    return "unknown"


def _content_words(text: str) -> set[str]:
    stop = set(rules()["stopwords"])
    return {w.lower().strip("'’-") for w in words(text) if len(w.strip("'’-")) > 3 and w.lower().strip("'’-") not in stop}


def content_retention(original: str, revised: str) -> dict:
    """Diagnostic share of unique original content words (>3 chars, non-stopword) retained in revised."""
    orig_set = _content_words(original)
    if not orig_set:
        return {"retention": None, "kept": 0, "total": 0,
                "note": "No content words (>3 chars, non-stopword) in original; retention not computed."}
    kept = len(orig_set & _content_words(revised))
    return {"retention": round(kept / len(orig_set), 3), "kept": kept, "total": len(orig_set),
            "note": "Diagnostic only; compares original vs revised content vocabulary, never an unrelated voice sample."}


def _punct_counts(text: str) -> dict[str, int]:
    # Count matched parenthetical pairs rather than raw '(' or ')' so unmatched parens don't skew rates.
    return {
        ";": text.count(";"),
        ":": text.count(":"),
        "—": text.count("—"),
        "()": len(re.findall(r"\([^()\n]+\)", text)),
    }


def voice_drift(reference: str, revised: str, original: str | None = None) -> dict:
    """Diagnostic stylistic comparison of revised against reference (author sample or original).

    No blended voice score is computed. Samples or revisions under 150 words set reliable=False
    and never produce formal drift flags.
    """
    ref_s, rev_s = sentences(reference), sentences(revised)
    ref_w, rev_w = words(reference), words(revised)
    n_ref, n_rev = len(ref_w), len(rev_w)
    reliable = n_ref >= 150 and n_rev >= 150

    rh_ref, rh_rev = rhythm(ref_s), rhythm(rev_s)
    m_before, m_after = rh_ref.get("mean_words"), rh_rev.get("mean_words")
    rel_delta = round((m_after - m_before) / m_before, 3) if (m_before and m_after is not None) else None
    cv_before, cv_after = rh_ref.get("variation"), rh_rev.get("variation")

    sp_before, sp_after = _spelling_variety(reference), _spelling_variety(revised)
    sp_shifted = sp_before in ("uk", "us") and sp_after in ("uk", "us") and sp_before != sp_after

    p_ref, p_rev = _punct_counts(reference), _punct_counts(revised)
    p_rates_ref = {k: round(v * 1000 / max(n_ref, 1), 1) for k, v in p_ref.items()}
    p_rates_rev = {k: round(v * 1000 / max(n_rev, 1), 1) for k, v in p_rev.items()}

    tr_ref, tr_rev = transitions(ref_s), transitions(rev_s)
    st_ref, st_rev = stance(reference), stance(revised)
    h_before, h_after = st_ref["hedges"]["per_1000"], st_rev["hedges"]["per_1000"]

    flags: list[str] = []
    if reliable:
        if rel_delta is not None and len(ref_s) >= 5 and len(rev_s) >= 5 and abs(rel_delta) > 0.30:
            flags.append(f"mean sentence length shifted {rel_delta:+.0%} (beyond ±30%)")
        if cv_before is not None and cv_after is not None and len(ref_s) >= 5 and len(rev_s) >= 5:
            if cv_before >= 0.35 and cv_after < 0.25:
                flags.append(f"rhythm flattened (CV {cv_before:.2f} → {cv_after:.2f})")
        if sp_shifted:
            flags.append(f"spelling variety shifted from {sp_before} to {sp_after}")
        for k in (";", ":", "—", "()"):
            rb, ra = p_rates_ref[k], p_rates_rev[k]
            if rb >= 3.0 and p_ref[k] >= 2 and ra <= rb * 0.25:
                flags.append(f"punctuation '{k}' dropped sharply ({rb} → {ra} per 1000 words)")
            elif rb == 0.0 and ra >= 4.0 and p_rev[k] >= 2:
                flags.append(f"punctuation '{k}' introduced ({rb} → {ra} per 1000 words)")
        if len(ref_s) >= 5 and len(rev_s) >= 5 and abs(tr_rev["share"] - tr_ref["share"]) >= 0.15:
            flags.append(f"connector-start share shifted ({tr_ref['share']:.0%} → {tr_rev['share']:.0%})")
        if h_before >= 5.0 and (h_after < h_before * 0.5 or h_after > h_before * 2.0):
            flags.append(f"hedging rate shifted ({h_before} → {h_after} per 1000 words)")

    note = "Diagnostic heuristics only — they cannot prove an author's voice is preserved."
    if not reliable:
        note = "Sample or revision is under 150 words; heuristic voice diagnostics are unreliable and should not be treated as conclusions."

    out = {
        "reference_words": n_ref,
        "revised_words": n_rev,
        "reliable": reliable,
        "mean_sentence_words": {"before": m_before, "after": m_after, "rel_delta": rel_delta},
        "sentence_cv": {"before": cv_before, "after": cv_after},
        "spelling": {"before": sp_before, "after": sp_after, "shifted": sp_shifted},
        "punctuation_per_1000": {"before": p_rates_ref, "after": p_rates_rev},
        "connectors_share": {"before": tr_ref["share"], "after": tr_rev["share"]},
        "hedges_per_1000": {"before": h_before, "after": h_after},
        "flags": flags,
        "note": note,
    }
    if original is not None:
        out["content_retention"] = content_retention(original, revised)
    return out
