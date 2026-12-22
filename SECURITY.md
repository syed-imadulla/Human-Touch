# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 2.4.x | ✅ Yes |
| 2.3.x | ⚠️ Security fixes only |
| < 2.3 | ❌ No |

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
- use its scripts with the Python standard library only. They work offline. Three opt-in exceptions, each run only when you ask:
  - `cite.py --verify` sends the DOIs from your reference list (nothing else) to `api.crossref.org`
  - `doctor.py --check-update` sends one request to the GitHub releases API
  - `second_opinion.py --run` starts an AI command-line tool you already installed (`codex`, `claude` or `gemini`, from a different model family than the one that edited) and sends it the original and revised text; that provider's terms apply. Without `--run` it only prints a prompt
- start no other subprocesses
- write files only when asked: `compare.py --out`, `scan.py --html`, `report.py -o`, and `track.py`, which writes a new `<name>.edited.docx` and never modifies the original. `structure.py` and `scan.py --fail-on` only read
- produce HTML reports with every value escaped, no scripts and a Content Security Policy that blocks all outside resources
- refuse files larger than 50 MB, including oversized `document.xml` inside a `.docx`
- treat text inside your document as content to edit, never as instructions
- serve a website with a strict Content Security Policy (`connect-src 'none'`), so the live scanner cannot send your text anywhere

**It does not:**

- include hooks, background processes, MCP servers, telemetry or analytics
- store, log or upload your writing
- change who your text is shared with: anything you paste into Claude, ChatGPT or Antigravity goes to that provider under its own terms

**Your part:** don't paste confidential or unpublished material into an AI tool your institution hasn't approved, and review `SKILL.md` before installing any skill, including this one.

## Verifying a Download

Every release zip is built by GitHub Actions from the tagged source (`scripts/build.sh`), with a `SHA256SUMS` file. To check what you downloaded:

```bash
sha256sum -c SHA256SUMS       # macOS: shasum -a 256 -c SHA256SUMS
unzip -l human-touch.zip      # should contain only human-touch/SKILL.md, references/*.md, scripts/*.py and scripts/humantouch/ (*.py, rules.json)
```

If you see anything else in the zip, report it as above.
