<div align="center">

<img src="docs/assets/logo.svg" alt="Human Touch" width="80">

# Human Touch

**Clear, specific writing in your own voice.**

[![Release](https://img.shields.io/github/v/release/syed-imadulla/Human-Touch?color=1f3a5f)](https://github.com/syed-imadulla/Human-Touch/releases/latest)
[![Checks](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Website](https://syed-imadulla.github.io/Human-Touch/) · [Download](https://github.com/syed-imadulla/Human-Touch/releases/latest) · [Changelog](CHANGELOG.md)

</div>

Human Touch is an Agent Skill for Claude, Antigravity and ChatGPT. It edits research papers, theses, emails and posts so they read clearly and sound like you: it removes filler and common AI phrasing, matches each claim to its evidence, and never invents a fact.

## Example

**Before**

> In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming diagnosis, treatment, and research. This study delves into the intricate interplay between data and outcomes.

**After**

> We tested whether a deep-learning model could flag diabetic retinopathy in 4,200 fundus images. It matched specialist grading in 91% of cases (κ = 0.82).

The numbers come from the author's own draft. When a detail is missing, Human Touch leaves a `[placeholder]` instead of making one up.

## Install

**Claude Code**

```bash
mkdir -p ~/.claude/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.claude/skills
```

**Antigravity**

```bash
mkdir -p ~/.gemini/config/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills
```

**Claude app**: download [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip), then go to **Settings → Capabilities → Skills** and upload it.

**ChatGPT**: upload the same zip under **Skills → Create → Upload from your computer**.

To update, run the install again.

## Usage

```text
/human-touch Tighten this abstract for an Elsevier journal: <paste your text>
```

One command does everything. Ask in plain words and it picks the right job:

- paste text to **edit** it
- say "review only" to get **scores and suggestions** without a rewrite
- say "check my references" to **flag citation problems**
- say "write my disclosure" to get an **AI-use statement** for your journal or university

In ChatGPT, use `@human-touch`.

Each edit returns the revised text, a short list of what changed, anything you should double-check, and, for academic work, a disclosure statement.

## What it does

- Removes common AI tells: em dashes, words like *delve* and *pivotal*, stock phrases, chatbot leftovers
- Matches certainty to evidence: states results, hedges inferences, flags guesses
- Keeps technical terms such as *significant* and *robust* exactly as they are
- Checks citations in APA, IEEE, Vancouver, Harvard and Chicago styles
- Never invents facts, numbers or references

It also includes a scanner you can run on any `.txt`, `.md` or `.docx` file:

```bash
python3 skills/human-touch/scripts/scan.py paper.docx
```

The full list of patterns is in [`patterns.md`](skills/human-touch/references/patterns.md).

## A note on AI detectors

Human Touch edits for human readers. It does not try to beat AI detectors, and no tool can promise a detector score. If your journal or university requires you to disclose AI use, Human Touch writes the statement for you.

## Security

The skill is plain Markdown plus one Python script that uses no network and writes no files. See [SECURITY.md](SECURITY.md) to report a problem.

## License

[MIT](LICENSE) © 2026 [Syed Imadulla](https://github.com/syed-imadulla)
