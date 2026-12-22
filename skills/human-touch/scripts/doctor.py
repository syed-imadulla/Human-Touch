#!/usr/bin/env python3
"""
human-touch doctor: check that the skill is installed correctly and its tools work.

Usage:
    python3 doctor.py            # check this copy, plus known install folders
    python3 doctor.py --json
    python3 doctor.py --check-update   # also ask GitHub whether a newer release exists (opt-in, online)

Checks: Python version, SKILL.md frontmatter (name matches folder, description length),
required files, file permissions, engine import, a quick self-test of scan / compare / cite,
and which known skill folders already contain human-touch. Read-only: changes nothing.
Offline unless you pass --check-update, which sends one request to the GitHub API (no data from
your documents) and tells you how to update.
"""
from __future__ import annotations

import json
import os
import re
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_DIR = HERE.parent
sys.path.insert(0, str(HERE))

REQUIRED = ["SKILL.md", "references", "scripts/scan.py", "scripts/compare.py", "scripts/cite.py",
            "scripts/evaluate.py", "scripts/report.py", "scripts/track.py",
            "scripts/humantouch/__init__.py", "scripts/humantouch/rules.json"]

KNOWN = {
    "Claude Code (personal)": "~/.claude/skills/human-touch",
    "Antigravity (global)": "~/.gemini/config/skills/human-touch",
    "Antigravity (older builds)": "~/.gemini/antigravity/skills/human-touch",
    "Codex": "~/.agents/skills/human-touch",
    "Codex (legacy)": "~/.codex/skills/human-touch",
    "This project (Claude Code)": "./.claude/skills/human-touch",
    "This project (Antigravity)": "./.agents/skills/human-touch",
}


def run() -> list[dict]:
    res = []

    def add(name, ok, detail, level="FAIL"):
        res.append({"check": name, "result": "OK" if ok else level, "detail": detail})

    v = sys.version_info
    add("python", v >= (3, 8), f"Python {v.major}.{v.minor}.{v.micro}" + ("" if v >= (3, 8) else " (3.8 or newer needed)"))

    md = SKILL_DIR / "SKILL.md"
    cli_only = not md.is_file() and HERE.name == "humantouch_scripts"
    if cli_only:
        add("install", True, "command-line install (pip/pipx): skill files are not needed here")
    elif md.is_file():
        text = md.read_text(encoding="utf8", errors="replace")
        fm = re.match(r"^---\n(.*?)\n---", text, re.S)
        name = re.search(r"^name:\s*(.+)$", fm.group(1), re.M).group(1).strip() if fm else None
        desc_m = re.search(r"^description:\s*(.+)$", fm.group(1), re.M) if fm else None
        desc = desc_m.group(1).strip() if desc_m else ""
        add("frontmatter", bool(fm and name and desc), "name and description present" if fm else "no YAML frontmatter")
        add("folder name", name == SKILL_DIR.name, f"folder '{SKILL_DIR.name}', name '{name}'"
            + ("" if name == SKILL_DIR.name else ": Claude needs these to match"))
        add("description", 0 < len(desc) <= 1024, f"{len(desc)} characters (limit 1024)")
    else:
        add("frontmatter", False, "SKILL.md not found")

    if cli_only:
        missing = [f for f in ("scan.py", "compare.py", "cite.py", "humantouch/rules.json") if not (HERE / f).exists()]
    else:
        missing = [f for f in REQUIRED if not (SKILL_DIR / f).exists()]
    add("files", not missing, "all present" if not missing else "missing: " + ", ".join(missing))

    if os.name != "nt":
        private = []
        for p in SKILL_DIR.rglob("*"):
            if p.is_file() and not (p.stat().st_mode & stat.S_IROTH):
                private.append(str(p.relative_to(SKILL_DIR)))
        add("permissions", not private, "files are world-readable" if not private else
            f"{len(private)} private file(s), e.g. {private[0]}; some uploaders reject these (chmod -R a+rX)", "WARN")

    try:
        from humantouch import __version__
        from humantouch.patterns import rules
        rv = rules().get("version")
        add("engine", rv == __version__, f"humantouch {__version__}, rules {rv}", "WARN")
    except Exception as e:  # noqa: BLE001
        add("engine", False, f"import failed: {type(e).__name__}: {e}")
        return res

    try:
        from humantouch.citations import check
        from humantouch.semantic import compare
        from scan import scan
        s = scan("This paper delves into the landscape — a pivotal, multifaceted realm.", with_metrics=False)
        c = compare("Results suggest X may help (Smith, 2020).", "Results prove X helps.")
        k = check("As shown [1].\n\nReferences\n[1] A. B, \"T,\" J, 2020.")
        ok = s["tells"] >= 2 and c["flags"]["high"] >= 2 and k["style"] == "numeric"
        add("self-test", ok, "scan, compare and cite behave as expected" if ok else
            f"unexpected results: scan {s['tells']}, compare {c['flags']}, cite {k['style']}")
    except Exception as e:  # noqa: BLE001
        add("self-test", False, f"{type(e).__name__}: {e}")

    found = []
    for label, path in KNOWN.items():
        p = Path(os.path.expanduser(path)).resolve()
        if (p / "SKILL.md").is_file():
            ver = ""
            init = p / "scripts" / "humantouch" / "__init__.py"
            if init.is_file():
                m = re.search(r'__version__\s*=\s*"([^"]+)"', init.read_text(encoding="utf8"))
                ver = f" v{m.group(1)}" if m else ""
            found.append(f"{label}: {p}{ver}")
    add("installed in", True, "; ".join(found) if found else
        "no known skill folder has human-touch yet (Claude.ai and ChatGPT uploads are not visible from here)")
    labels = {f.split(":")[0] for f in found}
    dups = [pair for pair in (("Antigravity (global)", "Antigravity (older builds)"), ("Codex", "Codex (legacy)"))
            if set(pair) <= labels]
    add("duplicates", not dups, "none" if not dups else
        "installed twice, so it may be listed twice: " + "; ".join(" and ".join(p) for p in dups)
        + ". Delete the older copy, or re-run install.sh / install.ps1, which removes it", "WARN")
    return res


RELEASES_API = "https://api.github.com/repos/syed-imadulla/Human-Touch/releases/latest"
RELEASES_PAGE = "https://github.com/syed-imadulla/Human-Touch/releases/latest"


def _vtuple(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def check_update(current: str, opener=None, timeout: float = 6.0) -> dict:
    """Compare the installed version with the latest GitHub release. Never raises."""
    import urllib.request
    try:
        req = urllib.request.Request(RELEASES_API, headers={"Accept": "application/vnd.github+json",
                                                            "User-Agent": f"human-touch-doctor/{current}"})
        with (opener or urllib.request.urlopen)(req, timeout=timeout) as r:
            latest = json.loads(r.read().decode("utf8")).get("tag_name", "").lstrip("v")
    except Exception as e:  # noqa: BLE001  offline, blocked, rate-limited
        if hasattr(e, "close"):
            e.close()  # an HTTPError holds a response; close it so Python doesn't warn at exit
        return {"check": "update", "result": "WARN", "detail": f"couldn't reach GitHub ({type(e).__name__}); see {RELEASES_PAGE}"}
    if not latest:
        return {"check": "update", "result": "WARN", "detail": f"no release found; see {RELEASES_PAGE}"}
    if _vtuple(latest) > _vtuple(current):
        return {"check": "update", "result": "WARN", "detail": f"you have {current}; {latest} is available. "
                "Claude Code plugin: /plugin marketplace update, then update human-touch in /plugin. "
                "npx: npx skills update human-touch. Codex plugin: codex plugin marketplace upgrade. Claude app / ChatGPT: download the new zip "
                f"from {RELEASES_PAGE} and upload it again."}
    return {"check": "update", "result": "OK", "detail": f"{current} is the latest release"}


def main(argv: list[str]) -> int:
    res = run()
    if "--check-update" in argv:
        from humantouch import __version__
        res.append(check_update(__version__))
    if "--json" in argv:
        print(json.dumps(res, indent=2))
    else:
        print("\nhuman-touch doctor\n")
        for r in res:
            print(f"  {r['result']:<5} {r['check']:<13} {r['detail']}")
        bad = [r for r in res if r["result"] == "FAIL"]
        print("\n  " + ("All good." if not bad else f"{len(bad)} problem(s) found.") + "\n")
    return 1 if any(r["result"] == "FAIL" for r in res) else 0


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
