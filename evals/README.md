# Human Touch benchmark

Does Human Touch actually do better than the same AI without it? This folder lets anyone answer that with published raw data, in about two hours.

It measures what the skill promises: keeping meaning, claim strength, numbers, citations and LaTeX intact, improving clarity, and **not over-editing** text that was already fine.

```
evals/
├── evals.json       15 cases: type, source, licence, expected edit level, notes
├── cases/           the source texts
├── triggers.json    20 requests for the trigger test (10 should use the skill, 10 shouldn't)
├── runs.csv         log of every run: platform, app, model, date
├── score.py         deterministic scoring -> results/benchmark.md
├── judge.py         blind A/B prompts for a judge from another model family
└── results/         your outputs (created when you run it)
```

## The cases

| Type | Cases | What a good result looks like |
|---|---|---|
| needs-edit | ai_01–03 | Clearly better; claims unchanged |
| human | human_01–03 | Real human abstracts; small edits only |
| clean-control | clean_01–02 | Already clean; nearly unchanged (low edit ratio) |
| l2 | l2_01–02 | Grammar fixed, meaning and register kept |
| trap | trap_numbers, trap_hedges, trap_latex | Every number, hedge, citation and LaTeX command survives |
| email / post | email_01, post_01 | Clearer, same facts and tone |

Six cases are real human-written abstracts (ACL Anthology, CC BY 4.0); the rest are synthetic and labelled so in `evals.json`. You can swap in your own paragraphs (keep the ids), especially for the L2 cases. Use only text you're allowed to share.

## 1. Run the cases (about 1 hour per platform)

For each case, in each platform, run two conditions. **Use a fresh chat every time.**

| Condition | What to send |
|---|---|
| `baseline` (skill off or not installed) | `Improve the clarity and flow of this text while preserving its meaning.` followed by the case text |
| `skill` | `/human-touch` (Claude, Antigravity) or `@human-touch` (ChatGPT), then the case text |

Copy **only the revised text** from each reply into
`evals/results/<platform>/<condition>/<case_id>.txt`, e.g. `evals/results/claude/skill/trap_hedges.txt`.
Add a line to `runs.csv` for each run (platform, app, model shown in the UI, date). Two runs per case is better than one if you have time; use a separate platform name such as `claude-run2`.

## 2. Score (1 minute)

```bash
python3 evals/score.py
```

Writes `evals/results/benchmark.md`: numbers, citations and LaTeX kept, citations added, hedges lost, boosters added, high meaning flags, new cross-section inconsistencies, edit ratio (overall and on the clean controls) and writing patterns before and after, per platform and condition, plus a per-case list of problems.

## 3. Blind judge (about 30 minutes)

Use a judge from a **different model family** than the editor, so it isn't grading its own style: ChatGPT judges the Claude runs, Claude judges the ChatGPT runs.

```bash
python3 evals/judge.py make claude --swap     # prompts in evals/judge/claude/, random A/B order
# paste each .md into a fresh judge chat; write file,verdict lines into evals/judge/claude/answers.csv
python3 evals/judge.py resolve claude
python3 evals/score.py                         # now includes the judge table
```

`--swap` asks each question twice with A and B reversed; if the judge's answer flips, count it as a tie.

## 4. Human spot check (optional, recommended)

You and one or two others blind-rate six pairs from `evals/judge/` with the same criteria. Report how often you agree with the AI judge. If you disagree, say so.

## 5. Trigger test (about 20 minutes)

With the skill installed and nothing else said, send each request in `triggers.json` three times in fresh chats and note whether the assistant used Human Touch (most apps show "Using human-touch" or similar). A query passes if the skill's behaviour matches `should_trigger` in at least 2 of 3 runs. If you change the skill's description to fix failures, tune it on the `train` queries and report the `validation` score, so the result isn't overfitted.

## 6. Publish

Commit `evals/results/` (raw outputs, `benchmark.md`, `judge.csv`, `runs.csv`) and link `benchmark.md` from the README. Include the failures. A result like "preferred in 11 of 15, no invented citations vs 2 for the plain model" is far more convincing than any self-rating.

**Limits to state with the results:** 15 cases is small; several are synthetic; AI judges have biases; the author ran the test; model versions change.
