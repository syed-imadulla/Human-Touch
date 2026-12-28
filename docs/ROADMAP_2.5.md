# Human Touch 2.5 Roadmap

**Base version:** `2.4.0` (commit `069a500` on `main`)  
**Development branch:** `feat/human-touch-2.5`  
**Core philosophy:** *"Change only what needs changing. Preserve everything that makes the writing belong to its author."*

This roadmap guides the incremental improvement of Human Touch into a more reliable, preservation-first writing editor. It does not optimize for bypassing AI detectors and does not require Claude tokens or paid APIs for development or test execution.

---

## Architecture Summary (v2.4.0)

- **Entry points & distribution:** `skills/human-touch/SKILL.md` (196 lines, 11 reference guides), `scripts/cli.py` (`humantouch`), `action.yml`, `.pre-commit-hooks.yaml`, `plugin.json`, `.claude-plugin/`, `.codex-plugin/`, and `docs/assets/app.js` + `rules.js`.
- **CLI wrappers (`skills/human-touch/scripts/`):** `scan.py`, `compare.py`, `evaluate.py`, `cite.py`, `structure.py`, `second_opinion.py`, `track.py`, `report.py`, `cli.py`, `doctor.py`.
- **Core engine (`skills/human-touch/scripts/humantouch/`, stdlib only, Python 3.8+):** `reader.py`, `protect.py`, `text.py`, `config.py`, `patterns.py`, `metrics.py`, `consistency.py`, `story.py`, `semantic.py`, `claims.py`, `citations.py`, `refs.py`, `verify.py`, and single-source `rules.json` (v2.4.0).
- **Tests & eval:** `tests/test_scan.py`, `tests/test_engine.py` (41 tests), `tests/test_v21.py` (81 tests), `tests/parity.js` (website parity via Node), `tests/bench/run.py` (300 ACL/NAACL abstracts + 12 synthetic AI-style abstracts), and `evals/` (15-case benchmark).

---

## Preserved Baseline (v2.4.0, commit `069a500`)

Full machine-readable snapshot: [`evals/results/baseline_v2.4.0.json`](../evals/results/baseline_v2.4.0.json).  
Original benchmark report preserved untouched: [`evals/results/benchmark.md`](../evals/results/benchmark.md).

- **Tests:** `test_scan.py` PASS (34 checks + 41 engine + 81 v21 = 122 unit tests OK).
- **Website parity:** `tests/test_v21.py::TestWebsiteParity.test_site_and_python_agree` (`tests/parity.js`, Node `v24.22.1`) PASS (0.265s).
- **Doctor:** PASS with 1 warning (8 private `0600` files: `SKILL.md`, `cli.py`, `claims.py`, `second_opinion.py`, `structure.py`, plus 3 `.pyc` files).
- **Warnings:** 1 `ResourceWarning` in `test_v21.py` (unclosed `HTTPError 404` in `humantouch/verify.py:48`).
- **DOCX round-trip:** LibreOffice `26.2.7.3` is installed; round-trip verification is pending Phase 5.
- **Scanner benchmark (`tests/bench/run.py`):**
  - `human_sample.json` (300 ACL/NAACL abstracts): `32/300` flagged (`10.7%`), `1.54` patterns/1000 words. *(Rules were tuned on this corpus; rate is optimistic.)*
  - `ai_style.txt` (12 synthetic abstracts): `12/12` flagged (`100.0%`), `87.56` patterns/1000 words. *(Synthetic; not proof of real-world detection accuracy.)*
- **15-case evaluation (`evals/score.py --json`, v2.4.0 rescore of stored v2.2.0 outputs):**
  - `chatgpt/baseline`: 86% numbers, 7 hedges lost, 8 boosters added, 0 notes, 22 high flags (was 23 on v2.2.1), 79% edit ratio, patterns 31→17.
  - `chatgpt/skill`: 100% numbers, 5 hedges lost, 0 boosters added, 0 notes, 8 high flags (was 7), 58% edit ratio, patterns 31→6.
  - `claude/baseline`: 99% numbers, 8 hedges lost, 0 boosters added, 0 notes, 7 high flags (was 9), 56% edit ratio, patterns 31→1.
  - `claude/skill`: 100% numbers, 4 hedges lost, 0 boosters added, 18 notes, 7 high flags (was 8), 43% edit ratio, patterns 31→5.

---

## Six-Phase Implementation Plan

### Phase 0: Repository Audit and Baseline ✅ Complete
- **Current problem:** Need a verified baseline, architecture map, and defect inventory before changing any code.
- **Proposed solution:** Complete read-only audit, run all tests (`test_scan.py`, `test_engine.py`, `test_v21.py`, `TestWebsiteParity` / `parity.js`), `doctor.py`, and `tests/bench/run.py`; record baseline snapshot in `evals/results/baseline_v2.4.0.json` and roadmap in `docs/ROADMAP_2.5.md` on `feat/human-touch-2.5`.
- **Files affected:** `docs/ROADMAP_2.5.md`, `evals/results/baseline_v2.4.0.json`.
- **Dependencies:** None.
- **Acceptance criteria:** Architecture map documented, baseline recorded without overwriting `benchmark.md`, branch created from `069a500`, `.agents/skills/` and `skills-lock.json` untouched.
- **Tests required:** Existing test suite + `parity.js` parity check verified.
- **Risks:** None; no existing source files modified.

### Phase 1: Controlled 4-Way Benchmark Framework (Human Touch, Zero Slop, Humanizer, No AI Slop) ✅ Complete (harness & mock validation)
- **Current problem:** `evals/` only compares 2 conditions (`skill` vs `baseline`) on v2.2.0 outputs; `evals/score.py` references `evals/results/runs.csv` (actual path `evals/runs.csv`) and counts raw `R["boosters"]` instead of reusing `semantic.boosters()`; no importable 4-way run manifest/format exists; no clean separation between automated checks, AI judging, and human preference; no mock vs real separation.
- **Proposed solution:**
  1. Fix `evals/score.py` (`evals/runs.csv` path, reuse `semantic.boosters()`, add claim-strength breakdown, clean-control unnecessary-edit metric, and diagnostic voice-similarity summary).
  2. Build a model-agnostic, importable 4-way benchmark format and runner (supporting `human-touch`, `zero-slop`, `humanizer`, `no-ai-slop`) with pinned skill versions, pinned model version, run metadata, fresh isolated session instructions, and clear `data_origin` (`real` vs `mock`).
  3. Extend `evals/judge.py` to generate N-way blind pairwise prompts (with `--swap` for position bias) and report automated checks, AI judge verdicts, and human preference verdicts in **separate** tables.
  4. Write `evals/BENCHMARK_2.5.md` documenting methodology, import schema, sample sizes, and explicit limitations (no claim of universal superiority from a small benchmark).
  5. Verify everything offline using mock 4-way fixtures stored separately from real results; never overwrite `evals/results/benchmark.md` or `evals/runs.csv`.
- **Files affected:** `evals/score.py`, `evals/judge.py`, `evals/BENCHMARK_2.5.md`, `tests/test_evals.py` (and optional `evals/benchmark_4way.py` if cleaner than crowding `score.py`).
- **Dependencies:** Phase 0.
- **Acceptance criteria:** All 4 skills supported via importable format with pinned metadata; mock validation runs offline and is clearly labeled `mock`; automated/AI-judge/human tables are separate; no Claude tokens or API keys required; all existing + new tests pass.
- **Tests required:** Unit tests for 4-way import/validation, booster parity with `compare.py`, `--swap` blind judge decoding, mock vs real separation, and non-overwrite guarantee.
- **Risks:** Real outputs from Zero Slop, Humanizer, and No AI Slop are not yet available locally; Phase 1 ships the verified harness + protocol and clearly marks live 4-way results as pending.

### Phase 2: Scanner Accuracy and Contextual Detection ✅ Complete
- **Current problem:** `human_sample.json` 10.7% FP rate is tuned on the same ACL/NAACL corpus (no held-out multi-genre human corpus in repo); `verify.py:48` leaks an unclosed `HTTPError` on 404 (`ResourceWarning`).
- **Proposed solution:**
  1. Add a genuinely held-out, multi-genre human-written fixture (non-CS academic, technical docs, general web copy, clean prose controls) so scanner tuning is not overfitted to ACL/NAACL abstracts.
  2. Audit false-positive triggers (`tell-word`, `em-dash`, `stock-phrase`, `en-dash-as-em`, `not-only`, `vague-attribution`) and refine `context_rules`/`form_exceptions`/tiering only where precision improves across held-out genres without degrading recall.
  3. Sync `docs/assets/rules.js` via `scripts/build.py` and confirm `tests/parity.js` passes.
  4. Close `err` on `HTTPError` in `humantouch/verify.py`.
- **Files affected:** `skills/human-touch/scripts/humantouch/rules.json`, `patterns.py` (only if needed), `verify.py`, `docs/assets/rules.js`, `tests/test_v21.py`, held-out multi-genre benchmark fixture.
- **Dependencies:** Phase 1.
- **Acceptance criteria:** Precision reported separately on ACL/NAACL and held-out multi-genre data; synthetic AI-style results never framed as real-world detection accuracy; `TestWebsiteParity` passes; zero `ResourceWarning`s.
- **Tests required:** Regression tests per adjusted rule, held-out multi-genre benchmark check, `verify.py` 404 cleanup test.
- **Risks:** Over-tuning to a single corpus (mitigated by held-out multi-genre set).

### Phase 3: Semantic Preservation and Claim-Logic Verification ✅ Complete
- **Current problem:** `claims.py` misses lowercase/noun-phrase role reversals (e.g., *"the control outperformed the treatment"*), multi-figure cross-sentence swaps, and negated/variant condition markers (`if not`, `in case`). Phase 1 also discovered a real regex bug in `claims.py`: `_NAME` greedily captures a trailing number (e.g., `"Acme paid Orbit 50 ms"` captures `"Orbit 50"`), causing `role_changes()` to miss the reversal when a figure follows the second actor. No precision/recall numbers on a newly labeled semantic-preservation set.
- **Proposed solution:**
  1. Extend `role_changes()` conservatively for common comparative/active noun-phrase reversals with matching context.
  2. Extend `condition_changes()` for `if not` / `in case` without false alarms on embedded questions.
  3. Add a new labeled precision/recall evaluation set (meaning-changing vs meaning-preserving edits) alongside the existing 29 `TestClaimLogic` cases and 60 real benchmark pairs.
- **Files affected:** `skills/human-touch/scripts/humantouch/claims.py`, `semantic.py` (minimal if needed), `tests/test_v21.py`, new labeled semantic evaluation fixture/test.
- **Dependencies:** Phase 0 (and Phase 1 for reporting).
- **Acceptance criteria:** Precision and recall measured and reported on new labeled examples; all existing 29 cases pass; zero new false alarms on the 60 real benchmark pairs.
- **Tests required:** New positive + quiet cases in `TestClaimLogic`, precision/recall test, regression pass over `evals/results/`.
- **Risks:** False alarms on legitimate paraphrases (mitigated by matching-context guards).

### Phase 4: Voice Preservation and Minimal Editing ✅ Complete
- **Current problem:** `references/voice.md` defines voice-matching guidance, and `compare.py` reports `edit_ratio`, but there is no diagnostic check comparing a revision against an author-supplied writing sample or highlighting unnecessary edits on clean controls.
- **Proposed solution:**
  1. Add a minimal, stdlib-only diagnostic helper comparing sentence length, punctuation profile, connectors, US/UK spelling, and hedging rate against an optional `--voice SAMPLE`.
  2. Explicitly label all voice metrics as **diagnostic heuristics**, never proof of voice retention.
  3. Expose optional `--voice` on `compare.py` / `evaluate.py` with full backward compatibility when omitted.
  4. Update `SKILL.md` concisely only if needed to document `--voice`.
- **Files affected:** `skills/human-touch/scripts/humantouch/metrics.py` (or minimal helper), `compare.py`, `evaluate.py`, `SKILL.md` (if needed), `tests/test_v21.py`.
- **Dependencies:** Phases 2–3.
- **Acceptance criteria:** Backward-compatible default CLI/JSON outputs; `--voice` flags clear synthetic drift and stays quiet on matching style; short samples (<150 words) emit an explicit reliability caveat.
- **Tests required:** Voice diagnostic tests (sentence length, punctuation, spelling, hedging, short-sample warning) and backward-compatibility tests.
- **Risks:** Heuristic noise on short or mixed-genre samples (mitigated by caveats).

### Phase 5: QA, Compatibility and Release Preparation ✅ Complete (release candidate; tag/merge pending approval)
- **Current problem:** 5 source files have `0600` permissions (`doctor.py` WARN); version strings, zips, `rules.js`, and `SHA256SUMS` must stay synchronized for `v2.5.0`; DOCX round-trip check is still pending.
- **Proposed solution:**
  1. Normalize source permissions to `0644` so `doctor.py` reports 0 WARN / 0 FAIL.
  2. Run DOCX tracked-changes round-trip check using LibreOffice `26.2.7.3`.
  3. Bump version in `humantouch/__init__.py` to `2.5.0` and run `python3 scripts/build.py`.
  4. Update `README.md`, `CHANGELOG.md`, `docs/BENCHMARK.md`, and `docs/ROADMAP_2.5.md` with verified numbers, sample sizes, and limitations.
  5. Run full suite (`test_scan.py`, `test_engine.py`, `test_v21.py`, `TestWebsiteParity`, `doctor.py`, `tests/bench/run.py`) and inspect `git diff`.
- **Files affected:** `skills/human-touch/scripts/humantouch/__init__.py`, synced manifests/zips/`rules.js`/`SHA256SUMS`, `CHANGELOG.md`, `README.md`, `docs/BENCHMARK.md`, `docs/ROADMAP_2.5.md`.
- **Dependencies:** Phases 1–4 complete with no critical failures.
- **Acceptance criteria:** All tests pass with 0 warnings, `doctor.py` 0 WARN / 0 FAIL, all manifests match `2.5.0`, DOCX round-trip verified or explicitly noted, `git status` clean (excluding untracked local skills).
- **Tests required:** Full CI-equivalent test suite + packaging/permission check + DOCX round-trip.
- **Risks:** Never claim AI-detector bypass or universal superiority from small benchmarks.
