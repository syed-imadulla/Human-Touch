# Contributing to Human Touch

Thanks for helping. Human Touch improves writing without changing what it claims, so every change is judged on two things: does it make writing clearer, and does it keep meaning safe?

## Ground rules

- **No detector-evasion features.** Nothing that aims to lower AI-detector scores, insert deliberate errors, or disguise authorship.
- **No authorship claims.** Metrics describe writing characteristics. Don't add anything that outputs an "AI probability".
- **Standard library only** for the scripts (Python 3.8+). They must run inside Claude, ChatGPT and Antigravity sandboxes with no installs.
- **Never fabricate.** The skill must not invent facts, results or references, and tests must not claim behaviour that wasn't run.

## Layout

```text
skills/human-touch/          the skill users install (everything shipped lives here)
├── SKILL.md                 instructions the assistant follows
├── references/              loaded on demand by SKILL.md
└── scripts/
    ├── scan.py · compare.py · cite.py      command-line tools
    ├── evaluate.py · report.py · track.py · doctor.py
    ├── structure.py · second_opinion.py
    ├── cli.py                               the `humantouch` command (one entry point for all tools)
    └── humantouch/                          the engine
        ├── rules.json       ALL pattern rules (shared with the website)
        ├── reader.py        txt / md / tex / html / docx input
        ├── protect.py       content never analysed or edited
        ├── text.py          sentence and paragraph splitting
        ├── patterns.py      pattern detection, tiers, de-duplication
        ├── config.py        .humantouch.json settings and field names
        ├── metrics.py       writing characteristics, stance, sections
        ├── semantic.py      original vs revised meaning checks and sentence alignment
        ├── claims.py        claim logic: roles, figures, units, bounds, conditions, attribution, scope
        ├── story.py         fiction craft questions (--genre fiction)
        ├── citations.py     citation and reference checks
        ├── refs.py          reference parsing, BibTeX, Zotero/Mendeley fields
        └── verify.py        optional Crossref lookup (cite.py --verify)
tests/                       test_scan.py (CI entry) + test_engine.py + test_v21.py + fixtures/ + bench/
docs/                        website (GitHub Pages) and INSTALL.md
scripts/build.py             builds the zips, SHA256SUMS and docs/assets/rules.js; copies the version everywhere
pyproject.toml               pip/pipx install of the tools as `humantouch` (version read from __init__.py)
action.yml · .pre-commit-hooks.yaml   GitHub Action and pre-commit hook
```

## Common changes

**Add a writing pattern.** Edit `rules.json` only: `tell_words`, `context_words` (legitimate in some fields, reported as checks), or `phrases` (with `cat`, `tier`: `strong` or `weak`, `fix`, `re`). Regexes must work in both Python and JavaScript: no named groups, no inline flags. Add a test in `tests/test_engine.py`, and mention it in `references/patterns.md` if users should know.

**Add a meaning check.** Claim-logic checks go in `claims.py` (add the function to `claims.check`); word-list checks go in `semantic.check_pair`. For a claim check, add both a case it must flag and a faithful rewrite it must leave alone to `TestClaimLogic.CASES`, then run it on the real edits in `evals/results/` and report any new flags. Otherwise add the logic to `semantic.check_pair`, a word list to `rules.json` if needed, a case to `tests/fixtures/`, and a test. If it should catch a documented mistake, add a row to the table in `references/examples.md`: a test checks that every incorrect example there is flagged.

**Change SKILL.md.** Keep it under 500 lines and the description under 1,024 characters (tests check both). Put long material in `references/` and point to it at the step where it's needed.

## Before you open a pull request

```bash
python3 tests/test_scan.py      # legacy checks + both unittest suites (+ website parity if Node is installed)
python3 tests/bench/run.py      # false positives on human text; report the numbers if you changed a rule
python3 scripts/build.py        # rebuilds the zips, SHA256SUMS and docs/assets/rules.js (bash scripts/build.sh also works)
```

Commit the regenerated `docs/assets/rules.js` with any `rules.json` change so the website stays in sync.

**Release a version.** Change `__version__` in `skills/human-touch/scripts/humantouch/__init__.py` (the only place), add a CHANGELOG entry, run `bash scripts/build.sh`, commit, then `git tag vX.Y.Z && git push origin vX.Y.Z`.

## Reporting problems

Writing-quality issues: open a normal issue with the text (or a short sample) and what you expected. Security issues: see [SECURITY.md](SECURITY.md).
