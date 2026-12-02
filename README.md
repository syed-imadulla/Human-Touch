<div align="center">

<img src="docs/assets/logo.svg" alt="Human Touch logo" width="104">

# Human Touch

### Cut the filler. Keep the facts. Sound like you.

An Agent Skill that turns flat, padded, AI-sounding drafts into **clear, specific writing in your own voice**.<br>
Research papers, theses, emails, posts and docs. One `SKILL.md`, every assistant.

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-1f3a5f)](skills/human-touch/SKILL.md)
[![Claude](https://img.shields.io/badge/Claude-app%20%2B%20Code-D97757?logo=anthropic&logoColor=white)](#claude-code)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4?logo=google&logoColor=white)](#antigravity)
[![ChatGPT](https://img.shields.io/badge/ChatGPT-skill-10A37F?logo=openai&logoColor=white)](#chatgpt)
<br>
[![Release](https://img.shields.io/github/v/release/syed-imadulla/Human-Touch?color=1f3a5f&label=release)](https://github.com/syed-imadulla/Human-Touch/releases/latest)
[![Checks](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2f6b45)](LICENSE)
[![Command](https://img.shields.io/badge/command-%2Fhuman--touch-ffe27a?labelColor=1b2533)](#usage)

### [See it in action → syed-imadulla.github.io/Human-Touch](https://syed-imadulla.github.io/Human-Touch/)

[Download](https://github.com/syed-imadulla/Human-Touch/releases/latest) · [Install](#install) · [Live scanner](https://syed-imadulla.github.io/Human-Touch/#scan) · [Changelog](CHANGELOG.md)

</div>

---

```text
/human-touch Tighten this abstract for an Elsevier journal: <paste your text>
```

One command. Paste your text after it, or attach a file. Human Touch works out whether to edit, review, check references or write a disclosure.

## What you get

| You get | Instead of |
|---|---|
| Writing that says **what you found, with numbers** | "This study underscores the pivotal role of…" |
| **Zero em dashes**, no *delve*, no *tapestry*, no stock phrases | The usual chatbot fingerprints |
| Claims **calibrated to your evidence** | Everything hedged, or everything "clearly proves" |
| **Your stance** and limitations, stated plainly | Smooth, neutral, nobody's-voice prose |
| Technical terms **kept exactly** | "Friendlier" synonyms that change the meaning |
| An **exact scan**, before and after: `Tells: 14 → 0` | Guessing whether you caught everything |
| A **ready-to-paste AI-use disclosure** | Not knowing what your journal requires |

## Contents

- [What you get](#what-you-get)
- [Before and after](#before-and-after)
- [Install](#install)
- [Usage](#usage)
- [How it works](#how-it-works)
- [What it checks](#what-it-checks)
- [The scanner](#the-scanner)
- [Repository layout](#repository-layout)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Before and after

**Before**

> In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming diagnosis, treatment, and research. This study delves into the intricate interplay between data and outcomes, highlighting the importance of robust models. Moreover, it is important to note that experts agree this may potentially revolutionize medicine.

**After**

> We tested whether a deep-learning model could flag diabetic retinopathy in 4,200 fundus images from two district hospitals. It matched specialist grading in 91% of cases (κ = 0.82). Most misses were early-stage lesions in low-quality images, so the model should support, not replace, specialist review.

```text
Tells: 14 → 0
Flags: confirm κ value and hospital count
Disclosure: added (Elsevier format)
```

The numbers in the "after" come from the author. Human Touch never adds facts. When a detail is missing, it leaves a `[placeholder]` for you to fill in.

> [!NOTE]
> Human Touch edits for human readers: reviewers, examiners, editors. It does not try to beat AI detectors, and no tool can promise a detector score.

## Install

| Platform | Command |
|---|---|
| Claude app | Upload the zip in **Settings → Capabilities → Skills** |
| Claude Code | One-line install, then `/human-touch` |
| Antigravity | One-line install, then `/human-touch` |
| ChatGPT | Upload the zip in **Skills → Create**, then `@human-touch` |
| Codex | `./install.sh codex`, then `$human-touch` |

### Claude app

1. Download [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip). Don't unzip it.
2. Open **Settings → Capabilities** and turn on **Code execution and file creation**.
3. Under **Skills**, choose **Upload skill**, select the zip and switch it on.
4. Type `/human-touch` in any chat.

### Claude Code

```bash
mkdir -p ~/.claude/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.claude/skills
```

Restart Claude Code and type `/human-touch`.

<details>
<summary>Install as a plugin instead</summary>

```text
/plugin marketplace add syed-imadulla/Human-Touch
/plugin install human-touch@human-touch-marketplace
```

Claude Code namespaces plugin skills, so the command may appear as `/human-touch:human-touch`. Use the one-line install for plain `/human-touch`.

</details>

### Antigravity

```bash
mkdir -p ~/.gemini/config/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills
```

Open a new agent chat and type `/human-touch`. To install for one project only, unzip into `<project>/.agents/skills/` instead.

### ChatGPT

1. Download [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip).
2. Open the sidebar → **Skills** (under **Plugins** in some versions) → **Create** → **Upload from your computer**.
3. Type `@human-touch` in any chat.

If your plan has no Skills menu, create a Custom GPT: paste `SKILL.md` into **Instructions** and upload the `references/` files as **Knowledge**.

### Codex and everything at once

```bash
git clone https://github.com/syed-imadulla/Human-Touch.git
cd Human-Touch
./install.sh            # Claude Code, Antigravity and Codex
./install.sh codex      # or just one: claude | antigravity | codex
```

### Updating

Run the same install command again. It replaces the old version.

## Usage

Type `/human-touch` followed by your text or a request. There are no sub-commands; the skill reads what you ask for.

| You write | It does |
|---|---|
| `/human-touch` + your text | Full edit |
| `/human-touch Review my LinkedIn post, don't rewrite it` | Scores and 3–5 fixes, no rewrite |
| `/human-touch Check my references (IEEE)` | Flags citation problems; never rewrites references |
| `/human-touch Clean up this paragraph I translated from Hindi` | Full edit with fixes for translated drafts |
| `/human-touch Write my AI-use disclosure for Springer` | Disclosure statement and where it goes |
| `/human-touch` on its own | Asks you to paste the text |

Every full edit returns:

1. **Revised text**, ready to use
2. **What changed**, with the scan count (`Tells: 14 → 0`)
3. **Flags**: unsupported claims, citations to check, placeholders, possible meaning shifts
4. **Disclosure** (academic work only): a ready-to-paste statement and where to put it

## How it works

### One command, the right mode

```mermaid
flowchart LR
    A["/human-touch + your request"] --> B{"What did you ask for?"}
    B -->|"text or 'fix this'"| C["Full edit"]
    B -->|"'review', 'don't rewrite'"| D["Scores + 3-5 fixes"]
    B -->|"'check my references'"| E["Citation flags"]
    B -->|"'translated from Hindi'"| F["Full edit + translation fixes"]
    B -->|"'disclosure'"| G["AI-use statement"]
    B -->|"nothing yet"| H["Asks for your text"]
```

### How a draft is edited

```mermaid
flowchart LR
    A["Your draft"] --> B["Scan<br/>Tells: 14"]
    B --> C{"Genre?"}
    C -->|"paper / thesis"| D["IMRaD + citations"]
    C -->|"email / post / docs"| E["Genre guide"]
    D --> F["Calibrate claims"]
    E --> F
    F --> G{"Fact or number<br/>missing?"}
    G -->|"yes"| H["[placeholder]<br/>+ flag"]
    G -->|"no"| I["Cut tells,<br/>fix rhythm"]
    H --> I
    I --> J{"Re-scan:<br/>tells left?"}
    J -->|"yes"| I
    J -->|"no"| K["Revised text<br/>Tells: 14 → 0"]
    K --> L["Flags +<br/>disclosure"]
```

### The full path

```mermaid
flowchart LR
    subgraph READ["Read it"]
        direction LR
        A["scan"] --> B["genre"] --> C["point"]
    end
    subgraph SHAPE["Shape it"]
        direction LR
        D["structure"] --> E["calibrate"] --> F["specify"]
    end
    subgraph POLISH["Polish it"]
        direction LR
        G["cut"] --> H["rhythm"] --> I["re-scan"] --> J["integrity"]
    end
    C --> D
    F --> G
    I -. "tells left" .-> G
```

Every edit runs the same ten passes in order:

| Pass | Purpose |
|---|---|
| Scan | Counts every tell to set a baseline |
| Genre | Identifies the type of writing, the venue and the reader |
| Point | Maps each claim to the evidence you gave |
| Structure | Checks that each section does its job (IMRaD for papers) |
| Calibrate | Matches certainty to evidence: state, suggest, speculate |
| Specify | Replaces vague importance with your numbers, or a placeholder |
| Cut | Removes AI tells and padding; keeps technical terms |
| Rhythm | Varies sentence length; re-checks *may / will / must* |
| Re-scan | Confirms the tells are gone |
| Integrity | Lists flags and writes the disclosure |

**Rules it always follows:** never invent facts or citations; keep your meaning and certainty level; keep technical terms such as *significant* and *robust*; use no em dashes in research papers; no fake typos or other tricks to "look human".

## What it checks

| Category | Examples |
|---|---|
| Punctuation | Em dashes, en dashes used as em dashes, mixed quotes, chat symbols (→ ✓ •) |
| Vocabulary | *delve, underscore, showcase, pivotal, meticulous, realm, tapestry, leverage, garner, myriad* and 30 more, each with a plain alternative |
| Stock phrases | "in today's fast-paced world", "plays a pivotal role", "shed light on", "paving the way", "a growing body of literature" |
| Structures | "not only… but also", rule-of-three lists, "…, highlighting the importance of", "serves as", "may potentially" |
| Chatbot residue | "Certainly!", "I hope this helps", knowledge-cutoff lines, `[insert citation]` |
| Formatting | Bold lead-ins, markdown pasted into Word, emoji, too many headings |
| Rhythm | Uniform sentence length, repeated sentence openers |

Technical terms are protected: *significant*, *robust*, *leverage*, *power*, *bias* and *novel* are left alone when used in their technical sense.

The full list is in [`references/patterns.md`](skills/human-touch/references/patterns.md).

## The scanner

`scan.py` counts tells exactly, with line numbers. It reads `.txt`, `.md` and `.docx` and needs only the Python standard library.

```bash
python3 skills/human-touch/scripts/scan.py paper.docx
python3 skills/human-touch/scripts/scan.py paper.docx --json
```

```text
human-touch scan: 49 words, 14 tells (285.7/1000 words) → HEAVY
  tell-word: 5, stock-phrase: 5, em-dash: 1, check-word: 1, hedge-stack: 1, ing-tail: 1, vague-attribution: 1

  L1     em-dash            “—”  → comma, colon, parentheses or new sentence
  L1     tell-word          “pivotal”  → important / key
  L1     tell-word          “delves”  → examines
  L1     check-word         “robust”  → keep only if used in its technical sense
```

There is also a [browser version](https://syed-imadulla.github.io/Human-Touch/#scan). It runs locally and uploads nothing.

The scanner counts style tells only. It does not predict any AI-detector result.

## Repository layout

```text
skills/human-touch/
├── SKILL.md                    Workflow, rules and output format
├── references/
│   ├── patterns.md             AI-tell list and checklist
│   ├── academic-writing.md     IMRaD, hedging, stance
│   ├── citations.md            APA, IEEE, Vancouver, Harvard, Chicago
│   ├── translated-drafts.md    Multilingual and Indian-English fixes
│   ├── disclosure.md           Publisher and university AI-use rules
│   ├── genres.md               Email, LinkedIn, docs, scripts
│   ├── examples.md             Before and after pairs
│   ├── limitations.md          Detectors and false flags
│   └── sources.md              Research bibliography
└── scripts/scan.py             Tell scanner

docs/                           Website (GitHub Pages)
tests/                          Scanner tests and behaviour prompts
scripts/build.sh                Builds human-touch.zip
install.sh                      Local installer
```

## FAQ

<details>
<summary><b>Will it make my text "0% AI" on Turnitin or GPTZero?</b></summary>

No tool can promise that, and Human Touch doesn't try. Detectors mostly score how predictable the wording is and are unreliable in both directions. In one study none of 14 tools reached 80% accuracy, and non-native English writers are flagged far more often. Human Touch removes the obvious tells and improves the writing. Your drafts, version history and an honest disclosure protect you more than any score.

</details>

<details>
<summary><b>Do I need to disclose that I used it?</b></summary>

Often, yes. COPE, Elsevier, IEEE, Taylor & Francis, Science and many Indian universities ask authors to disclose AI help beyond basic grammar. Human Touch writes the statement and tells you where it goes. Policies change, so check your journal's current guidelines before submitting.

</details>

<details>
<summary><b>Will it invent references or numbers?</b></summary>

No. Missing details come back as `[placeholders]`, and citations it cannot verify are flagged for you to check.

</details>

<details>
<summary><b>Will it change my meaning?</b></summary>

It is instructed not to, and it pays particular attention to hedges and technical terms. Anything it is unsure about is flagged. Always read the result before using it.

</details>

<details>
<summary><b>Does it work for drafts written in another language first?</b></summary>

Yes. It fixes articles, prepositions, long sentences, literal idioms and Indian-English usages that confuse international reviewers, while keeping your technical terms.

</details>

## Contributing

Found a tell the scanner misses? Open an issue, or send a pull request that adds it to `references/patterns.md` and `scripts/scan.py` with a test in `tests/test_scan.py`. Run `python3 tests/test_scan.py` before submitting.

## License

Released under the [MIT License](LICENSE).

The research behind the pattern list and disclosure rules is cited in [`references/sources.md`](skills/human-touch/references/sources.md).

---

<div align="center">
<sub>Built by <a href="https://github.com/syed-imadulla">Syed Imadulla</a> · If Human Touch helps your writing, a ⭐ helps others find it.</sub>
</div>
