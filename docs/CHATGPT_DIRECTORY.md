# Publishing Human Touch in the ChatGPT plugin directory

> **Optional.** Submitting requires a verified OpenAI platform organization, and for a personal account verification can involve billing details. Human Touch doesn't need it: Claude Code and Codex users install the plugin free from this repository (`/plugin marketplace add` / `codex plugin marketplace add syed-imadulla/Human-Touch`), with your developer name and updates from GitHub. This guide is here for when a directory listing is worth it.

Listing Human Touch in ChatGPT's official directory fixes the two problems zip uploads can't:

- **Your name shows as the developer.** The directory shows your *verified* identity, not whatever a manifest says.
- **Everyone gets updates.** Publishing a new package version replaces the old one for all users.

Source: [OpenAI, Submit and publish plugins](https://developers.openai.com/plugins/deploy/submission). Requirements change; check that page before you submit.

## 1. One-time setup (you)

- [ ] Sign in at platform.openai.com and open your **organization settings**.
- [ ] Complete **individual verification** so the listing can show "Syed Imadulla". (Business verification would let it show a company name instead.)
- [ ] Make sure you are an organization **owner**, or have the **Apps Management Write** role.

## 2. The package (ready in this repo)

Upload `human-touch-plugin.zip` from the [latest release](https://github.com/syed-imadulla/Human-Touch/releases/latest) (or `dist/` after `python3 scripts/build.py`). It already contains:

| Requirement | Where | Value |
|---|---|---|
| Manifest | `.codex-plugin/plugin.json` (and portable `plugin.json`) | name `human-touch`, semantic version |
| Developer | `author.name` = `interface.developerName` | Syed Imadulla (must match your verified identity) |
| Display name (≤30) | `interface.displayName` | Human Touch |
| Short description (≤30) | `interface.shortDescription` | Cut filler. Keep the facts. |
| Long description (≤4000) | `interface.longDescription` | tasks, intended users, limitations |
| Category | `interface.category` | Productivity |
| Capabilities | `interface.capabilities` | `[]` (skills only) |
| Logo and composer icon | `assets/logo.svg` | square SVG, 120×120 |
| Brand colours | `interface.brandColor`, `brandColorDark` | #1F3A5F, #FFE27A |
| Starter prompts (≤3) | `interface.defaultPrompt` | refine, check citations, write disclosure |
| Website, support, privacy, terms | `interface.*URL` | the project site, GitHub issues, `privacy.html`, `terms.html` |
| Skill | `skills/human-touch/` | SKILL.md, references, scripts |

Skills-only plugins don't need MCP test cases, a demo video or reviewer credentials. `tests/test_v21.py` checks the field limits on every build.

## 3. Submit (you)

1. In the plugins dashboard, create a plugin under your organization and project.
2. Upload `human-touch-plugin.zip` and choose your **verified identity** as the developer.
3. Fix anything the automated checks flag (metadata, skills).
4. Submit for review and complete the policy attestations. Only one review can be active at a time; feedback arrives by email.
5. When approved, choose when to publish.

## 4. Every update after that

1. Bump the version (`skills/human-touch/scripts/humantouch/__init__.py`), add a CHANGELOG entry, run `python3 scripts/build.py`, tag and push as usual.
2. In the dashboard, upload the new `human-touch-plugin.zip` to the **existing** plugin. It gets its own checks and review.
3. Publish it: the new version replaces the old one for everyone who installed from the directory.

Users who uploaded the zip themselves still need to replace it by hand; point them to the directory listing instead.
