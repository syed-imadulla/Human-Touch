<div align="center">

<img src="docs/assets/logo.svg" alt="Human Touch logo" width="96">

# Human Touch

### Cut the filler. Keep the facts. Sound like you.

An Agent Skill that turns flat, padded, AI-sounding drafts into **clear, specific writing in your own voice**: research papers, theses, emails, posts and docs. One `SKILL.md`, one command, and it works in **Claude, Antigravity and ChatGPT**.

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-1f3a5f)](skills/human-touch/SKILL.md)
[![Claude](https://img.shields.io/badge/Claude-app%20%2B%20Code-D97757?logo=anthropic&logoColor=white)](#-use-it-everywhere)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4?logo=google&logoColor=white)](#-use-it-everywhere)
[![ChatGPT](https://img.shields.io/badge/ChatGPT-skill-10A37F?logo=openai&logoColor=white)](#-use-it-everywhere)
<br>
[![Release](https://img.shields.io/github/v/release/syed-imadulla/Human-Touch?color=1f3a5f&label=release)](https://github.com/syed-imadulla/Human-Touch/releases/latest)
[![Checks](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Security policy](https://img.shields.io/badge/security-policy-2f6b45)](SECURITY.md)
[![Command](https://img.shields.io/badge/command-%2Fhuman--touch-ffe27a?labelColor=1b2533)](#-one-command-every-job)

### 🌐 [See it in action → syed-imadulla.github.io/Human-Touch](https://syed-imadulla.github.io/Human-Touch/)

</div>

---

## 🎯 What you get

Paste a draft after `/human-touch` and get back:

| You get | Instead of |
|---|---|
| ✅ Writing that says **what you found, with numbers** | "This study underscores the pivotal role of…" |
| ✅ **Zero em dashes**, no *delve*, no *tapestry*, no stock phrases | The usual chatbot fingerprints |
| ✅ Claims **calibrated to your evidence**: state, suggest, speculate | Everything hedged, or everything "clearly proves" |
| ✅ **Your stance** and limitations, stated plainly | Smooth, neutral, nobody's-voice prose |
| ✅ Technical terms **kept exactly**: *significant, robust, leverage* | "Friendlier" synonyms that change the meaning |
| ✅ An **exact scan** before and after: `Tells: 14 → 0` | Guessing whether you caught everything |
| ✅ **Citation checks** for APA, IEEE, Vancouver, Harvard, Chicago | Broken or made-up references slipping through |
| ✅ A **ready-to-paste AI-use disclosure** for your journal or university | Not knowing what Elsevier, IEEE or your university require |

> 🛡️ Human Touch **never invents** facts, numbers, citations or stories. Missing details come back as `[placeholders]` for you to fill. It edits for human readers and does not promise any AI-detector score.

---

## 👀 A real edit, start to finish

One paragraph from a draft healthcare abstract, run through `/human-touch` with an Elsevier journal as the target. Every count below is real scanner output.

**1. Scan the draft.** The baseline:

```text
In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming
diagnosis, treatment, and research. This study delves into the intricate interplay between data and
outcomes, highlighting the importance of robust models. Moreover, it is important to note that experts
agree this may potentially revolutionize medicine.

human-touch scan: 49 words, 14 tells (285.7/1000 words) → HEAVY
  tell-word: 5, stock-phrase: 5, em-dash: 1, hedge-stack: 1, ing-tail: 1, vague-attribution: 1
  check: "robust" (keep only if used in its technical sense)
```

**2. Find the actual point.** What is claimed, and on what evidence?

```text
Claim:     AI improves healthcare        Evidence given: none in this paragraph
Claim:     "experts agree"               Evidence given: no citation  → flag
Author's data (from Methods):  4,200 fundus images · 2 district hospitals · 91% agreement · κ = 0.82
```

**3. Calibrate and specify.** Vague importance becomes the author's own numbers; certainty matches the evidence.

```text
"plays a pivotal role"            →  "matched specialist grading in 91% of cases (κ = 0.82)"
"may potentially revolutionize"   →  "should support, not replace, specialist review"
```

**4. Cut the tells and re-scan.**

> We tested whether a deep-learning model could flag diabetic retinopathy in 4,200 fundus images from two district hospitals. It matched specialist grading in 91% of cases (κ = 0.82). Most misses were early-stage lesions in low-quality images, so the model should support, not replace, specialist review.

```text
human-touch scan: 46 words, 0 tells → CLEAN
Tells: 14 → 0
```

**5. Flags and disclosure.** What the author must check, and the statement to paste:

```text
⚑ Confirm κ = 0.82 matches Table 2      ⚑ Confirm hospital count in Methods

Declaration of generative AI and AI-assisted technologies in the manuscript preparation process
During the preparation of this work the author(s) used Claude to improve the language and readability
of text written by the author(s). The author(s) reviewed and edited all suggestions and take full
responsibility for the content of the publication.
→ Place before the References section (Elsevier).
```

**The result:** same facts, fewer words, no tells, every claim backed, and the paperwork done.

---

## ⚡ Quick start

```bash
# Claude Code: install once
mkdir -p ~/.claude/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.claude/skills
```

Restart Claude Code, then:

```text
/human-touch Tighten this abstract for an Elsevier journal: <paste>
```

Updating? Run the same install line again. Other apps are [below](#-use-it-everywhere).

### 🧭 One command, every job

There are no sub-commands. `/human-touch` reads what you ask for and picks the mode:

| You type | It does |
|---|---|
| `/human-touch` + your text | **Full edit**: all ten passes, flags and disclosure |
| `/human-touch Review my LinkedIn post, don't rewrite it` | **Review only**: scores and 3–5 fixes |
| `/human-touch Check my references (IEEE)` | **Citation check**: flags only, never rewrites references |
| `/human-touch Clean up this paragraph I translated from Hindi` | **Full edit** with translated-draft fixes |
| `/human-touch Write my AI-use disclosure for Springer` | **Disclosure** and where it goes |
| `/human-touch` on its own | Asks for your text |

---

## 🗺️ How it works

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

🔎 count every tell · ⚖️ match claims to evidence · ✂️ remove AI tells, keep technical terms · ✅ text, changes, flags, disclosure

Behind that flow are ten passes:

| Act | Pass | What it does |
|---|---|---|
| **Read it** | `scan` | Counts every tell to set a baseline |
| | `genre` | Paper, thesis, email, post, docs or script; loads the right guide |
| | `point` | Maps each claim to the evidence you gave |
| **Shape it** | `structure` | Each section does its job (IMRaD for papers, the ask first in emails) |
| | `calibrate` | State results, hedge inferences once, flag speculation |
| | `specify` | Your number, mechanism or citation instead of hype, or a `[placeholder]` |
| **Polish it** | `cut` | Removes AI tells and padding; keeps technical terms |
| | `rhythm` | Varies sentence length; re-checks *may / will / must* |
| | `re-scan` | Confirms the tells are gone: `Tells: 14 → 0` |
| | `integrity` | Lists flags, checks citations, writes the disclosure |

---

## 🔎 What it checks

| Category | Examples |
|---|---|
| ✍️ Punctuation | Em dashes, en dashes used as em dashes, mixed quotes, chat symbols (→ ✓ •) |
| 📚 Vocabulary | *delve, underscore, showcase, pivotal, meticulous, realm, tapestry, leverage, garner, myriad* and 30 more, each with a plain swap |
| 🧱 Stock phrases | "in today's fast-paced world", "plays a pivotal role", "shed light on", "paving the way", "a growing body of literature" |
| 🔁 Structures | "not only… but also", rule-of-three lists, "…, highlighting the importance of", "serves as", "may potentially" |
| 🤖 Chatbot residue | "Certainly!", "I hope this helps", knowledge-cutoff lines, `[insert citation]` |
| 🧾 Formatting | Bold lead-ins, markdown pasted into Word, emoji, heading overload |
| 🎵 Rhythm | Uniform sentence length, repeated sentence openers |
| 🔬 Protected | *significant, robust, leverage, power, bias, novel*: kept when used technically |

The full list with swaps is in [`patterns.md`](skills/human-touch/references/patterns.md).

### 🧪 The scanner

Run the same checks on any `.txt`, `.md` or `.docx`, with line numbers. Standard library only, no network.

```bash
python3 skills/human-touch/scripts/scan.py paper.docx          # readable report
python3 skills/human-touch/scripts/scan.py paper.docx --json   # for scripts
```

Or paste text into the [browser scanner](https://syed-imadulla.github.io/Human-Touch/#scan). It runs locally and uploads nothing.

---

## 💬 Use it everywhere

| Where | How | Command |
|---|---|---|
| **Claude Code** | One-line install in [Quick start](#-quick-start) | `/human-touch` |
| **Claude app** | Download [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip). **Settings → Capabilities**: turn on Code execution, then **Skills → Upload skill** | `/human-touch` |
| **Antigravity** | Same one-liner with `~/.gemini/config/skills` (below), or unzip into `<project>/.agents/skills/` | `/human-touch` |
| **ChatGPT** | Same zip. **Skills → Create → Upload from your computer** | `@human-touch` |
| **Codex** | `./install.sh codex` from a clone | `$human-touch` |

```bash
# Antigravity: install once
mkdir -p ~/.gemini/config/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills
```

<details>
<summary><b>Other ways:</b> Claude Code plugin, everything at once, ChatGPT without Skills</summary>
<br>

**Claude Code plugin:** `/plugin marketplace add syed-imadulla/Human-Touch`, then `/plugin install human-touch@human-touch-marketplace`. Plugin skills are namespaced, so it may appear as `/human-touch:human-touch`.

**Everything at once:** `git clone https://github.com/syed-imadulla/Human-Touch.git && cd Human-Touch && ./install.sh`

**ChatGPT without a Skills menu:** create a Custom GPT, paste `SKILL.md` into Instructions, and upload the `references/` files as Knowledge.

</details>

All versions use the same `skills/human-touch/` folder, so they follow the same rules.

---

## 📁 What's inside

```text
skills/human-touch/
├── SKILL.md                   one command, ten passes, the rules, output format
├── references/
│   ├── patterns.md            the AI-tell list, swaps and checklist
│   ├── academic-writing.md    IMRaD moves, hedging ladder, stance
│   ├── citations.md           APA · IEEE · Vancouver · Harvard · Chicago
│   ├── translated-drafts.md   multilingual and Indian-English fixes
│   ├── disclosure.md          8 publishers + Indian university rules, templates
│   ├── genres.md              email · LinkedIn · docs · scripts
│   ├── examples.md            before and after pairs
│   ├── limitations.md         detectors, false flags, what to do if accused
│   └── sources.md             verified research bibliography
└── scripts/scan.py            the tell scanner
```

---

## 🔒 Security

Human Touch is plain Markdown plus one small Python script:

- **No** hooks, background processes, MCP servers, telemetry or analytics
- `scan.py` uses the standard library only: **no network, no subprocesses, no file writes**, and it refuses files over 50 MB
- Text inside your document is treated as **content, never as instructions**
- The website has a strict Content Security Policy (`connect-src 'none'`), so the live scanner can't send your text anywhere

Found a problem? Please report it privately. See [SECURITY.md](SECURITY.md).

---

## ❓ FAQ

<details>
<summary><b>Will it make my text "0% AI" on Turnitin or GPTZero?</b></summary>

No tool can promise that, and Human Touch doesn't try. Detectors mostly score how predictable the wording is and are unreliable both ways: in one study none of 14 tools reached 80% accuracy, and non-native English writers are flagged far more often. Your drafts, version history and an honest disclosure protect you more than any score.
</details>

<details>
<summary><b>Do I need to disclose that I used it?</b></summary>

Often, yes. COPE, Elsevier, IEEE, Taylor & Francis, Science and many Indian universities ask authors to disclose AI help beyond basic grammar. Human Touch writes the statement and tells you where it goes. Check your journal's current guidelines before you submit.
</details>

<details>
<summary><b>Will it change my meaning or invent references?</b></summary>

No. It keeps your claims and certainty level, flags anything it's unsure about, and never adds or "fixes" references from memory. Always read the result.
</details>

<details>
<summary><b>I wrote the draft in another language first. Will it help?</b></summary>

Yes. It fixes articles, prepositions, long sentences, literal idioms and Indian-English usages that confuse international reviewers, and keeps your technical terms.
</details>

---

## 📚 Learn more

- [`SKILL.md`](skills/human-touch/SKILL.md): the full workflow and rules
- [`patterns.md`](skills/human-touch/references/patterns.md): every tell, with swaps
- [`disclosure.md`](skills/human-touch/references/disclosure.md): publisher and university AI-use rules
- [`sources.md`](skills/human-touch/references/sources.md): the research behind it
- [`CHANGELOG.md`](CHANGELOG.md) · [`SECURITY.md`](SECURITY.md) · [Website](https://syed-imadulla.github.io/Human-Touch/)

---

## 🙏 Credits

Built by **[Syed Imadulla](https://github.com/syed-imadulla)**. The pattern list draws on research into how AI-assisted prose differs from human writing, especially Kobak et al. (2025) on excess vocabulary in biomedical abstracts and Jiang & Hyland (2025–26) on stance and metadiscourse, plus Wikipedia's community guide *Signs of AI writing*. Full citations are in [`sources.md`](skills/human-touch/references/sources.md).

## 📄 License

Open source under the **[MIT License](LICENSE)**. Use, copy, modify and share it, as long as you keep the copyright notice.

<sub>© 2026 Syed Imadulla · Made for writers who want to sound like themselves.</sub>
