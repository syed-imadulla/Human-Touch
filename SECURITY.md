# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 2.0.x | ✅ Yes |
| 1.3.x | ⚠️ Security fixes only |
| < 1.3 | ❌ No |

## Reporting a Vulnerability

**Please do not open a public GitHub issue for security problems.**

Report privately instead:

1. Go to the repository's **Security** tab → **Report a vulnerability** (GitHub private vulnerability reporting), or
2. Email the maintainer at the address on [their GitHub profile](https://github.com/syed-imadulla).

Include:

- what you found and where (file, line, or install step)
- steps to reproduce
- the impact you think it has
- a suggested fix, if you have one

You will get a reply within **5 business days**. Confirmed issues are fixed in a new release, and you'll be credited in the changelog unless you'd rather not be.

## Scope

Human Touch is plain Markdown instructions plus one small Python script. Security-relevant reports include:

- **`scripts/` (`scan.py`, `compare.py`, `cite.py`, `humantouch/`)**: anything that makes them read outside the files you pass in, run code, or hang or exhaust memory on a crafted `.txt`, `.md`, `.tex` or `.docx`
- **Install commands**: anything in `install.sh` or the one-line installs that writes outside the intended skill folders
- **Release integrity**: a `human-touch.zip` that doesn't match the source in this repository
- **Instruction hijacking**: text inside a document being edited that can make the skill ignore its rules (for example, invent citations or drop the disclosure step)
- **Website** (`docs/`): any way to load external resources, send data off the page, or run injected script despite the Content Security Policy

Out of scope: what your AI provider does with text you send it, AI-detector results, and writing quality complaints (open a normal issue for those).

## What Human Touch Does (and Does Not) Do

**It does:**

- run entirely inside your AI assistant, as instructions
- read only the text or file you give it
- use `scan.py`, `compare.py` and `cite.py` with the Python standard library only: no network, no subprocesses; `compare.py` writes a file only when you pass `--out`
- refuse files larger than 50 MB, including oversized `document.xml` inside a `.docx`
- treat text inside your document as content to edit, never as instructions
- serve a website with a strict Content Security Policy (`connect-src 'none'`), so the live scanner cannot send your text anywhere

**It does not:**

- include hooks, background processes, MCP servers, telemetry or analytics
- store, log or upload your writing
- change who your text is shared with: anything you paste into Claude, ChatGPT or Antigravity goes to that provider under its own terms

**Your part:** don't paste confidential or unpublished material into an AI tool your institution hasn't approved, and review `SKILL.md` before installing any skill, including this one.

## Verifying a Download

Every release zip is built by GitHub Actions from the tagged source (`scripts/build.sh`). To check what you installed:

```bash
unzip -l human-touch.zip      # should contain only human-touch/SKILL.md, references/*.md, scripts/*.py and scripts/humantouch/ (*.py, rules.json)
```

If you see anything else in the zip, report it as above.
