# Changelog

## 1.1.0 (2026-12-02)
- Added `scripts/scan.py`: an exact scan for AI-writing tells (em dashes, tell words, stock phrases, chatbot residue, hedge stacking, "-ing" tails, markdown, rhythm and triads). Reads .txt, .md and .docx.
- Added `references/citations.md` (APA, IEEE, Vancouver, Harvard, Chicago checks; flag-only).
- Added `references/translated-drafts.md` (multilingual and Indian-English guidance).
- Added a "policies last checked" date to `disclosure.md`.
- Workflow now runs the scan before and after editing and reports the before/after counts.
- Renamed the skill to **human-touch**.
- New README and a GitHub Pages site (`docs/`) with a live in-browser scanner, install tabs and a direct download.
- `scripts/build.sh` builds `human-touch.zip`; `ci/release.yml` publishes it as a GitHub Release on every `v*` tag.
- `tests/test_scan.py` checks skill metadata and scanner behaviour (run by `ci/check.yml`).

## 1.0.0 (2026-12-02)
- First release: SKILL.md plus references for patterns, academic writing, disclosure, genres, examples, limitations and sources.
- Packaging for Claude (skill + plugin), Antigravity and ChatGPT/Codex.
