# Human Touch 2.0 audit (December 2026)

A review of v1.3.0, the problems found, and what 2.0 changed. Every problem below was reproduced before it was fixed, and each fix has a test in `tests/test_engine.py`.

## What v1.3.0 was

A skill folder (`SKILL.md`, 10 reference files) plus one 252-line, standard-library scanner (`scan.py`), a 25-check test script, packaging scripts, two GitHub workflows and a website with a hand-copied JavaScript scanner. All meaning protection lived in the instructions; nothing in code checked it.

## Problems found

| # | Area | Problem | Evidence | Fixed in 2.0 |
|---|---|---|---|---|
| 1 | Packaging | Download zips stored files with private permissions (0600/0700) | `zipfile` attributes of `docs/downloads/*.zip`; ChatGPT users report such zips fail to load | `build.sh` writes 0644/0755 with fixed timestamps; tested |
| 2 | Docs | Claude install path "Settings → Capabilities → Skills" was out of date | Claude help now says Customize → Skills | README, site, INSTALL.md |
| 3 | Docs | "ChatGPT Plugins" zip route advertised without evidence it works | ChatGPT documents Skills upload only | Removed from README and site; zip still built for Claude Code |
| 4 | Scanner | Short texts rated HEAVY from one tell | one "moreover" in 60 words → HEAVY | count-based rating under 150 words |
| 5 | Scanner | Weak-tier rule existed only in SKILL.md | lone "moreover" counted | tiers applied in code; lone weak patterns reported as "left alone" |
| 6 | Scanner | Double counting | "plays a pivotal role" = 2 | overlapping hits counted once |
| 7 | Scanner | Field terms flagged | "agricultural landscape", "robots navigate", "foster care" | `context_words`, reported as checks |
| 8 | Scanner | Sentence splitter broke on abbreviations | "Smith et al. (2021)" split in two | abbreviation-, initial- and decimal-safe splitter |
| 9 | Scanner | LaTeX comments scanned | `% moreover` counted | masked for .tex |
| 10 | Scanner | Appendices after References ignored | appendix prose skipped | scanning resumes at Appendix / Supplementary |
| 11 | Scanner | Word footnotes and endnotes ignored | only `document.xml` read | footnotes and endnotes read (separators skipped) |
| 12 | Website | JS scanner was a drifting copy | no masking, older rules | reads `rules.json` via generated `rules.js`; results match Python on the sample (16 = 16) |
| 13 | Skill | Script paths relative to an unknown working directory | `scripts/scan.py` | `${CLAUDE_SKILL_DIR}` on Claude, skill-folder path elsewhere |
| 14 | Skill | No strategy for long papers | 8,000-word papers overflow one reply | section-by-section workflow |
| 15 | Skill | No sentence-level transparency | bullets only | change table: original, revised, why, meaning check |
| 16 | Engine | No meaning check in code | — | `compare.py` |
| 17 | Engine | No citation check in code | — | `cite.py` |
| 18 | Engine | No writing analysis beyond pattern counts and basic rhythm | — | `metrics.py` |

## What 2.0 adds

- **`humantouch/` engine** (standard library, Python 3.8+): `reader`, `protect`, `text`, `patterns`, `metrics`, `semantic`, `citations`, with all rules in one `rules.json`.
- **`scan.py`** (same command as before): tiered patterns plus writing characteristics: sentence-length variation, repeated openers, repeated words and phrases, paragraph shape, readability, generic openings and closings, connector density.
- **`compare.py`**: aligns original and revised sentences and flags dropped or added numbers and citations, removed hedges, added boosters, flipped negations, strengthened modals, association turned into causation, changed equations/code/links, dropped technical terms, substantial rewrites and edits to the reference list.
- **`cite.py`**: in-text citation ↔ reference matching (numeric, author-year, LaTeX with `\bibitem` or `--bib`), uncited entries, DOI format, style consistency, research claims with no citation.
- **SKILL.md 2.0**: semantic-preservation rules, technical-content protection, tool usage, change table, long-paper workflow, and correct/incorrect edit examples (`references/examples.md`), every one of which `compare.py` is tested to flag.

## Known limits

- `compare.py` uses word lists, patterns and alignment, not understanding. Since 2.4 it also checks claim logic (roles, figures, units, bounds, conditions, attribution, scope), but those checks need matching wording around the change. It cannot prove meaning is preserved; paraphrases that change meaning without changing any checked word can slip through.
- `cite.py` checks format and consistency. Offline it never confirms that a reference exists; with `--verify` it confirms a DOI exists on Crossref, never that the work supports the claim. Reference parsing is heuristic and will misread unusual formats.
- Readability formulas are rough for academic English; they flag unusually dense passages, nothing more.
- The behaviour prompts in `tests/evals.md` require a person to run them in each assistant; their results aren't automated.
- Install routes confirmed by a real user (3 December 2026): `npx skills add syed-imadulla/Human-Touch`, and uploading `human-touch-plugin.zip` in ChatGPT (Plugins → Add → New Plugin). Not yet verified: Antigravity's `agy plugin install` with this repository.
- Installing is confirmed; how well the skill refines a full paper inside each assistant has not been tested yet.
- `track.py` skips paragraphs with fields, equations, images, hyperlinks, footnote references or mixed formatting, and doesn't insert or delete whole paragraphs. Those are listed for the author to edit by hand.
- Tense, passive voice and acronym checks are pattern-based and approximate.

## 2.1 addendum

Faculty review asked for better citations, scanner accuracy, packaging and writing analysis. What changed:

| Area | Change | Evidence |
|---|---|---|
| Accuracy | Rules retuned against 1,430 human-written ACL/NAACL abstracts (2020–21). Weak patterns now count only within one sentence of a different pattern; context rules suppress technical senses (*significant* near a p-value, *landscape* in ecology); field profiles | Human abstracts flagged: 19.0% → 10.8%; counted patterns per 1000 words: 2.68 → 1.64 ([BENCHMARK.md](BENCHMARK.md)) |
| Citations | Reference parsing; "did you mean"; numbering order, gaps and repeats; duplicates; missing BibTeX fields; Zotero/Mendeley/EndNote fields; optional Crossref lookup | `tests/test_v21.py`, fixtures `cites_messy.md`, `cites_order.txt` |
| Word | Field-code JSON no longer leaks into scanned text; tracked-changes output | Opened in LibreOffice: 5 of 5 revisions recognised |
| Writing analysis | Stance against field ranges, passive voice, nominalisations, MTLD, acronyms, per-section tense and stats, hardest sentences | `tests/test_v21.py` |
| Tools | `evaluate.py`, `report.py`, `doctor.py`, `track.py` | `tests/test_v21.py` |
| Packaging | `install.ps1`; `SHA256SUMS`; one version source; CI on Windows/macOS/Linux and Python 3.8–3.13 | Python 3.8 and 3.13 runs pass locally; the CI matrix runs from `.github/workflows/check.yml` |
| Website | Scanner ported to the new tiering and context rules | Same counts as `scan.py` on 312 texts (`TestWebsiteParity`) |


## 2.2–2.4 addendum

| Version | Change | Evidence |
|---|---|---|
| 2.2.1 | Skill examples no longer teach inserted `[notes]`; edit-level limits; LaTeX escaping check | 15-case cross-model benchmark (2.2.0) found the problems; re-run on the current version still pending |
| 2.2.5 | Fiction craft questions from the StoryScope study (questions only, never plot) | `TestStoryChecks` |
| 2.3.0 | Typography folding, contractions, word forms; web-copy patterns; unsourced-number questions; HTML input; `--fail-on` and GitHub Action; cross-family second opinion | Human abstracts flagged 10.3% → 10.7%; `TestV23Detection`, `TestCIGate`, `TestSecondOpinion` |
| 2.4.0 | Claim-logic checks and sentence-level alignment; structure review; hidden characters; `humantouch` command, pre-commit hook; one-command routing | 29 claim cases; 1 flag (correct) on 60 real benchmark edits; 81 tests ([BENCHMARK.md](BENCHMARK.md#claim-logic-checks-v240)) |

Still open: re-run the 15-case benchmark on the current version; a held-out false-positive corpus from medicine and the humanities; Antigravity's `agy plugin install` route remains untested.
