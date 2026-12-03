<div align="center">

<img src="docs/assets/logo.svg" alt="Human Touch" width="88">

# Human Touch

### Cut the filler. Keep the facts. Sound like you.

An Agent Skill that turns flat, padded, AI-sounding drafts into **clear, specific writing in your own voice**.<br>
Works in **Claude, Antigravity and ChatGPT** with one command: `/human-touch`.

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-1f3a5f)](skills/human-touch/SKILL.md)
[![Claude](https://img.shields.io/badge/Claude-app%20%2B%20Code-D97757?logo=anthropic&logoColor=white)](#-install)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4?logo=google&logoColor=white)](#-install)
[![ChatGPT](https://img.shields.io/badge/ChatGPT-skill-10A37F?logo=openai&logoColor=white)](#-install)
<br>
[![Release](https://img.shields.io/github/v/release/syed-imadulla/Human-Touch?color=1f3a5f&label=release)](https://github.com/syed-imadulla/Human-Touch/releases/latest)
[![Checks](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Website](https://syed-imadulla.github.io/Human-Touch/) · [Download skill](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) · [ChatGPT plugin](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch-plugin.zip) · [Live scanner](https://syed-imadulla.github.io/Human-Touch/#scan) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

</div>

---

## 🎯 What you get

| You get | Instead of |
|---|---|
| ✅ Writing that says **what you found, with numbers** | "This study underscores the pivotal role of…" |
| ✅ **No em dashes**, no *delve*, no *tapestry*, no stock phrases | The usual chatbot fingerprints |
| ✅ Your **claims kept at the same strength**: every *may*, *suggests* and limitation survives | "may improve" quietly becoming "significantly improves" |
| ✅ An **automated meaning check** on every edit: numbers, citations, hedges, negations, equations | Hoping nothing changed |
| ✅ **Every change shown**: original, revised, and why | A rewritten paper you have to re-read line by line |
| ✅ Edits in **your own style** when you share a sample of your writing | One generic "clean" voice for everyone |
| ✅ Technical terms **kept exactly** | "Friendlier" synonyms that change the meaning |
| ✅ A **scan** before and after, plus writing characteristics (rhythm, repetition, readability) | Guessing whether you caught everything |
| ✅ **Citation checks**: missing references, uncited entries, malformed DOIs | Finding the gaps after a reviewer does |
| ✅ A **ready-to-paste AI-use disclosure** | Not knowing what your journal requires |

> 🛡️ Human Touch **never invents** facts, numbers or citations. Missing details come back as `[placeholders]` for you to fill in.

---

## 👀 Before and after

<table>
<tr>
<th width="50%">Before · 14 tells</th>
<th width="50%">After · 0 tells</th>
</tr>
<tr>
<td valign="top">

In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming diagnosis, treatment, and research. This study delves into the intricate interplay between data and outcomes, highlighting the importance of robust models.

</td>
<td valign="top">

We tested whether a deep-learning model could flag diabetic retinopathy in 4,200 fundus images from two district hospitals. It matched specialist grading in 91% of cases (κ = 0.82), so it should support, not replace, specialist review.

</td>
</tr>
</table>

The numbers come from the author's own draft. Human Touch rewrites; it never adds facts.

> [!NOTE]
> Human Touch is for human readers: reviewers, examiners, editors. It does not try to beat AI detectors, and no tool can promise a detector score.

### The five strongest tells

1. **Em dashes everywhere.** "AI is changing healthcare — fast." → a comma, colon or full stop.
2. **Inflated words.** *delve, underscore, pivotal, tapestry, realm* → *examine, show, important*, or the actual detail.
3. **Stock phrases.** "In today's fast-paced world…", "plays a pivotal role", "paving the way" → start with the real subject.
4. **Significance riders.** "…, highlighting the importance of X" → cut it, or make it a sentence with evidence.
5. **Claims with no source.** "Experts agree…", "Studies show…" → name the source and cite it, or cut.

Human Touch checks 40+ patterns in all. Full list: [`patterns.md`](skills/human-touch/references/patterns.md).

---

## ⚡ Install

**Two downloads, same skill inside:**

| File | Use it for |
|---|---|
| [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) | Claude app, Claude Code, Antigravity, Codex, and ChatGPT's **Skills** tab |
| [`human-touch-plugin.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch-plugin.zip) | ChatGPT **Plugins → Add → New Plugin**, for accounts without the Skills option (also works in Codex and Claude Code) |

| Where | Install | Then |
|---|---|---|
| **Claude Code** | One line below, or `/plugin marketplace add syed-imadulla/Human-Touch` then `/plugin install human-touch@human-touch-marketplace` | type `/human-touch` |
| **Claude app** (web, desktop) | Turn on code execution in **Settings → Capabilities**, then **Customize → Skills → + → Create skill → Upload a skill** → [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) (don't unzip it) and switch it on | ask *"use Human Touch on this"*, or type `/human-touch` |
| **ChatGPT** | **Plugins → Add → New Plugin** → [`human-touch-plugin.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch-plugin.zip) (the plugin zip, not `human-touch.zip`). Business/Enterprise/Edu can also use **Plugins → Skills → Create → Upload from your computer** → `human-touch.zip` | type `@human-touch` |
| **Antigravity** (app, IDE, CLI) | One line below | type `/human-touch` (IDE: mention *Human Touch*) |
| **Codex** | One line below | type `$human-touch` |
| **Any other AI** | No install: copy the prompt from the [website](https://syed-imadulla.github.io/Human-Touch/#install) ("Any chat AI" tab) | paste your text |

**macOS / Linux / WSL**

```bash
# Claude Code
mkdir -p ~/.claude/skills && curl -fsSL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && (unzip -oq /tmp/ht.zip -d ~/.claude/skills 2>/dev/null || python3 -m zipfile -e /tmp/ht.zip ~/.claude/skills)

# Antigravity
mkdir -p ~/.gemini/config/skills && curl -fsSL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && (unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills 2>/dev/null || python3 -m zipfile -e /tmp/ht.zip ~/.gemini/config/skills)

# Codex
mkdir -p ~/.agents/skills && curl -fsSL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && (unzip -oq /tmp/ht.zip -d ~/.agents/skills 2>/dev/null || python3 -m zipfile -e /tmp/ht.zip ~/.agents/skills)
```

**Windows (PowerShell)**

```powershell
# Claude Code
$ProgressPreference="SilentlyContinue"; [Net.ServicePointManager]::SecurityProtocol="Tls12"; $z="$env:TEMP\ht.zip"; iwr -UseBasicParsing https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -OutFile $z; Expand-Archive $z "$HOME\.claude\skills" -Force

# Antigravity
$ProgressPreference="SilentlyContinue"; [Net.ServicePointManager]::SecurityProtocol="Tls12"; $z="$env:TEMP\ht.zip"; iwr -UseBasicParsing https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -OutFile $z; Expand-Archive $z "$HOME\.gemini\config\skills" -Force

# Codex
$ProgressPreference="SilentlyContinue"; [Net.ServicePointManager]::SecurityProtocol="Tls12"; $z="$env:TEMP\ht.zip"; iwr -UseBasicParsing https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -OutFile $z; Expand-Archive $z "$HOME\.agents\skills" -Force
```

Restart the app or start a new chat afterwards (Antigravity CLI: `/skills reload`). To update, run the same line again. To check an install, run `python3 ~/.claude/skills/human-touch/scripts/doctor.py` (use your folder). No **Add** button in ChatGPT's Plugins page? Use the "Any chat AI" prompt there. Step-by-step help and troubleshooting: [`docs/INSTALL.md`](docs/INSTALL.md).

---

## 💬 Usage

Paste your text after the command:

```text
/human-touch Tighten this abstract for an Elsevier journal: <paste your text>
```

Or just ask in plain words, and it picks the right job:

| You type | You get |
|---|---|
| `/human-touch` + your text | Draft, second look, final text, what changed, flags |
| `/human-touch Review my post, don't rewrite it` | Scores and suggestions only |
| `/human-touch Check my references (IEEE)` | Citation problems flagged |
| `/human-touch Clean up my draft translated from Hindi` | A full edit with translation fixes |
| `/human-touch Write my AI-use disclosure for Springer` | A disclosure statement and where it goes |
| `/human-touch Just the text, for a form: <paste>` | Only the final text |

### Match your voice

Give it a paragraph or more that you wrote yourself, then the text to edit:

```text
/human-touch Match my style. Sample: <your own writing>  Text to edit: <draft>
```

The edit follows your sentence length, word choice and punctuation. If you use semicolons or "thus" in your own writing, they stay.

### Edit a file

```text
/human-touch Edit chapter2.tex
```

It edits only the prose and saves `chapter2.edited.tex` next to the original. Code, equations, citation keys, links and the reference list are never touched.

---

## 🗺️ How it works

Language models pick the most likely next word, so drafts drift toward the same safe phrases ("plays a pivotal role"), the same rhythm, and claims that are confident but unspecific. Human Touch reverses that: it finds those habits, puts your real evidence back in, and checks the result twice.

```mermaid
flowchart LR
    A["📄 Your draft"] --> B["🔎 Scan"]
    B --> C["⚖️ Calibrate"]
    C --> D{"Fact<br/>missing?"}
    D -->|yes| E["[placeholder]"]
    D -->|no| F["✂️ Cut tells"]
    E --> F
    F --> G{"Tells<br/>left?"}
    G -->|yes| F
    G -->|no| H["✅ Revised text<br/>+ disclosure"]
```

| Step | What happens |
|---|---|
| **Scan** | Counts writing patterns and measures rhythm, repetition and readability |
| **Calibrate** | Matches each claim's certainty to its evidence |
| **Specify** | Swaps vague importance for your numbers, or leaves a placeholder |
| **Cut** | Removes tells and filler, keeps technical terms |
| **Second look** | Re-reads the draft for tells that survived, then fixes them |
| **Meaning check** | Compares original and revision: numbers, citations, hedges, negations, equations, terms |
| **Re-scan** | Checks nothing is left: `Tells: 14 → 0` |
| **Finish** | Shows every change with a reason, lists anything to double-check, writes the disclosure |

It won't over-edit: strong tells are fixed on sight, weak ones (a lone "moreover") only when they cluster, and casual writing is mostly left alone.

---

## 🔎 What it checks

| Category | Examples |
|---|---|
| Punctuation | Em dashes, mixed quotes, chat symbols |
| Words | *delve, underscore, pivotal, meticulous, realm, tapestry* and 50+ more |
| Phrases | "in today's fast-paced world", "plays a pivotal role", "paving the way" |
| Patterns | "not only… but also", "…, highlighting the importance of", uncited "studies show" |
| Chatbot leftovers | "Certainly!", "I hope this helps", `[insert citation]` |
| Kept as-is | *significant, robust, power, bias* when technical; code, equations, citations, links, the reference list |

---

## 🧰 The tools

Small scripts ship inside the skill. The assistant runs them for you; you can also run them yourself. Standard library only, Python 3.8+, offline, and they read `.txt`, `.md`, `.tex` and `.docx`.

| Command | What it tells you |
|---|---|
| `scan.py paper.docx --field medicine` | Writing patterns with line numbers and section, plus writing characteristics: rhythm, openers, repetition, readability, stance (hedges, boosters, self-mention against the field's typical range), passive voice, vocabulary variety, undefined acronyms, tense per section, hardest sentences |
| `compare.py original.docx revised.docx` | A change table (original → revised) with meaning checks on every changed sentence |
| `evaluate.py original.docx revised.docx` | A PASS/FAIL scorecard for the edit: meaning flags, references, citations, patterns, readability, hedging |
| `cite.py paper.docx` | Missing and uncited references with "did you mean" hints, numbering order, duplicates, malformed DOIs, missing BibTeX fields, Zotero/Mendeley fields, claims with no citation. `--verify` looks DOIs up on Crossref (opt-in; sends DOIs only) |
| `track.py paper.docx revised.txt` | `paper.edited.docx` with every edit as a Word tracked change you accept or reject |
| `report.py paper.docx -o report.html` | One self-contained HTML report you can open offline or share |
| `doctor.py` | Checks that the skill is installed correctly |

Put a `.humantouch.json` next to your paper to set your field and silence words you use on purpose: `{"field": "medicine", "allow": ["robust"]}`.

```bash
python3 skills/human-touch/scripts/compare.py original.txt revised.txt
```

```text
| # | Original                                    | Revised                                   | Checks                                               |
| 1 | Results suggest that the proposed method    | The proposed method significantly         | ⚠ hedges: uncertainty removed: may, suggest          |
|   | may improve accuracy.                       | improves accuracy.                        | ⚠ boosters: certainty added: significantly           |
| 3 | We did not test the method on paediatric    | We tested the method on paediatric data.  | ⚠ negations: negation changed                        |
|   | data.                                       |                                           |                                                      |
```

None of these tools estimates whether a text was written by AI. The scanner describes writing characteristics; the meaning check catches common ways an edit changes a claim, but a clean report is not proof that nothing changed. How often the scanner flags real human writing is measured in [`docs/BENCHMARK.md`](docs/BENCHMARK.md). Full list of patterns: [`patterns.md`](skills/human-touch/references/patterns.md) · Browser version: [live scanner](https://syed-imadulla.github.io/Human-Touch/#scan)

---

## ❓ FAQ

<details>
<summary><b>Will it make my text "0% AI" on Turnitin or GPTZero?</b></summary>
<br>
No tool can promise that, and Human Touch doesn't try. Detectors are unreliable in both directions and often flag non-native English writers. Human Touch makes the writing genuinely better; your drafts and an honest disclosure protect you more than any score.
</details>

<details>
<summary><b>Do I need to disclose that I used it?</b></summary>
<br>
Often, yes. Most journals and many universities ask you to disclose AI help beyond basic grammar. Human Touch writes the statement and tells you where it goes.
</details>

<details>
<summary><b>Will it change my meaning or invent references?</b></summary>
<br>
It's built not to: it keeps every hedge, number, citation and limitation, runs an automated meaning check on each edit, and never adds references. Automated checks can't catch everything, so you get a table of every change to accept or reject. Always read the result.
</details>

---

## 📚 Sources

- Kobak et al. (2025), [*Delving into LLM-assisted writing in biomedical publications through excess vocabulary*](https://doi.org/10.1126/sciadv.adt3813), Science Advances
- Jiang & Hyland (2025–26), studies of stance and metadiscourse in ChatGPT vs student writing
- Liang et al. (2023), [*GPT detectors are biased against non-native English writers*](https://www.cell.com/patterns/fulltext/S2666-3899(23)00130-7), Patterns
- Wikipedia, [*Signs of AI writing*](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

Full bibliography: [`sources.md`](skills/human-touch/references/sources.md).

## 🔒 Security

Plain Markdown instructions plus one Python script. No network, no telemetry, no hooks: Human Touch itself never sends your text anywhere. To report a problem, see [SECURITY.md](SECURITY.md).

## 📄 License

Open source under the **[MIT License](LICENSE)**. Use, copy, modify and share it, including in your own projects, as long as you keep the copyright notice.

<sub>© 2026 Syed Imadulla · Made for writers who want to sound like themselves.</sub>
