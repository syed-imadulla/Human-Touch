# Installing Human Touch

Human Touch is an [Agent Skill](https://agentskills.io): one folder with a `SKILL.md`, reference files and three small Python scripts. Claude, ChatGPT and Google Antigravity all read this format, but each installs it differently. There is no MCP server, no backend and nothing to keep running.

**Download:** [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) (one top-level folder, `human-touch/`, every file world-readable).

Menus change. These steps were checked against each platform's documentation in December 2026; if a menu has moved, the platform's own help page is the source of truth.

---

## Claude app (web, desktop, mobile)

1. Turn on **Code execution and file creation** (Settings → Capabilities on Free/Pro/Max; on Team/Enterprise an owner enables it with Skills in Organization settings). Skills run in Claude's code sandbox, so this is required.
2. Go to **Customize → Skills**, click **+** → **Create skill** → **Upload a skill**.
3. Choose `human-touch.zip` (don't unzip it). The folder name inside matches the skill's `name`, as Claude requires.
4. Switch **human-touch** on. Type `/human-touch` in any chat, or just ask for help with your writing.

Uploaded skills are private to your account. Skills enabled in the Claude app also load in Claude Code when you sign in with the same account.

Docs: [Use skills in Claude](https://support.claude.com/en/articles/12512180) · [Creating custom skills](https://claude.com/docs/skills/how-to)

## Claude Code

```bash
mkdir -p ~/.claude/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.claude/skills
```

Restart Claude Code, then type `/human-touch`. For one project only, unzip into `<project>/.claude/skills/` instead.

Optional plugin route: `/plugin marketplace add syed-imadulla/Human-Touch`, then `/plugin install human-touch@human-touch-marketplace`. Plugin skills are namespaced, so the command may appear as `/human-touch:human-touch`.

## ChatGPT

1. Download `human-touch.zip`.
2. Open **Skills → Create → Upload from your computer** and choose the zip.
3. ChatGPT scans the skill before it becomes available (usually immediately after the scan).
4. Type `@human-touch` in a chat, or ask for writing help.

Skills must be enabled for your account or workspace. If a skill shows in the list but "isn't available in this session", users have reported two causes: files inside the zip with private permissions (our zip stores every file as readable `0644`), and a short delay after upload.

No Skills menu on your plan? Create a Custom GPT, paste `SKILL.md` into Instructions and upload the `references/` files as Knowledge. The scripts won't run there; the skill falls back to reading-based checks.

Docs: [Skills in ChatGPT](https://help.openai.com/en/articles/20001066) · [OpenAI Academy: Skills](https://openai.com/academy/skills)

> The repository also builds `human-touch-plugin.zip` (Claude Code plugin layout). ChatGPT's documented route is Skills upload, so use `human-touch.zip` there.

## Google Antigravity

Skill locations, from the Antigravity docs:

| Location | Scope |
|---|---|
| `<workspace-root>/.agents/skills/human-touch/` | This workspace |
| `~/.gemini/config/skills/human-touch/` | All workspaces |

```bash
mkdir -p ~/.gemini/config/skills && curl -sL https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip -o /tmp/ht.zip && unzip -oq /tmp/ht.zip -d ~/.gemini/config/skills
```

Type `/human-touch` in the prompt panel, or let the agent pick the skill from your request. Antigravity can run the bundled scripts.

Antigravity also lists `agy plugin install <github-url>` for plugin bundles. This repository hasn't been tested with it, so the folder install above is the supported route. If you try `agy plugin install https://github.com/syed-imadulla/Human-Touch` and it works (or doesn't), please open an issue so this page can say so.

Docs: [Antigravity: Agent skills](https://antigravity.google/docs/skills)

## Codex and everything at once

```bash
git clone https://github.com/syed-imadulla/Human-Touch.git && cd Human-Touch
./install.sh            # Claude Code + Antigravity + Codex
./install.sh codex      # or one of: claude | antigravity | codex
```

## Windows

Download the repository (Code → Download ZIP) and unzip it, or `git clone` it. Then, in PowerShell inside that folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1                  # Claude Code + Antigravity + Codex + zip
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target claude   # or antigravity | codex | zip
```

Skills go to `%USERPROFILE%\.claude\skills`, `%USERPROFILE%\.gemini\config\skills` and `%USERPROFILE%\.agents\skills`. The tools need Python 3.8 or newer (`py --version`). The Claude app and ChatGPT uploads work the same on Windows as anywhere else.

## Checking the download

Each release has a `SHA256SUMS` file next to the zips.

```bash
sha256sum -c SHA256SUMS            # Linux
shasum -a 256 -c SHA256SUMS        # macOS
Get-FileHash human-touch.zip       # Windows PowerShell; compare with SHA256SUMS
```

## Updating

Run the same install command again, or upload the new zip and replace the old skill.

## Checking it works

Run the doctor from the installed skill folder. It checks Python, the folder name, files and permissions, and runs a self-test:

```bash
python3 ~/.claude/skills/human-touch/scripts/doctor.py
```

Then, in the assistant:

Ask: `/human-touch Review this: "Results suggest that the method may potentially improve accuracy."`

You should get a review that keeps *suggest* and *may*, flags the stacked hedge "may potentially", and doesn't rewrite the sentence.
