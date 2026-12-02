# ✒️ Human Touch

**Clear, specific, honest writing: in your own voice.**

Human Touch is an Agent Skill that edits and drafts prose so it's clear, specific, properly calibrated and right for its genre: research papers, theses, abstracts, emails, LinkedIn posts, technical docs and scripts. It cuts padding, stock phrases and formulaic structure, keeps your meaning and technical terms, never invents facts or citations, and drafts an AI-use disclosure statement for academic work.

> Human Touch is a writing-quality tool, not a detector-bypass tool. AI detectors are unreliable (none of 14 tested tools reached 80% accuracy; non-native writers are flagged far more often), and hiding AI use can breach journal and university rules. Human Touch helps you write better and disclose honestly.

It uses the open **Agent Skills** format (`SKILL.md`), so the same folder works in Claude, Google Antigravity and ChatGPT/Codex.

---

## Folder layout

```
human-touch/
├── skills/human-touch/            ← the skill (this is what every app loads)
│   ├── SKILL.md
│   └── references/
│       ├── patterns.md
│       ├── academic-writing.md
│       ├── disclosure.md
│       ├── genres.md
│       ├── examples.md
│       ├── limitations.md
│       ├── citations.md
│       ├── translated-drafts.md
│       └── sources.md
│   └── scripts/scan.py        ← exact AI-tell scanner (.txt/.md/.docx)
├── .claude-plugin/            ← lets Claude Code install it straight from GitHub
├── antigravity/workflows/     ← optional /human-touch workflow for Antigravity
├── dist/human-touch.zip           ← upload this to Claude.ai or ChatGPT
├── tests/evals.md             ← prompts to check it behaves correctly
└── install.sh                 ← one-command local install
```

---

## Install

### Quick (all local apps at once)
```bash
cd ~/Desktop/human-touch
chmod +x install.sh
./install.sh
```
This copies the skill into Claude Code, Antigravity and Codex, and rebuilds `dist/human-touch.zip`.

### Claude Code: `/human-touch`
- **Local:** `./install.sh claude` (copies to `~/.claude/skills/human-touch`). Then type `/human-touch` followed by your text.
- **From GitHub (after you push):**
  ```
  /plugin marketplace add syed-imadulla/Human-Touch
  /plugin install human-touch@human-touch-marketplace
  ```
  When installed as a plugin, the command is `/human-touch:human-touch`.

### Claude app (claude.ai / desktop)
Settings → Capabilities → Skills → **Upload skill** → choose `dist/human-touch.zip`. Claude uses it automatically when you ask for writing help, or you can type `/human-touch`.

### Google Antigravity: `/human-touch`
- **Global:** `./install.sh antigravity` (copies to `~/.gemini/config/skills/human-touch`, plus the older `~/.gemini/antigravity/skills` path and a global workflow).
- **Per project:** copy `skills/human-touch` into `<your-project>/.agents/skills/human-touch`.
- Type `/human-touch` in the agent panel, or just ask it to polish your writing.

### ChatGPT
Sidebar → **Plugins → Skills → Create → Upload from your computer** → choose `dist/human-touch.zip`. Invoke with `@human-touch`, or ChatGPT will pick it up automatically.
(Codex CLI/IDE: `./install.sh codex`, then use `$human-touch` or `/skills`.)

> Paths and menus change between app versions. If one doesn't show up, check that app's current Skills docs.

---

## Scan any file yourself
```bash
python3 skills/human-touch/scripts/scan.py my-paper.docx
```
It lists every em dash, tell word, stock phrase, chatbot leftover and formatting problem with line numbers, plus a sentence-rhythm check. (It counts style tells; it doesn't predict detector scores.)

## Usage examples
```
/human-touch Tighten this abstract for an Elsevier journal: <paste>
/human-touch Review only, don't rewrite — my LinkedIn post: <paste>
/human-touch Make this email to my HOD clearer and polite: <paste>
```

Each edit returns: **revised text → what changed → flags for you → disclosure (academic work)**.

---

## Push to GitHub
```bash
cd ~/Desktop/human-touch
git init && git add . && git commit -m "Human Touch v1.0.0"
git branch -M main
git remote add origin https://github.com/syed-imadulla/Human-Touch.git
git push -u origin main
```

## Evidence base
See `skills/human-touch/references/sources.md`: Kobak et al. 2025 (*Science Advances*), Jiang & Hyland 2025–26 on stance and metadiscourse, Liang et al. 2023 and Weber-Wulff et al. 2023 on detector unreliability, plus COPE, Elsevier, Springer Nature, IEEE, T&F and Science disclosure policies.

## License
MIT
