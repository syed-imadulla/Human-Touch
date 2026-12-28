"""Optional online DOI lookup through the Crossref REST API (api.crossref.org).

Off by default. Runs only when the user passes --verify to cite.py. Sends each DOI (and
nothing else from the document) to Crossref. Fails gracefully when offline or blocked:
those DOIs are reported as "unchecked", never as wrong.

A DOI that resolves only shows the work exists. It does not show the work supports the
sentence that cites it.
"""
from __future__ import annotations

import difflib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from . import __version__

API = "https://api.crossref.org/works/"
USER_AGENT = f"human-touch/{__version__} (https://github.com/syed-imadulla/Human-Touch)"


def _get(doi: str, timeout: float, opener=None):
    url = API + urllib.parse.quote(doi, safe="/:;()._-")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    open_ = opener or urllib.request.urlopen
    with open_(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf8"))


def _norm(t: str | None) -> str:
    return re.sub(r"[^a-z0-9 ]", "", (t or "").lower())


def verify(entries: list[dict], timeout: float = 8.0, limit: int = 100, opener=None, pause: float = 0.05) -> dict:
    """entries: parsed references (refs.parse) with a 'doi'. Returns found / not_found / mismatch / unchecked."""
    out = {"checked": 0, "found": [], "not_found": [], "mismatch": [], "unchecked": [],
           "note": "Only DOIs were sent to Crossref. A DOI that resolves shows the work exists, not that it supports the claim."}
    offline = False
    for e in [e for e in entries if e.get("doi")][:limit]:
        doi = e["doi"]
        if offline:
            out["unchecked"].append(doi)
            continue
        try:
            data = _get(doi, timeout, opener)
        except urllib.error.HTTPError as err:
            code = err.code
            err.close()
            if code == 404:
                out["checked"] += 1
                out["not_found"].append(doi)
            else:
                out["unchecked"].append(f"{doi} (HTTP {code})")
            continue
        except (urllib.error.URLError, OSError, ValueError, TimeoutError) as err:
            offline = True  # stop trying once the network is unavailable
            out["unchecked"].append(f"{doi} ({type(err).__name__})")
            continue
        out["checked"] += 1
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        parts = (msg.get("issued") or {}).get("date-parts") or [[None]]
        year = str(parts[0][0]) if parts and parts[0] and parts[0][0] else None
        problems = []
        if e.get("title") and title:
            sim = difflib.SequenceMatcher(None, _norm(e["title"]), _norm(title)).ratio()
            if sim < 0.6:
                problems.append(f"title differs (Crossref: “{title[:90]}”)")
        if e.get("year") and year and abs(int(e["year"]) - int(year)) > 1:
            problems.append(f"year {e['year']} vs Crossref {year}")
        if problems:
            out["mismatch"].append(f"{doi}: " + "; ".join(problems))
        else:
            out["found"].append(doi)
        if pause:
            time.sleep(pause)
    return out
