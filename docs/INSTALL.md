# Installing Human Touch

Human Touch is an [Agent Skill](https://agentskills.io): one folder, `human-touch/`, with a `SKILL.md`, reference files and small Python scripts. Claude, ChatGPT, Antigravity and Codex all read this format, but each installs it differently. There is no MCP server, no backend and nothing to keep running.

**Download:** [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip). It contains one top-level folder, `human-touch/`. Upload the zip as it is; don't unzip and re-zip it.

**Quickest (Claude Code, Antigravity, Codex):** `npx skills add syed-imadulla/Human-Touch` (needs Node.js 22+). It uses the open-source [skills CLI](https://github.com/vercel-labs/skills), installs to each app's documented folder, and asks which apps you want. Set `DO_NOT_TRACK=1` to turn off its anonymous usage statistics.

Menus change. These steps were checked against each platform's documentation on 3 December 2026. If a menu has moved, the platform's own help page (linked under each section) is the source of truth.

| Platform | Install | How to use it |
|---|---|---|
| Claude app | uploaded zip | `/human-touch`, or ask for Human Touch |
| Claude Code | `npx skills add syed-imadulla/Human-Touch -g -a claude-code`, or the plugin | `/human-touch` |
| ChatGPT | uploaded plugin zip (`human-touch-plugin.zip`) | `/human-touch` in your message, or pick it with `@human-touch` |
| Antigravity app, IDE, CLI | `npx skills add syed-imadulla/Human-Touch -g -a antigravity` | `/human-touch` (IDE: mention *Human Touch*) |
| Codex | `npx skills add syed-imadulla/Human-Touch -g -a codex`, or the plugin | `/human-touch` or `$human-touch` |
| Terminal, CI, pre-commit | `pipx install git+https://github.com/syed-imadulla/Human-Touch` | `humantouch scan`, `compare`, `structure`, `check` … |
| Anything else | nothing to install | paste the prompt from the website's "Any chat AI" tab |

**One command.** Every feature starts from `/human-touch` plus plain words: *"edit this"*, *"review only"*, *"review the structure"*, *"check my references (IEEE)"*, *"write my AI disclosure"*, *"feedback on my story"*, *"tighten this landing page"*, *"get a second opinion on that edit"*. The skill picks the mode.

---

## Claude app (web and desktop)

1. Turn on **Code execution and file creation**: **Settings → Capabilities** on Free, Pro and Max. On Team and Enterprise an owner enables it, with Skills, in **Organization settings**. Skills need the code sandbox.
2. Go to **Customize → Skills**, click **+** → **Create skill** → **Upload a skill**.
3. Choose `human-touch.zip`.
4. Switch **human-touch** on.
5. In a chat, ask *"Use Human Touch to tighten this abstract"*, or type `/human-touch` if your app lists skills after `/`.

Uploaded skills are private to your account. Skills in your Claude account also sync into Claude Code when you sign in there.

**Troubleshooting**
- *Upload fails:* make sure you chose the original zip. A zip whose `SKILL.md` sits at the top level (no `human-touch/` folder) or whose folder is renamed is rejected.
- *No Skills section, or the skill never runs:* code execution is off. Turn it on (step 1).
- *Claude ignores it:* check the switch is on, then name it: *"use the human-touch skill"*.

Docs: [Use skills in Claude](https://support.claude.com/en/articles/12512180) · [Creating custom skills](https://claude.com/docs/skills/how-to)

## Claude Code

```bash
npx skills add syed-imadulla/Human-Touch -g -a claude-code
```

Without Node.js, on macOS, Linux, WSL:

```bash
mkdir -p ~/.claude/skills && curl -fsSL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && (unzip -oq /tmp/ht.zip -d ~/.claude/skills 2>/dev/null || python3 -m zipfile -e /tmp/ht.zip ~/.claude/skills)
```

Without Node.js, on Windows PowerShell:

```powershell
$ProgressPreference="SilentlyContinue"; [Net.ServicePointManager]::SecurityProtocol="Tls12"; $z="$env:TEMP\ht.zip"; iwr -UseBasicParsing https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -OutFile $z; Expand-Archive $z "$HOME\.claude\skills" -Force
```

Start a new Claude Code session and type `/human-touch`. For one project only, put the folder in `<project>/.claude/skills/` instead.

**Plugin route** (works in Claude Code; the command may show as `/human-touch:human-touch`):

```text
/plugin marketplace add syed-imadulla/Human-Touch
/plugin install human-touch@human-touch-marketplace
```

## ChatGPT

ChatGPT has two upload screens, and each wants a different zip. **Using the wrong one gives the error "Plugin archive must contain `.codex-plugin/plugin.json`… or `skills/*/SKILL.md`".**

**Plugins (most accounts):**

1. Download [`human-touch-plugin.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch-plugin.zip). Don't unzip it.
2. In the sidebar open **Plugins**, click **Add** → **New Plugin**, choose the zip, then **Add plugin**.
3. In a chat type `/human-touch` with your request, or pick it with `@human-touch`.

**Skills (Business, Enterprise, Healthcare, Edu):**

1. Download [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip).
2. Open **Plugins** → **Skills** tab → **Create** → **Upload from your computer**, and choose the zip. ChatGPT scans it first; some skills show **Needs Review** before they can be used.
3. In a chat type `/human-touch` with your request, or pick it with `@human-touch`.

**Troubleshooting**
- *"Plugin archive must contain…"*: you chose `human-touch.zip` in the **New Plugin** screen. Use `human-touch-plugin.zip` there.
- *No Add button or Skills tab:* your plan or workspace admin hasn't enabled uploads. Use the website's "Any chat AI" prompt, or a Custom GPT: paste `SKILL.md` into Instructions and add the `references/` files as Knowledge. The scripts won't run there; the skill falls back to reading-based checks.
- *Listed but "not available in this session":* start a new chat; if it persists, remove it and upload again.

Docs: [Skills in ChatGPT](https://help.openai.com/en/articles/20001066) · [Building plugins](https://developers.openai.com/codex/plugins/build)

## Google Antigravity (app, IDE and CLI)

All three read `~/.gemini/config/skills/`. For one project only, use `<project>/.agents/skills/`.

```bash
npx skills add syed-imadulla/Human-Touch -g -a antigravity
```

Without Node.js, on macOS, Linux:

```bash
mkdir -p ~/.gemini/config/skills && curl -fsSL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && (unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills 2>/dev/null || python3 -m zipfile -e /tmp/ht.zip ~/.gemini/config/skills)
```

Without Node.js, on Windows PowerShell:

```powershell
$ProgressPreference="SilentlyContinue"; [Net.ServicePointManager]::SecurityProtocol="Tls12"; $z="$env:TEMP\ht.zip"; iwr -UseBasicParsing https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -OutFile $z; Expand-Archive $z "$HOME\.gemini\config\skills" -Force
```

- **App:** open a new agent chat and type `/human-touch`.
- **CLI:** type `/human-touch`; if the CLI was already running, run `/skills reload` first.
- **IDE:** the agent picks skills by context; mention *Human Touch* in your request. Check it's loaded under **Customizations** in the agent side panel.

**Seeing it twice?** Older Human Touch installers also copied it into `~/.gemini/antigravity/skills/`, which the IDE still reads. Delete that copy, or re-run `install.sh` / `install.ps1`, which removes it.

`agy plugin install <github-url>` exists for plugin bundles but hasn't been tested with this repository; use the folder install.

Docs: [Antigravity: Agent skills](https://antigravity.google/docs/skills)

## Codex (CLI, IDE extension, app)

**As a plugin** (recommended: listed under your marketplace with the developer name, and updatable from GitHub):

```bash
codex plugin marketplace add syed-imadulla/Human-Touch
codex plugin add human-touch@human-touch-marketplace     # or open /plugins in Codex and pick it
```

Update later with `codex plugin marketplace upgrade`.

**As a skill:**

```bash
npx skills add syed-imadulla/Human-Touch -g -a codex
```

Without Node.js, on macOS, Linux:

```bash
mkdir -p ~/.agents/skills && curl -fsSL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && (unzip -oq /tmp/ht.zip -d ~/.agents/skills 2>/dev/null || python3 -m zipfile -e /tmp/ht.zip ~/.agents/skills)
```

Without Node.js, on Windows PowerShell:

```powershell
$ProgressPreference="SilentlyContinue"; [Net.ServicePointManager]::SecurityProtocol="Tls12"; $z="$env:TEMP\ht.zip"; iwr -UseBasicParsing https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -OutFile $z; Expand-Archive $z "$HOME\.agents\skills" -Force
```

Type `$human-touch`, or `/skills` to pick it. **Seeing it twice?** Older installers also used `~/.codex/skills/`; delete `~/.codex/skills/human-touch`.

Docs: [Codex: Agent skills](https://developers.openai.com/codex/skills)

## Everything at once, from a clone

```bash
git clone https://github.com/syed-imadulla/Human-Touch.git && cd Human-Touch
./install.sh                  # Claude Code + Antigravity + Codex, and builds the zip
./install.sh claude           # or: antigravity | codex | zip
```

Windows, in PowerShell inside the cloned or downloaded folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target claude   # or antigravity | codex | zip
```

## Command line, CI and pre-commit

The same tools without an AI assistant:

```bash
pipx install git+https://github.com/syed-imadulla/Human-Touch     # or pip install git+https://…
humantouch doctor
humantouch scan paper.docx --field medicine
humantouch compare original.txt revised.txt
humantouch structure thesis.docx
humantouch check README.md docs/*.md --genre general --fail-on heavy
```

From a clone without installing: `python3 skills/human-touch/scripts/cli.py <command>`. Update with `pipx upgrade human-touch` (or `pipx install --force git+https://…`).

**GitHub Action:** `uses: syed-imadulla/Human-Touch@v2.4.0` with `files`, `genre` and `fail-on` (README, *Check every commit*).

**pre-commit:**

```yaml
repos:
  - repo: https://github.com/syed-imadulla/Human-Touch
    rev: v2.4.0
    hooks:
      - id: human-touch
        args: [--genre, general, --fail-on, heavy]
```

## Checking it works

Run the doctor from the installed folder. It checks Python, the folder name, files, permissions and duplicate copies, and runs a self-test:

```bash
python3 ~/.claude/skills/human-touch/scripts/doctor.py        # Windows: py %USERPROFILE%\.claude\skills\human-touch\scripts\doctor.py
```

Then ask the assistant: *"Use Human Touch to review this: Results suggest that the method may potentially improve accuracy."* You should get a review that keeps *suggest* and *may*, flags the stacked hedge "may potentially", and doesn't rewrite the sentence.

The tools need Python 3.8 or newer. Without Python the skill still works; it does the checks by reading.

## Updating

| Installed with | How to update |
|---|---|
| Claude Code plugin | Turn on auto-update for `human-touch-marketplace` in `/plugin`, or run `/plugin marketplace update human-touch-marketplace` and update the plugin in `/plugin` |
| `npx skills add` | `npx skills check` to see updates, `npx skills update human-touch` to install them |
| Codex plugin | `codex plugin marketplace upgrade`, then `codex plugin add human-touch@human-touch-marketplace` if the version didn't change |
| `curl` / PowerShell line, `install.sh`, `install.ps1` | Run it again |
| `pipx install` | `pipx upgrade human-touch`, or `pipx install --force git+https://github.com/syed-imadulla/Human-Touch` |
| Zip upload (Claude app, ChatGPT) | Uploaded copies never update. Remove the old one and upload the [latest zip](https://github.com/syed-imadulla/Human-Touch/releases/latest) |
| ChatGPT workspace marketplace import (admins) | Syncs from GitHub daily |

Check your version against the latest release: `python3 <skill folder>/scripts/doctor.py --check-update` (sends one request to the GitHub API).

## Checking the download

Each release has a `SHA256SUMS` file next to the zips.

```bash
sha256sum -c SHA256SUMS            # Linux
shasum -a 256 -c SHA256SUMS        # macOS
Get-FileHash human-touch.zip       # Windows PowerShell; compare with SHA256SUMS
```
