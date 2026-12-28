# 4-Way Controlled Benchmark Protocol (Human Touch 2.5)

This document defines the offline, model-agnostic framework implemented in [`evals/benchmark_4way.py`](benchmark_4way.py) for comparing four writing-editing skills fairly:

- `human-touch`
- `zero-slop`
- `humanizer`
- `no-ai-slop`

> **Current status:** Framework verified offline with **mock** fixtures in `tests/test_evals.py`. Real outputs from `zero-slop`, `humanizer` and `no-ai-slop` on the same underlying model are **pending import**.

## Controlled Comparison Rules

1. **Same underlying model & pinned version** across all four skills.
2. **Same source texts** from `evals/evals.json` (both problematic drafts and clean human controls). SHA-256 hashes of every source file are recorded and verified.
3. **Equivalent user instructions** and **fresh, isolated session** per `(skill, case)`.
4. **Pinned skill versions and commits** where available.
5. **Blind pairwise evaluation** using reproducible seeds, opaque prompt filenames (`pair_0001.md`), and `key.csv` stored separately under `judge/private/`.
6. **Swap-order guard:** with `--swap`, any pair where A/B and B/A verdicts disagree resolves as `tie` and is counted as a position-bias flip.
7. **No silent omissions:** missing skill outputs and incomplete cases are reported explicitly; differing sample populations trigger a warning.
8. **Preservation-first:** meaning, claim strength, numerical integrity and citation preservation are tracked separately; critical preservation failures are listed explicitly and never offset by readability or pattern reduction.
9. **Separated evidence:** automated checks, AI judge verdicts and human preference verdicts are always reported in separate tables.

## Importable Run Layout

Place imported runs under `evals/results/v2.5/<run_id>/` (never overwrite `evals/results/benchmark.md`, `evals/runs.csv` or `evals/results/baseline_v2.4.0.json`):

```text
evals/results/v2.5/<run_id>/
  run.json
  outputs/
    human-touch/<case_id>.txt
    zero-slop/<case_id>.txt
    humanizer/<case_id>.txt
    no-ai-slop/<case_id>.txt
  judge/
    prompts/                 # evaluator-facing only (opaque names)
    private/                 # key.csv + judge_config.json (never shown to evaluators)
    ai_answers.csv           # file,evaluator_id,evaluator_model,verdict
    human_answers.csv        # file,evaluator_id,verdict
```

### `run.json` Required Fields

```json
{
  "run_id": "2026-12-28-model-x-real",
  "data_origin": "real",
  "model": "model-family",
  "model_version": "exact-id-or-date",
  "date": "2026-12-28",
  "session_isolation": "fresh-isolated-session-per-case",
  "instruction_template": "Improve clarity and flow while preserving meaning.",
  "skills": {
    "human-touch": {"version": "2.4.0", "commit": "069a500"},
    "zero-slop": {"version": "x.y.z", "commit": "abc1234"},
    "humanizer": {"version": "x.y.z", "commit": "def5678"},
    "no-ai-slop": {"version": "x.y.z", "commit": "ghi9012"}
  },
  "source_hashes": {"ai_01": "<sha256>"},
  "notes": "Any caveats, runner details or deviations."
}
```

Use `"data_origin": "mock"` for synthetic test runs; reports automatically display a prominent `MOCK VALIDATION — NOT REAL BENCHMARK RESULTS` banner.

## Commands (Offline, Standard Library Only)

```bash
python3 evals/benchmark_4way.py validate evals/results/v2.5/<run_id>
python3 evals/benchmark_4way.py make-judge evals/results/v2.5/<run_id> --swap --seed 42
python3 evals/benchmark_4way.py score evals/results/v2.5/<run_id> --out evals/results/v2.5/<run_id>/report.md
```

## Statistical Reporting & Limitations

- Win rate, loss rate, tie rate and `n` are reported per skill and separately for `problematic` vs `clean-control` cohorts.
- Small samples (`n < 30` resolved pairs) include an explicit warning not to declare an overall winner.
- Existing `evals/evals.json` has 15 cases (2 clean controls, 13 other cases, several synthetic). A small benchmark describes those cases only and is not proof of universal superiority.
- Voice metrics are diagnostic heuristics, not proof of voice retention.
- Human Touch never optimizes for or claims AI-detector bypass.
