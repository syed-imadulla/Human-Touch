#!/usr/bin/env python3
"""
humantouch: one command for every Human Touch tool.

    humantouch scan paper.docx --field medicine
    humantouch compare original.txt revised.txt
    humantouch evaluate original.txt revised.txt
    humantouch cite paper.docx
    humantouch structure paper.docx
    humantouch second-opinion original.txt revised.txt --writer claude
    humantouch track paper.docx revised.txt
    humantouch report paper.docx -o report.html
    humantouch doctor
    humantouch check README.md docs/*.md --genre general --fail-on heavy   # many files, for CI / pre-commit

Install without cloning: pipx install git+https://github.com/syed-imadulla/Human-Touch
From the repository: python3 skills/human-touch/scripts/cli.py <command> ...
"""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

COMMANDS = {
    "scan": ("scan", "writing patterns and characteristics"),
    "compare": ("compare", "meaning check: original vs revised"),
    "evaluate": ("evaluate", "PASS/FAIL scorecard for an edit"),
    "cite": ("cite", "citation and reference-list checks"),
    "structure": ("structure", "read-only map of a document's organisation"),
    "second-opinion": ("second_opinion", "review prompt for a model from another family"),
    "track": ("track", "Word tracked changes from a revision"),
    "report": ("report", "self-contained HTML report"),
    "doctor": ("doctor", "check the installation"),
}


def _usage() -> str:
    lines = ["usage: humantouch <command> [args]", "", "commands:"]
    lines += [f"  {k:<15} {v[1]}" for k, v in COMMANDS.items()]
    lines += ["  check           scan many files and fail above a threshold (CI, pre-commit)",
              "  version         print the version", "", "Run 'humantouch <command>' without arguments for its help."]
    return "\n".join(lines)


def check(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="humantouch check", description="Scan files; exit 1 if any is above the threshold.")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--genre", choices=["academic", "general", "fiction"])
    ap.add_argument("--field")
    ap.add_argument("--fail-on", choices=["any", "light", "heavy"], default="heavy")
    a = ap.parse_args(argv)
    if not a.files:
        print("humantouch check: no files given", file=sys.stderr)
        return 1
    scan = importlib.import_module("scan")
    status = 0
    for f in a.files:
        args = [f, "--brief", "--fail-on", a.fail_on]
        if a.genre:
            args += ["--genre", a.genre]
        if a.field:
            args += ["--field", a.field]
        if scan.main(args) != 0:
            print(f"humantouch check: {f} is above the '{a.fail_on}' threshold "
                  "(writing patterns, not an AI-detection score)", file=sys.stderr)
            status = 1
    return status


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    from humantouch import __version__, utf8_output
    utf8_output()
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(_usage())
        return 0 if argv else 1
    cmd, rest = argv[0], argv[1:]
    if cmd in ("version", "--version", "-V"):
        print(f"humantouch {__version__}")
        return 0
    if cmd == "check":
        return check(rest)
    if cmd not in COMMANDS:
        print(f"humantouch: unknown command '{cmd}'\n\n{_usage()}", file=sys.stderr)
        return 2
    return importlib.import_module(COMMANDS[cmd][0]).main(rest)


if __name__ == "__main__":
    sys.exit(main())
