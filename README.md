<div align="center">

# ✒️ Human Touch

### Cut the filler. Keep the facts. Sound like you.

An Agent Skill that turns flat, padded, AI-sounding drafts into **clear, specific writing in your own voice**: research papers, theses, emails, LinkedIn posts, docs and scripts. It works in **Claude, Claude Code, Antigravity and ChatGPT** from a single `SKILL.md`.

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-1f3a5f)](skills/human-touch/SKILL.md)
[![Claude](https://img.shields.io/badge/Claude-app%20%2B%20Code-D97757)](#-claude-app-claudeai--desktop)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4)](#-antigravity)
[![ChatGPT](https://img.shields.io/badge/ChatGPT-skill-10a37f)](#-chatgpt)
[![Version](https://img.shields.io/badge/version-1.2.0-blue)](CHANGELOG.md)
[![Checks](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

### 🌐 [Try the live scanner → syed-imadulla.github.io/Human-Touch](https://syed-imadulla.github.io/Human-Touch/)

### ⬇️ [Download the latest release](https://github.com/syed-imadulla/Human-Touch/releases/latest)

</div>

---

## 🎯 What you get

| You get | Instead of |
|---|---|
| ✅ Writing that says **what you found, with numbers** | "This study underscores the pivotal role of…" |
| ✅ **Zero em dashes**, no "delve", no "tapestry", no stock phrases | The usual chatbot fingerprints |
| ✅ Claims **calibrated to your evidence** (state, suggest, speculate) | Everything hedged, or everything "clearly proves" |
| ✅ **Your stance** and limitations stated plainly | Smooth, neutral, nobody's-voice prose |
| ✅ Technical terms **kept exactly** (*significant*, *robust*, *leverage*) | "Friendlier" synonyms that break the meaning |
| ✅ An **exact scan** before and after: `Tells: 14 → 0` | Guessing whether you caught everything |
| ✅ **Citation checks** for APA, IEEE, Vancouver, Harvard, Chicago | Broken or made-up references slipping through |
| ✅ A **ready-to-paste AI-use disclosure** for your journal or university | Wondering what Elsevier, IEEE or your university require |

> 🛡️ Human Touch **never invents** facts, citations, data or personal stories. Missing details come back as `[placeholders]` for you to fill in.

---

## 👀 Before and after

**Before** (a typical AI-drafted paragraph):

> In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming diagnosis, treatment, and research. This study delves into the intricate interplay between data and outcomes, highlighting the importance of robust models. Moreover, it is important to note that experts agree this may potentially revolutionize medicine.

```
human-touch scan: 49 words, 14 tells (286/1000 words) → HEAVY
  tell-word: 5, stock-phrase: 5, em-dash: 1, hedge-stack: 1, ing-tail: 1, vague-attribution: 1
  check: "robust" (keep only if technical)
```

**After** (`/human-touch` with the author's real numbers):

> We tested whether a deep-learning model could flag diabetic retinopathy in 4,200 fundus images from two district hospitals. It matched specialist grading in 91% of cases (κ = 0.82). Most misses were early-stage lesions in low-quality images, so the model should support, not replace, specialist review.

```
human-touch scan: 46 words, 0 tells → CLEAN
Tells: 14 → 0 · Flags: confirm κ value and hospital count · Disclosure: added (Elsevier format)
```

---

## ⚡ Quick start

| Where | Install | Use it |
|---|---|---|
| **Claude app** (claude.ai / desktop) | Upload `human-touch.zip` in **Settings → Capabilities → Skills** | Ask for writing help, or type `/human-touch` |
| **Claude Code** | One-line install (below) | `/human-touch` |
| **Antigravity** | One-line install (below) | `/human-touch` |
| **ChatGPT** | **Skills → Create → Upload from your computer** → `human-touch.zip` | `@human-touch` |
| **Codex CLI** | Copy to `~/.agents/skills/` | `$human-touch` |

☝️ **One command everywhere:** `/human-touch`. Paste your text after it (or attach a file). It works out whether to edit, review, check references or write a disclosure. No sub-commands to remember. (ChatGPT uses `@human-touch`.)

📦 **Get the zip:** [Releases page](https://github.com/syed-imadulla/Human-Touch/releases/latest) or [direct download](https://syed-imadulla.github.io/Human-Touch/downloads/human-touch.zip).

---

## 📥 Install, step by step

### 🟠 Claude app (claude.ai / desktop)
1. Download **`human-touch.zip`** from the [latest release](https://github.com/syed-imadulla/Human-Touch/releases/latest). Don't unzip it.
2. Open **Settings → Capabilities**. Make sure **Code execution and file creation** is on (skills need it).
3. Under **Skills**, click **Upload skill** and choose `human-touch.zip`.
4. Toggle **human-touch** on.
5. In any chat: `/human-touch Tighten this abstract: …` or just "make this paragraph clearer".

### 🟠 Claude Code
One line in your terminal (macOS / Linux / WSL):
```bash
mkdir -p ~/.claude/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.claude/skills
```
Restart Claude Code, then type **`/human-touch`**. That's the only command.

<details><summary>Other ways</summary>

- **From a clone:** `git clone https://github.com/syed-imadulla/Human-Touch.git && cd Human-Touch && ./install.sh claude`
- **As a plugin:** `/plugin marketplace add syed-imadulla/Human-Touch` then `/plugin install human-touch@human-touch-marketplace`. Claude Code namespaces plugin skills, so depending on your version the command may appear as `/human-touch:human-touch`. Use the one-line install above if you want plain `/human-touch`.
</details>

### 🔵 Antigravity
One line in your terminal:
```bash
mkdir -p ~/.gemini/config/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills
```
Open a new agent chat and type **`/human-touch`**.

For one project only, unzip into `<your-project>/.agents/skills/` instead.

### 🟢 ChatGPT
1. Download **`human-touch.zip`** from the [latest release](https://github.com/syed-imadulla/Human-Touch/releases/latest).
2. In ChatGPT, open the sidebar → **Skills** (under **Plugins** in some versions) → **Create** → **Upload from your computer**.
3. Choose `human-touch.zip` and install it.
4. In any chat, type `@human-touch` and pick it, or just ask for writing help.

> **No Skills menu?** Your plan or workspace may not have Skills yet. Fallback: create a **Custom GPT**, paste `skills/human-touch/SKILL.md` into **Instructions**, and upload the files in `skills/human-touch/references/` as **Knowledge**.

### ⚫ Codex CLI / IDE
```bash
./install.sh codex     # copies to ~/.agents/skills and ~/.codex/skills
```
Use `$human-touch` or `/skills`.

### 🧰 Everything at once (Linux / macOS)
```bash
git clone https://github.com/syed-imadulla/Human-Touch.git
cd Human-Touch && ./install.sh
```

---

## 🗺️ How it works

```mermaid
flowchart LR
    A["📄 Your draft"] --> B["🔎 Scan<br/>count tells"]
    B --> C["🧭 Genre<br/>paper · email · post"]
    C --> D["🏗️ Structure"]
    D --> E["⚖️ Calibrate<br/>claims vs evidence"]
    E --> F["🎯 Specifics<br/>numbers, not hype"]
    F --> G["✂️ Pattern pass<br/>dashes, delve, triads"]
    G --> H["🔁 Re-scan"]
    H --> I["📋 Flags +<br/>disclosure"]
```

Every edit returns **four things**: the revised text, what changed (with the scan count), flags for you to check, and a disclosure statement for academic work.

---

## 🔎 What it checks

| Category | Examples |
|---|---|
| ✍️ Punctuation | em dashes, en dashes used as em dashes, mixed curly/straight quotes, chat Unicode (→ ✓ •) |
| 📚 Vocabulary | delve, underscore, showcase, pivotal, meticulous, realm, tapestry, leverage, garner, myriad… (40+ words, each with a plain swap) |
| 🧱 Stock phrases | "in today's fast-paced world", "plays a pivotal role", "shed light on", "paving the way", "a growing body of literature" |
| 🔁 Structures | "not only… but also", rule-of-three triads, "…, highlighting the importance of", "serves as", "may potentially" |
| 🤖 Chatbot residue | "Certainly!", "I hope this helps", knowledge-cutoff lines, `[insert citation]` |
| 🧾 Formatting | bold lead-ins, `**markdown**` pasted into Word, emoji, heading overload |
| 🎵 Rhythm | uniform sentence length, repeated sentence openers |
| 🔬 Protected | *significant, robust, leverage, power, bias, novel*: kept when used technically |

### Scan any file yourself
```bash
python3 skills/human-touch/scripts/scan.py my-paper.docx      # .txt, .md or .docx
python3 skills/human-touch/scripts/scan.py my-paper.docx --json
```
Or paste text into the [online scanner](https://syed-imadulla.github.io/Human-Touch/#scan). It runs entirely in your browser; nothing is uploaded.

---

## 💬 Example prompts

```
/human-touch Tighten this abstract for an Elsevier journal: <paste>
/human-touch Review only, don't rewrite. Score my LinkedIn post: <paste>
/human-touch Clean up this paragraph I translated from Hindi: <paste>
/human-touch Check my references (IEEE): <paste>
/human-touch Make this email to my HOD shorter and polite: <paste>
```

---

## 📁 Repository structure

```
Human-Touch/
├── skills/human-touch/          ← the skill (every app loads this folder)
│   ├── SKILL.md                 ← workflow, rules, output format
│   ├── references/
│   │   ├── patterns.md          ← the full AI-tell list + checklist
│   │   ├── academic-writing.md  ← IMRaD, hedging ladder, stance
│   │   ├── citations.md         ← APA / IEEE / Vancouver / Harvard / Chicago
│   │   ├── translated-drafts.md ← multilingual & Indian-English fixes
│   │   ├── disclosure.md        ← publisher + Indian university AI rules
│   │   ├── genres.md            ← email, LinkedIn, docs, scripts
│   │   ├── examples.md          ← before / after pairs
│   │   ├── limitations.md       ← detectors, false flags
│   │   └── sources.md           ← verified research bibliography
│   └── scripts/scan.py          ← exact tell scanner
├── .claude-plugin/              ← Claude Code plugin + marketplace
├── docs/                        ← website (GitHub Pages) + downloads
├── tests/                       ← scanner tests + behaviour prompts
├── .github/workflows/           ← checks + automatic releases
├── scripts/build.sh             ← builds human-touch.zip
└── install.sh                   ← one-command local install
```

---

## ❓ FAQ

**Will it make my text "0% AI" on Turnitin or GPTZero?**
No tool can promise that, and Human Touch doesn't try. Detectors mostly score how predictable the wording is, and they're unreliable both ways: in one study none of 14 tools reached 80% accuracy, and non-native English writers are flagged far more often. Human Touch removes the obvious tells and makes the writing genuinely better. Your drafts, version history and an honest disclosure protect you more than any score.

**Do I need to disclose that I used it?**
Often, yes. Most publishers (COPE, Elsevier, IEEE, Taylor & Francis, Science) and many Indian universities (IIT Delhi, Calcutta University) ask you to disclose AI help beyond basic grammar. Human Touch writes the statement for you and tells you where it goes.

**Will it change my meaning?**
It's told not to, especially hedges (*may* vs *will*) and technical terms, and it flags anything it isn't sure about. Always read the result.

**Does the online scanner upload my text?**
No. It runs in your browser with no network calls.

---

## 🤝 Contributing

Found a tell the scanner misses? Open an issue or PR that adds it to `references/patterns.md` and `scripts/scan.py`, with a test in `tests/test_scan.py`.

## 📄 License

[MIT](LICENSE) © 2026 Syed Imadulla

<div align="center">

**Write like you. Mean what you say.** ⭐ Star the repo if it helped your paper.

</div>
