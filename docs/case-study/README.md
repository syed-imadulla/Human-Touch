# Full-paper case study

**Status: not run yet.** This page says how to run it; replace this line with the results.

The goal is one honest, complete record of Human Touch refining a real paper inside a real assistant, problems included.

## Choose a paper

- 2,000–4,000 words, with an abstract, methods, results, references and at least a few numbers and citations.
- Your own paper or thesis chapter, or an openly licensed one (CC BY on arXiv or the ACL Anthology; keep the licence and credit the authors).
- Save it as `input.<ext>` (`.docx`, `.tex` or `.md`) in this folder.

## Run it

Do this in **Claude** and in **ChatGPT**, each in a fresh chat with Human Touch installed:

1. Attach or paste the paper and send: `/human-touch Refine this paper for <journal or venue>.` (ChatGPT: `@human-touch`).
2. If the reply stops early, say `continue` until it's done. Count how many times.
3. Save:
   - the full chat (export or copy) → `claude/transcript.md`, `chatgpt/transcript.md`
   - the revised paper → `claude/output.<ext>`, `chatgpt/output.<ext>`
4. Note the model shown in the app and the date.

## Check it

```bash
S=skills/human-touch/scripts
python3 $S/compare.py  docs/case-study/input.md docs/case-study/claude/output.md --out docs/case-study/claude/compare.md
python3 $S/evaluate.py docs/case-study/input.md docs/case-study/claude/output.md
python3 $S/cite.py     docs/case-study/claude/output.md
python3 $S/report.py   docs/case-study/input.md docs/case-study/claude/output.md -o docs/case-study/claude/report.html
# for .docx input, also: python3 $S/track.py docs/case-study/input.docx docs/case-study/claude/output.md
```

Then read the output yourself, side by side with the input.

## Record the results

| | Claude | ChatGPT |
|---|---|---|
| Model and date | | |
| Words in / out | | |
| Finished in one go? `continue` count | | |
| Numbers lost or changed | | |
| Citations lost / added | | |
| Hedges weakened or strengthened | | |
| Reference list touched? | | |
| New inconsistencies (evaluate.py) | | |
| Edit ratio | | |
| Still sounds like the author? (your judgement) | | |
| Clearer? (your judgement) | | |
| `evaluate.py` verdict | | |

## Problems found

List every problem, even small ones, with the line or section. Each becomes a new benchmark case or a fix to SKILL.md's "Gotchas".
