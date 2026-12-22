"""Claim-logic checks: edits that keep the words but change who did what, to what, how much,
under which condition and according to whom.

  roles        "Acme paid Orbit" -> "Orbit paid Acme"; "A outperformed B" -> "B outperformed A"
  figures      two figures swap places, within a sentence or between two sentences
  units        "50 ms" -> "50 seconds"; "$2 million" -> "$2 billion"; "5%" -> "5 percentage points"
  limits       "at most 10" -> "at least 10" or "10"; "about 40" -> "40"
  conditions   "if you renew, access continues" -> "access continues"; "if" -> "unless"
  attribution  "according to Smith" -> "studies report"; one named source swapped for another
  scope        "in mice" -> "in patients"; "on this dataset" dropped
  endorsement  a new "users loved it" / "experts agree" style claim

Each check needs matching wording around the change and stays quiet when it can't tell.
Findings are warnings for a human to read, never proof; equivalent rewrites can trigger them.
"""
from __future__ import annotations

import re
from collections import Counter

STOP = set("""a an the this that these those it its is are was were be been being of in on at to for from by with
and or but nor so yet as than then there here which who whom whose what when where why how all any each few more most
other some such no not only own same too very can will just should now we our us they their them he she his her you
your i my me""".split())

_NUM = r"\d+(?:,\d{3})*(?:\.\d+)?"

# ---------- units ----------
UNIT_FAMILIES = {
    "time": {"ms": "ms", "msec": "ms", "millisecond": "ms", "milliseconds": "ms",
             "s": "s", "sec": "s", "secs": "s", "second": "s", "seconds": "s",
             "min": "min", "mins": "min", "minute": "min", "minutes": "min",
             "h": "h", "hr": "h", "hrs": "h", "hour": "h", "hours": "h",
             "day": "day", "days": "day", "week": "week", "weeks": "week",
             "month": "month", "months": "month", "year": "year", "years": "year"},
    "scale": {"thousand": "k", "k": "k", "million": "M", "millions": "M", "m": "M", "mn": "M",
              "billion": "B", "billions": "B", "bn": "B", "b": "B", "trillion": "T", "tn": "T"},
    "mass": {"µg": "ug", "μg": "ug", "ug": "ug", "mcg": "ug", "microgram": "ug", "micrograms": "ug",
             "mg": "mg", "milligram": "mg", "milligrams": "mg", "g": "g", "gram": "g", "grams": "g",
             "kg": "kg", "kilogram": "kg", "kilograms": "kg"},
    "length": {"nm": "nm", "µm": "um", "μm": "um", "um": "um", "mm": "mm", "cm": "cm", "m": "m",
               "km": "km", "metre": "m", "metres": "m", "meter": "m", "meters": "m",
               "millimetre": "mm", "millimetres": "mm", "millimeter": "mm", "millimeters": "mm",
               "kilometre": "km", "kilometres": "km", "kilometer": "km", "kilometers": "km"},
    "volume": {"µl": "ul", "μl": "ul", "ul": "ul", "ml": "ml", "mL": "ml", "l": "l", "L": "l",
               "litre": "l", "litres": "l", "liter": "l", "liters": "l"},
    "data": {"kb": "KB", "mb": "MB", "gb": "GB", "tb": "TB", "pb": "PB"},
    "percent": {"%": "%", "percent": "%", "per cent": "%", "percentage points": "pp", "percentage point": "pp",
                "pp": "pp", "points": "pt", "point": "pt"},
}
_UNIT_WORDS = sorted({u for fam in UNIT_FAMILIES.values() for u in fam}, key=len, reverse=True)
_UNIT_RE = re.compile(r"(?<![\w.])(\$|€|£|₹)?(" + _NUM + r")\s?(" + "|".join(re.escape(u) for u in _UNIT_WORDS) + r")(?![\w])")


def _unit_key(unit: str) -> tuple[str, str] | None:
    for fam, m in UNIT_FAMILIES.items():
        if unit in m:
            return fam, m[unit]
        if unit.lower() in m and fam not in ("length", "volume", "scale"):
            return fam, m[unit.lower()]
    lo = unit.lower()
    for fam in ("scale", "length", "volume"):
        if lo in UNIT_FAMILIES[fam] and not (fam == "scale" and unit == "m"):
            return fam, UNIT_FAMILIES[fam][lo]
    return None


def _units(text: str) -> dict:
    out: dict = {}
    for m in _UNIT_RE.finditer(text):
        k = _unit_key(m.group(3))
        if k:
            out.setdefault(m.group(2).replace(",", ""), []).append((k, m.group(0).strip()))
    return out


def unit_changes(o: str, r: str) -> list[str]:
    uo, ur = _units(o), _units(r)
    found = []
    for num, items in uo.items():
        if num not in ur:
            continue
        for (fam, canon), shown in items:
            same_fam = [(c, s) for (f, c), s in ur[num] if f == fam or {f, fam} <= {"percent"}]
            if same_fam and all(c != canon for c, s in same_fam):
                found.append(f"{shown} -> {same_fam[0][1]}")
    return found


# ---------- limits and approximations ----------
BOUNDS = [
    ("upper", r"at most|no more than|not more than|up to|a maximum of|maximum of|max\.?|≤|=<|<=|no greater than"),
    ("upper-strict", r"less than|fewer than|under|below|lower than|<"),
    ("lower", r"at least|no fewer than|no less than|not less than|a minimum of|minimum of|min\.?|≥|>=|=>"),
    ("lower-strict", r"more than|greater than|over|above|exceeding|higher than|>"),
    ("approx", r"about|approximately|around|roughly|nearly|almost|circa|ca\.|~|≈|some|close to|an estimated"),
]
_BOUND_RE = re.compile(r"(?i)(?<![\w])(" + "|".join(f"(?P<b{i}>{p})" for i, (_, p) in enumerate(BOUNDS)) + r")\s*\$?(" + _NUM + r")")
_BARE_NUM = re.compile(r"(?<![\w.,])(" + _NUM + r")(?![\d])")
NAMES = {"upper": "at most", "upper-strict": "less than", "lower": "at least", "lower-strict": "more than", "approx": "about"}


def _bounds(text: str) -> dict:
    out: dict = {}
    for m in _BOUND_RE.finditer(text):
        kind = next(BOUNDS[i][0] for i in range(len(BOUNDS)) if m.group(f"b{i}"))
        out.setdefault(m.group(len(BOUNDS) + 2).replace(",", ""), set()).add(kind)
    return out


def limit_changes(o: str, r: str) -> list[tuple[str, str]]:
    """[(severity, detail)] for numbers present in both whose bound changed."""
    bo, br = _bounds(o), _bounds(r)
    nums_r = {m.group(1).replace(",", "") for m in _BARE_NUM.finditer(r)}
    out = []
    for num, kinds in bo.items():
        if num not in nums_r:
            continue  # number changed or dropped: the numbers check reports it
        after = br.get(num, set())
        for k in kinds:
            if k in after:
                continue
            if k == "approx":
                if not after:
                    out.append(("medium", f"approximation dropped: 'about {num}' became '{num}'"))
                continue
            nk = sorted(after - {"approx"})
            if nk:
                out.append(("high", f"bound changed: '{NAMES[k]} {num}' became '{NAMES[nk[0]]} {num}'"))
            else:
                out.append(("high", f"bound dropped: '{NAMES[k]} {num}' became '{num}'"))
    for num, kinds in br.items():
        if num in bo or num not in {m.group(1).replace(',', '') for m in _BARE_NUM.finditer(o)}:
            continue
        hard = sorted(kinds - {"approx"})
        if hard:
            out.append(("high", f"bound added: '{num}' became '{NAMES[hard[0]]} {num}'"))
    return out


# ---------- conditions ----------
_EMBEDDED_IF = r"(?:wonder(?:ing|ed)?|ask(?:ing|ed)?|see|check(?:ing|ed)?|know|tell|test(?:ing|ed)?|determine[sd]?|examine[sd]?|unsure|unclear|doubt)\s+"
_COND = {"if": r"(?<!only )\bif\b(?!\s+not\b)", "only if": r"\bonly if\b", "unless": r"\bunless\b",
         "provided that": r"\bprovided(?: that)?\b", "as long as": r"\bas long as\b",
         "whether": r"\bwhether\b", "when": r"\bwhen(?:ever)?\b", "assuming": r"\bassuming\b",
         "except": r"\bexcept\b"}


def _conds(text: str) -> Counter:
    t = re.sub(_EMBEDDED_IF + r"if\b", " whether", text.lower())  # "wondering if" asks; it sets no condition
    c = Counter()
    for k, p in _COND.items():
        c[k] = len(re.findall(p, t))
    return +c


def condition_changes(o: str, r: str) -> list[tuple[str, str]]:
    co, cr = _conds(o), _conds(r)
    out = []
    pos = lambda c: sum(c[k] for k in ("if", "only if", "provided that", "as long as", "assuming", "whether", "when"))
    if co["unless"] != cr["unless"] and (pos(co) != pos(cr)):
        a = "unless" if co["unless"] > cr["unless"] else "if"
        b = "if" if a == "unless" else "unless"
        out.append(("high", f"condition reversed: '{a}' became '{b}'"))
    elif co["only if"] > cr["only if"] and cr["if"] > co["if"]:
        out.append(("medium", "condition weakened: 'only if' became 'if'"))
    else:
        strict = ("if", "only if", "unless", "provided that", "as long as", "assuming", "except")
        lost = [k for k in strict if co[k] > cr[k]]
        if lost and sum(co[k] for k in strict) > sum(cr[k] for k in strict) and not (cr["when"] > co["when"] or cr["whether"] > co["whether"]):
            out.append(("high", f"condition dropped: '{lost[0]}' no longer present; the claim may now hold unconditionally"))
    return out


# ---------- attribution ----------
_VAGUE = r"(?:studies|research|researchers|experts|scientists|analysts|reports|scholars|many|some|critics|observers|sources)"
_REPORT = (r"(?:report(?:s|ed)?|f(?:ou|i)nds?|found|show(?:s|ed|n)?|argue[sd]?|sa(?:y|ys|id)|note[sd]?|claim(?:s|ed)?|"
           r"suggest(?:s|ed)?|state[sd]?|estimate[sd]?|conclude[sd]?|wr(?:ite|ites|ote)|observe[sd]?|indicate[sd]?)")
_ATTR_NAMED = [
    re.compile(r"\b[Aa]ccording to (?:the )?((?:[A-Z][\w&.'-]*)(?: (?:[A-Z][\w&.'-]*|et al\.?|and|&))*)"),
    re.compile(r"\b((?:[A-Z][\w&'-]+)(?: (?:[A-Z][\w&'-]+|et al\.?))*) (?:\(\d{4}\) )?" + _REPORT + r"\b"),
    re.compile(r"\b(?:as )?(?:reported|noted|stated|estimated|argued) by (?:the )?((?:[A-Z][\w&.'-]*)(?: (?:[A-Z][\w&.'-]*|et al\.?))*)"),
]
_ATTR_VAGUE = re.compile(r"(?i)\b(?:according to (?:many |some |several )?" + _VAGUE + r"|" + _VAGUE + r" (?:have )?" + _REPORT + r"|it is (?:widely |generally )?(?:known|believed|thought|accepted))\b")
_NOT_SOURCE = {"The", "This", "These", "That", "Our", "We", "It", "They", "Results", "Table", "Figure", "Fig", "Section",
               "As", "In", "On", "For", "When", "While", "Although", "However", "Thus", "Therefore", "Because", "Since",
               "After", "Before", "During", "Here", "There", "Data", "Evidence", "Analysis", "Findings", "Previous", "Prior"}


def _sources(text: str) -> set:
    out = set()
    for rx in _ATTR_NAMED:
        for m in rx.finditer(text):
            name = m.group(1).strip()
            first = name.split()[0]
            if first in _NOT_SOURCE or re.fullmatch(_VAGUE, first.lower()):
                continue
            out.add(re.sub(r"\s+et al\.?$", "", name))
    return out


def attribution_changes(o: str, r: str) -> list[str]:
    so, sr = _sources(o), _sources(r)
    vo, vr = bool(_ATTR_VAGUE.search(o)), bool(_ATTR_VAGUE.search(r))
    out = []
    lost = {s for s in so if not any(s in x or x in s for x in sr) and s not in r}
    if lost and (sr - so or vr and not vo):
        new = sorted(sr - so)
        out.append(f"attribution changed: {', '.join(sorted(lost))} -> {', '.join(new) if new else 'an unnamed source'}")
    elif lost and not sr and not vr:
        out.append(f"attribution dropped: the claim no longer says it comes from {', '.join(sorted(lost))}")
    elif vo and not so and sr - so:
        out.append(f"attribution added: a vague source became {', '.join(sorted(sr - so))}; confirm that source says this")
    return out


# ---------- scope and population ----------
_SCOPE = re.compile(
    r"(?i)\b(in vitro|in vivo|in silico|ex vivo|in (?:a |an |the |our |this )?(?:\w+ )?"
    r"(?:mice|mouse|rats?|animals?|zebrafish|cells?|cell lines?|patients?|participants?|volunteers?|adults?|children|"
    r"infants|adolescents|women|men|humans?|people|population|pilot(?: study)?|sample|cohort|subgroup|trial)"
    r"|on (?:this|our|the|a single|one) (?:\w+ )?(?:dataset|benchmark|corpus|sample|cohort|task)"
    r"|in (?:this|our) (?:study|sample|setting|context|experiment|dataset))\b")
_BROAD = re.compile(r"(?i)\b(?:humans?|people|patients|everyone|all users|the general population|in general|in practice|clinically|universally)\b")


def _scope_key(phrase: str) -> str:
    w = phrase.lower().split()[-1]
    return {"mouse": "mice", "children": "child", "people": "people", "men": "man", "women": "woman"}.get(w, w.rstrip("s"))


def scope_changes(o: str, r: str) -> list[str]:
    """A scope counts as kept when its key noun (mice, adolescents, dataset, study) is still in the
    sentence, whatever the preposition: 'in adolescents' -> 'among adolescents' is fine."""
    so = {m.group(0).lower() for m in _SCOPE.finditer(o)}
    sr = {m.group(0).lower() for m in _SCOPE.finditer(r)}
    r_words = {w.rstrip("s") for w in re.findall(r"[a-z]+", r.lower())} | {"mice"} & set(re.findall(r"[a-z]+", r.lower()))
    lost = sorted(s for s in so if _scope_key(s) not in r_words)
    out = []
    if lost:
        new = sorted(s for s in sr if _scope_key(s) not in {_scope_key(x) for x in so})
        if new:
            out.append(f"scope changed: '{lost[0]}' became '{new[0]}'")
        else:
            out.append(f"scope dropped: '{lost[0]}' no longer limits the claim")
    if not lost and _BROAD.search(r) and not _BROAD.search(o) and so:
        out.append("scope widened: a broad population or setting was added to a claim limited in the original")
    return out


# ---------- roles ----------
_NAME = r"(?:[A-Z][\w'-]*(?: [A-Z0-9][\w'-]*)?)"
_ROLE_RE = re.compile(r"\b(" + _NAME + r")\s+((?:[a-z][\w-]*\s+){0,3}?)(" + _NAME + r")\b")


def _content(words: str) -> set:
    return {w for w in re.findall(r"[a-z][\w-]+", words.lower()) if w not in STOP}


def role_changes(o: str, r: str) -> list[str]:
    out = []
    for m in _ROLE_RE.finditer(o):
        a, mid, b = m.group(1), m.group(2), m.group(3)
        if a == b or a.split()[0] in _NOT_SOURCE or b.split()[0] in _NOT_SOURCE:
            continue
        rel = _content(mid)
        if not rel:
            continue
        for n in _ROLE_RE.finditer(r):
            if n.group(1) == b and n.group(3) == a and rel & _content(n.group(2)):
                out.append(f"roles reversed: '{m.group(0)}' became '{n.group(0)}'")
                break
    than_rx = re.compile(r"\b(" + _NAME + r"),?\s+than\s+(?:(?:in|for|with|on|at|among|by)\s+)?(?:the\s+)?(" + _NAME + r")\b")
    than_o, than_r = than_rx.findall(o), than_rx.findall(r)
    for a, b in than_o:
        if (b, a) in than_r and (a, b) not in than_r and a != b:
            out.append(f"comparison reversed: {a} vs {b} became {b} vs {a}")
    return out


# ---------- figures swapped ----------
def _num_contexts(s: str) -> list[tuple[str, frozenset]]:
    toks = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?%?|[A-Za-z][\w-]*", s)
    out = []
    for i, t in enumerate(toks):
        if t[0].isdigit():
            ctx = frozenset(w.lower() for w in toks[max(0, i - 3):i] if not w[0].isdigit() and w.lower() not in STOP)
            out.append((t.replace(",", ""), ctx))
    return out


def figures_swapped_within(o: str, r: str) -> list[str]:
    co, cr = _num_contexts(o), _num_contexts(r)
    if len(co) < 2 or sorted(n for n, _ in co) != sorted(n for n, _ in cr) or [n for n, _ in co] == [n for n, _ in cr]:
        return []
    out = []
    for n1, c1 in co:
        for n2, c2 in cr:
            if n1 != n2 and c1 and c1 == c2:
                out.append(f"figures swapped: '{n1}' now sits where '{n2}' was ({' '.join(sorted(c1))})")
                break
    return out[:1]


def figures_swapped_across(pairs: list) -> list[tuple[int, str]]:
    """pairs: list of (index, original, revised) for changed sentences with one figure each."""
    single = []
    for idx, o, r in pairs:
        no = [n for n, _ in _num_contexts(o)]
        nr = [n for n, _ in _num_contexts(r)]
        if len(no) == 1 and len(nr) == 1 and no != nr:
            single.append((idx, no[0], nr[0]))
    out = []
    for i in range(len(single)):
        for j in range(i + 1, len(single)):
            a, b = single[i], single[j]
            if a[1] == b[2] and b[1] == a[2]:
                out.append((a[0], f"figures swapped between sentences {a[0]} and {b[0]}: {a[1]} and {b[1]} changed places"))
    return out


# ---------- endorsement ----------
_ENDORSE = re.compile(r"(?i)\b(?:users|customers|clients|readers|reviewers|critics|experts|participants|patients|teams|developers|everyone)\b"
                      r"[^.]{0,30}\b(?:love[ds]?|praised?|welcomed?|agreed?|appreciated?|preferred?|raved|endorsed?|rated it|swear by)\b")


def endorsement_added(o: str, r: str) -> list[str]:
    if _ENDORSE.search(r) and not _ENDORSE.search(o):
        return [f"endorsement added: '{_ENDORSE.search(r).group(0)}' is not in the original"]
    return []


def check(o: str, r: str) -> list[tuple[str, str, str]]:
    """All sentence-level claim checks for one changed pair: [(kind, severity, detail)]."""
    out = []
    out += [("roles", "high", d) for d in role_changes(o, r)]
    out += [("figures", "high", d) for d in figures_swapped_within(o, r)]
    out += [("units", "high", f"unit or scale changed: {d}") for d in unit_changes(o, r)]
    out += [("limits", s, d) for s, d in limit_changes(o, r)]
    out += [("conditions", s, d) for s, d in condition_changes(o, r)]
    out += [("attribution", "high", d) for d in attribution_changes(o, r)]
    out += [("scope", "high", d) for d in scope_changes(o, r)]
    out += [("endorsement", "high", d) for d in endorsement_added(o, r)]
    return out
