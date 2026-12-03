"""Reference-list parsing and checks.

parse(entry)          one reference string -> fields (authors, year, title, venue, volume, pages, doi, style)
bib_entries(text)     BibTeX -> [{key, type, fields}]
bib_missing(entries)  required BibTeX fields that are missing
managed(fields)       Zotero / Mendeley / EndNote citations from Word field codes
duplicates(parsed)    entries that look like the same work (same DOI or near-identical title)
did_you_mean(...)     a near match for an in-text citation that has no reference entry

All of this is heuristic. Reference formats vary a lot; treat the output as things to look at.
"""
from __future__ import annotations

import difflib
import json
import re

DOI_RE = re.compile(r"(?:doi:\s*|https?://(?:dx\.)?doi\.org/)?(10\.\d{4,9}/[^\s,;\"<>]+)", re.I)
YEAR_RE = re.compile(r"\b(1[89]\d{2}|20\d{2})[a-z]?\b")
QUOTED = re.compile(r"[\"“]([^\"”]{8,300})[\"”]")


def _clean_doi(d: str) -> str:
    return d.rstrip(".,;:)]").lower()


def parse(entry: str) -> dict:
    e = re.sub(r"\s+", " ", entry).strip()
    out = {"raw": e[:300], "authors": [], "year": None, "title": None, "venue": None,
           "volume": None, "pages": None, "doi": None, "style": "unknown"}
    lead = re.match(r"^\s*(\[(\d+)\]|(\d+)\.)\s*", e)
    if lead:
        out["number"] = int(lead.group(2) or lead.group(3))
        e = e[lead.end():]
    d = DOI_RE.search(e)
    if d:
        out["doi"] = _clean_doi(d.group(1))
    py = re.search(r"\((1[89]\d{2}|20\d{2})[a-z]?(?:,[^)]*)?\)", e)
    y = py or YEAR_RE.search(e)
    if y:
        out["year"] = y.group(1)
    q = QUOTED.search(e)
    if q:  # IEEE: authors, "Title," venue
        out["title"] = q.group(1).strip().rstrip(",.")
        auth = e[: q.start()]
        rest = e[q.end():]
        out["style"] = "ieee" if lead else "quoted-title"
    elif py:  # APA / Harvard: Authors (2020). Title. Venue
        auth = e[: py.start()]
        rest = e[py.end():].lstrip(". ")
        parts = re.split(r"(?<=[a-z0-9?)])\.\s+", rest, maxsplit=1)
        out["title"] = parts[0].strip() if parts and len(parts[0]) > 5 else None
        rest = parts[1] if len(parts) > 1 else ""
        out["style"] = "apa"
    else:  # Vancouver-like: Surname AB, Surname CD. Title. Venue. 2020;12(3):45-67.
        parts = re.split(r"(?<=[a-z0-9A-Z?)])\.\s+", e)
        auth = parts[0] if parts else ""
        out["title"] = parts[1].strip() if len(parts) > 1 else None
        rest = ". ".join(parts[2:])
        if re.search(r"\b(19|20)\d{2};\s*\d+", e):
            out["style"] = "vancouver"
        elif y:
            out["style"] = "harvard" if re.search(r",\s*(19|20)\d{2}[.,]", e[:200]) else "unknown"
    auth = auth.strip(" ,.")
    apa_names = re.findall(r"([A-Z][A-Za-z'’\-]+(?: [A-Z][A-Za-z'’\-]+)?,\s*(?:[A-Z]\.[\s-]*)*[A-Z]\.?)(?![a-z])", auth)
    if len(apa_names) >= 1 and "," in auth and not re.search(r"\b[A-Z]\. [A-Z][a-z]", auth):
        names = apa_names  # "Smith, J., Lee, K. M., & Wu, H."
    else:
        names = re.split(r"\s*(?:,\s*&\s*|\s&\s|,\s*and\s|\sand\s|;\s*)\s*", auth)
    if out["style"] == "vancouver" or re.fullmatch(r"(?:[A-Z][A-Za-z'’\-]+ [A-Z]{1,3},\s*)+[A-Z][A-Za-z'’\-]+ [A-Z]{1,3}(?:,? et al)?", auth):
        names = re.split(r",\s*", auth)
        out["style"] = "vancouver" if out["style"] == "unknown" else out["style"]
    out["authors"] = [n.strip(" ,.") for n in names if re.search(r"[A-Za-z]{2}", n)][:30]
    if rest:
        vol = re.search(r"\b(\d{1,4})\s*\((\d{1,4})\)", rest) or re.search(r"\bvol\.?\s*(\d+)", rest, re.I)
        if vol:
            out["volume"] = vol.group(1)
        pg = re.search(r"\b(?:pp?\.\s*)?([A-Za-z]?\d+)\s*[-–]\s*([A-Za-z]?\d+)\b", rest)
        if pg and not YEAR_RE.fullmatch(pg.group(1)):
            out["pages"] = f"{pg.group(1)}-{pg.group(2)}"
        v = re.split(r"[,.]\s*(?:\d|vol|pp|pages|no\.|doi|https?)", rest, maxsplit=1, flags=re.I)[0].strip(" ,.")
        out["venue"] = v[:120] or None
    return out


def first_surname(p: dict) -> str | None:
    if not p["authors"]:
        return None
    a = p["authors"][0]
    if "," in a:
        return a.split(",")[0].strip().lower()
    toks = [t for t in re.split(r"\s+", a) if t]
    # "J. Smith" -> last token; "Smith JA" (Vancouver) -> first token
    if len(toks) > 1 and re.fullmatch(r"[A-Z]{1,3}", toks[-1]):
        return toks[0].lower()
    return toks[-1].strip(".").lower() if toks else None


def style_issues(parsed: list[dict]) -> list[str]:
    issues = []
    styles = {p["style"] for p in parsed if p["style"] != "unknown"}
    if len(styles) > 1:
        issues.append("reference entries use different formats: " + ", ".join(sorted(styles)))
    no_year = [p for p in parsed if not p["year"]]
    if no_year and len(no_year) < len(parsed):
        issues.append(f"{len(no_year)} reference(s) with no year, e.g. {no_year[0]['raw'][:60]}…")
    apa = [p for p in parsed if p["style"] == "apa"]
    no_amp = [p for p in apa if len(p["authors"]) >= 2 and "&" not in p["raw"][:250] and " and " in p["raw"][:250]]
    if apa and no_amp:
        issues.append(f"APA joins the last two authors with '&' in the reference list ({len(no_amp)} {'entry uses' if len(no_amp) == 1 else 'entries use'} 'and')")
    with_doi = sum(1 for p in parsed if p["doi"])
    if 0 < with_doi < len(parsed) and len(parsed) >= 5 and with_doi >= len(parsed) * 0.5:
        issues.append(f"{len(parsed) - with_doi} of {len(parsed)} references have no DOI while most do")
    return issues


def _norm_title(t: str | None) -> str:
    return re.sub(r"[^a-z0-9 ]", "", (t or "").lower()).strip()


def duplicates(parsed: list[dict]) -> list[str]:
    out, seen_doi = [], {}
    for i, p in enumerate(parsed):
        if p["doi"]:
            if p["doi"] in seen_doi:
                out.append(f"same DOI {p['doi']} in entries {seen_doi[p['doi']] + 1} and {i + 1}")
            else:
                seen_doi[p["doi"]] = i
    titles = [(i, _norm_title(p["title"])) for i, p in enumerate(parsed) if len(_norm_title(p["title"])) > 20]
    for a in range(len(titles)):
        for b in range(a + 1, len(titles)):
            (i, ta), (j, tb) = titles[a], titles[b]
            if abs(len(ta) - len(tb)) < 15 and difflib.SequenceMatcher(None, ta, tb).ratio() > 0.92:
                if not (parsed[i]["doi"] and parsed[i]["doi"] == parsed[j]["doi"]):
                    out.append(f"entries {i + 1} and {j + 1} have near-identical titles")
    return out[:20]


def numeric_order(first_seen: list[int], listed: list[int]) -> list[str]:
    """For numeric styles (IEEE, Vancouver): numbers should first appear in order 1, 2, 3…"""
    issues = []
    out_of_order = [n for k, n in enumerate(first_seen) if k and n < max(first_seen[:k])]
    expected = list(range(1, len(first_seen) + 1))
    if first_seen and sorted(first_seen) == expected and first_seen != expected:
        issues.append(f"citations are not numbered in order of first appearance (first out-of-order: [{out_of_order[0]}])")
    if listed:
        gaps = sorted(set(range(1, max(listed) + 1)) - set(listed))
        if gaps:
            issues.append("reference numbering skips " + ", ".join(f"[{g}]" for g in gaps[:10]))
        dup = sorted({n for n in listed if listed.count(n) > 1})
        if dup:
            issues.append("reference number used twice: " + ", ".join(f"[{d}]" for d in dup))
    return issues


def did_you_mean(name: str, year: str, parsed: list[dict]) -> str | None:
    best, best_score = None, 0.0
    for p in parsed:
        sn = first_surname(p)
        if not sn:
            continue
        name_sim = difflib.SequenceMatcher(None, name, sn).ratio()
        same_year = p["year"] == year[:4]
        near_year = p["year"] and year[:4].isdigit() and abs(int(p["year"]) - int(year[:4])) <= 2
        if name_sim == 1.0 and near_year and not same_year:
            score = 0.95
        elif same_year and name_sim >= 0.75:
            score = name_sim
        else:
            continue
        if score > best_score:
            best, best_score = p, score
    if not best:
        return None
    label = (best["authors"][0] if best["authors"] else "?") + f" ({best['year']})"
    return f"{name.title()} ({year}) → did you mean {label}?"


# --- BibTeX ---------------------------------------------------------------

REQUIRED = {
    "article": ["author", "title", "journal", "year"],
    "inproceedings": ["author", "title", "booktitle", "year"],
    "conference": ["author", "title", "booktitle", "year"],
    "book": ["title", "publisher", "year"],
    "incollection": ["author", "title", "booktitle", "publisher", "year"],
    "phdthesis": ["author", "title", "school", "year"],
    "mastersthesis": ["author", "title", "school", "year"],
    "techreport": ["author", "title", "institution", "year"],
}


def _bib_fields(body: str) -> dict:
    fields, i = {}, 0
    for m in re.finditer(r"(\w+)\s*=\s*", body):
        if m.start() < i:
            continue
        j = m.end()
        if j < len(body) and body[j] in "{\"":
            close = "}" if body[j] == "{" else "\""
            depth, k = 1, j + 1
            while k < len(body) and depth:
                if close == "}":
                    depth += {"{": 1, "}": -1}.get(body[k], 0)
                elif body[k] == "\"":
                    depth = 0
                k += 1
            val = body[j + 1: k - 1]
        else:
            k = body.find(",", j)
            k = len(body) if k < 0 else k
            val = body[j:k]
        fields[m.group(1).lower()] = re.sub(r"\s+", " ", val).strip()
        i = k
    return fields


def bib_entries(text: str) -> list[dict]:
    out = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        typ = m.group(1).lower()
        if typ in ("comment", "preamble", "string"):
            continue
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[m.end(): i - 1]
        fields = _bib_fields(body)
        out.append({"key": m.group(2), "type": typ, "fields": fields})
    return out


def bib_missing(entries: list[dict]) -> list[str]:
    out = []
    for e in entries:
        need = REQUIRED.get(e["type"], [])
        missing = [f for f in need if not e["fields"].get(f, "").strip(" {}\"")]
        if e["type"] == "book" and not (e["fields"].get("author") or e["fields"].get("editor")):
            missing.insert(0, "author/editor")
        if missing:
            out.append(f"{e['key']} (@{e['type']}): missing {', '.join(missing)}")
    return out[:40]


# --- Reference managers in Word ------------------------------------------

def managed(fields: list[str]) -> dict:
    """Citations inserted by Zotero, Mendeley or EndNote, read from Word field codes."""
    out = {"zotero": 0, "mendeley": 0, "endnote": 0, "bibliography_field": False, "items": []}
    seen = set()
    for f in fields:
        u = f.upper()
        if "ZOTERO_BIBL" in u or "MENDELEY BIBLIOGRAPHY" in u or "EN.REFLIST" in u:
            out["bibliography_field"] = True
            continue
        if "ZOTERO_ITEM" in u:
            out["zotero"] += 1
        elif "MENDELEY" in u or ("CSL_CITATION" in u and "ZOTERO" not in u):
            out["mendeley"] += 1
        elif "EN.CITE" in u:
            out["endnote"] += 1
            continue
        else:
            continue
        j = f.find("{")
        if j < 0:
            continue
        try:
            data, _ = json.JSONDecoder().raw_decode(f[j:])
        except ValueError:
            continue
        for it in data.get("citationItems", []):
            d = it.get("itemData") or {}
            title = d.get("title")
            key = (title or "").lower() or json.dumps(it.get("uris") or it.get("id"))
            if key in seen:
                continue
            seen.add(key)
            auth = d.get("author") or []
            year = None
            parts = (d.get("issued") or {}).get("date-parts") or []
            if parts and parts[0]:
                year = str(parts[0][0])
            out["items"].append({"title": title, "year": year, "doi": (d.get("DOI") or "").lower() or None,
                                 "first_author": (auth[0].get("family") or auth[0].get("literal")) if auth else None,
                                 "type": d.get("type")})
    out["total"] = out["zotero"] + out["mendeley"] + out["endnote"]
    return out
