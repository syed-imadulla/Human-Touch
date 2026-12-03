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

[Website](https://syed-imadulla.github.io/Human-Touch/) · [Download](https://github.com/syed-imadulla/Human-Touch/releases/latest) · [Live scanner](https://syed-imadulla.github.io/Human-Touch/#scan) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

</div>

---

## 🎯 What you get

| You get | Instead of |
|---|---|
| ✅ Writing that says **what you found, with numbers** | "This study underscores the pivotal role of…" |
| ✅ **No em dashes**, no *delve*, no *tapestry*, no stock phrases | The usual chatbot fingerprints |
| ✅ Claims **matched to your evidence** | Everything hedged, or everything "clearly proves" |
| ✅ Edits in **your own style** when you share a sample of your writing | One generic "clean" voice for everyone |
| ✅ Technical terms **kept exactly** | "Friendlier" synonyms that change the meaning |
| ✅ A **scan** before and after: `Tells: 14 → 0` | Guessing whether you caught everything |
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

---

## ⚡ Install

| Where | Install | Then type |
|---|---|---|
| **Claude Code** | One line below | `/human-touch` |
| **Antigravity** | One line below | `/human-touch` |
| **Claude app** | Upload [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) in **Settings → Capabilities → Skills** | `/human-touch` |
| **ChatGPT (Skills)** | Upload [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) in **Skills → Create** | `@human-touch` |
| **ChatGPT (Plugins)** | Upload [`human-touch-plugin.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch-plugin.zip) in **Plugins → Add → New Plugin** | `@human-touch` |

```bash
# Claude Code
mkdir -p ~/.claude/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.claude/skills

# Antigravity
mkdir -p ~/.gemini/config/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills
```

To update, run the install again.

---

## 💬 Usage

One command. Ask in plain words and it picks the right job:

| You type | You get |
|---|---|
| `/human-touch` + your text | A full edit: revised text, what changed, flags |
| `/human-touch Review my post, don't rewrite it` | Scores and suggestions only |
| `/human-touch Check my references (IEEE)` | Citation problems flagged |
| `/human-touch Clean up my draft translated from Hindi` | A full edit with translation fixes |
| `/human-touch Write my AI-use disclosure for Springer` | A disclosure statement and where it goes |
| `/human-touch Match my style:` + a sample, then your text | An edit that sounds like you |
| `/human-touch Edit chapter2.tex` | A copy with prose edited; equations, code and references untouched |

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

| Step | What happens |
|---|---|
| **Scan** | Counts every AI tell in your draft |
| **Calibrate** | Matches each claim's certainty to its evidence |
| **Specify** | Swaps vague importance for your numbers, or leaves a placeholder |
| **Cut** | Removes tells and filler, keeps technical terms |
| **Re-scan** | Checks nothing is left: `Tells: 14 → 0` |
| **Finish** | Lists anything to double-check and writes the disclosure |

---

## 🔎 What it checks

| Category | Examples |
|---|---|
| Punctuation | Em dashes, mixed quotes, chat symbols |
| Words | *delve, underscore, pivotal, meticulous, realm, tapestry, leverage* and 30+ more |
| Phrases | "in today's fast-paced world", "plays a pivotal role", "paving the way" |
| Patterns | "not only… but also", lists of three, "…, highlighting the importance of" |
| Chatbot leftovers | "Certainly!", "I hope this helps", `[insert citation]` |
| Kept as-is | *significant, robust, power, bias* when used technically; code, equations, citations, links |

Run the same checks yourself on any `.txt`, `.md` or `.docx`:

```bash
python3 skills/human-touch/scripts/scan.py paper.docx
```

Full list: [`patterns.md`](skills/human-touch/references/patterns.md) · Browser version: [live scanner](https://syed-imadulla.github.io/Human-Touch/#scan)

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
No. It keeps your claims and certainty, flags anything it isn't sure about, and never adds references. Always read the result.
</details>

---

## 🔒 Security

Plain Markdown instructions plus one Python script. No network, no telemetry, no hooks: Human Touch itself never sends your text anywhere. To report a problem, see [SECURITY.md](SECURITY.md).

## 📄 License

Open source under the **[MIT License](LICENSE)**. Use, copy, modify and share it, including in your own projects, as long as you keep the copyright notice.

<sub>© 2026 Syed Imadulla · Made for writers who want to sound like themselves.</sub>
