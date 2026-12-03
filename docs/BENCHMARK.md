# Scanner benchmark

How often does `scan.py` flag writing that a person wrote? This page reports what was measured, how, and what it does not show.

## Data

- **Human text:** 1,430 abstracts from the ACL 2020 and NAACL 2021 proceedings (ACL Anthology, CC BY 4.0). They were written before ChatGPT's release in November 2022, so they are very unlikely to contain AI-generated text. A random sample of 300 ships in `tests/bench/human_sample.json`.
- **AI-style text:** 12 abstracts in `tests/bench/ai_style.txt`, written by Claude for this test in a deliberately AI-polished style. They are synthetic, describe no real research, and are labelled as such in the file.

A human abstract with one or more counted patterns is treated as a false positive. That is strict: some of those flags are fair style advice (for example "utilize" → "use") even in human writing.

## Results

Default settings (`field: academic`, em dashes strong).

| Version | Human abstracts flagged | Patterns per 1000 words (human) |
|---|---|---|
| 2.0.0 | 271 / 1,430 (19.0%) | 2.68 |
| **2.1.0** | **155 / 1,430 (10.8%)** | **1.64** |

| 2.1.0 with field | Human abstracts flagged | Patterns per 1000 words |
|---|---|---|
| `academic`, `cs`, `medicine` | 155 (10.8%) | 1.64 |
| `general`, `humanities` (em dashes weak) | 117 (8.2%) | 1.35 |

AI-style set (2.1.0): 12 / 12 flagged, 85 patterns per 1000 words.

Remaining flags on human text, most common first: single tell words that cluster with another pattern (*moreover*, *comprehensive*, *furthermore*, *utilize*, *facilitate*), em dashes (counted in academic writing by policy), and stock phrases.

## What changed between 2.0 and 2.1

- Weak patterns count only when a different pattern is within one sentence in the same paragraph, the same type repeats three or more times in the paragraph, or the paragraph has three or more distinct patterns. 2.0 counted any two weak patterns anywhere in a paragraph.
- Phrases common in human abstracts became weak: *bridge the gap*, *shed light on*, *pave the way*, *plays an important/key role*, en dashes used as dashes, and "-ing" riders with *demonstrating, illustrating, reflecting, marking*.
- Context rules: *significant* near a p-value or test, *robust* near estimator or regression, *landscape* in ecology, and similar, are not reported.
- Field profiles set whether em dashes are strong (academic, science, medicine, engineering, cs, social) or weak (general, humanities).

## What this does not show

- **Not a detector evaluation.** These numbers say how often the scanner suggests style edits on human text. They say nothing about any AI detector, and Human Touch does not estimate whether text was written by AI.
- **The AI-style set is small and circular.** It was written to contain the patterns the scanner looks for, so 100% recall is expected and proves little. Real AI-assisted drafts are more varied.
- **One genre.** Computational-linguistics abstracts. Other fields, and full papers rather than abstracts, will give different numbers.
- **Rules were tuned on this corpus.** The 2.1 retune looked at false positives in these same abstracts, so the 2.1 figure is optimistic. The bundled 300-abstract sample gives 10.3%; a held-out corpus from another field would be a fairer test.

## Reproduce

```bash
python3 tests/bench/run.py                     # bundled sample
python3 tests/bench/run.py my_abstracts.json   # any JSON list of human-written texts
```
