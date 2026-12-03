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
from .text import paragraphs, sentences, syllables, words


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


def analyse(masked_text: str) -> dict:
    """All metrics for already-masked text."""
    sents = sentences(masked_text)
    return {
        "rhythm": rhythm(sents),
        "openers": openers(sents),
        "repetition": repetition(masked_text),
        "paragraphs": paragraph_shape(masked_text),
        "readability": readability(masked_text, sents),
        "generic_phrasing": generic_phrasing(masked_text, sents),
        "transitions": transitions(sents),
        "lists_of_three": triads(masked_text),
        "note": "Writing characteristics only. Nothing here estimates whether a text was written by AI.",
    }
