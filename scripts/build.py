#!/usr/bin/env python3
"""Builds the release artefacts into dist/ and docs/:
  dist/human-touch.zip         the skill (Claude app, ChatGPT Skills, Antigravity, Claude Code)
  dist/human-touch-plugin.zip  plugin layout for ChatGPT Plugins, Codex and Claude Code (same skill inside)
  docs/assets/rules.js         website copy of the scanner rules, generated from rules.json
  dist/SHA256SUMS              checksums of the zips
The version lives in one place, skills/human-touch/scripts/humantouch/__init__.py. This
script copies it into rules.json, plugin.json, marketplace.json and the website label.
Every file in the zips is stored world-readable (0644, dirs/scripts 0755): uploads with
private (0600) permissions have been reported to fail on some platforms.

Usage: python3 scripts/build.py   (or bash scripts/build.sh). Works on Windows, macOS and Linux.
"""
import hashlib, json, os, re, shutil, sys, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("dist", os.path.join("docs", "downloads"), os.path.join("docs", "assets")):
    os.makedirs(os.path.join(root, d), exist_ok=True)
SKILL = os.path.join(root, "skills", "human-touch")

# --- single version source -------------------------------------------------
init = open(os.path.join(SKILL, "scripts", "humantouch", "__init__.py"), encoding="utf8").read()
VERSION = re.search(r'__version__\s*=\s*"([^"]+)"', init).group(1)

def sync_json(path, setter):
    data = json.load(open(path, encoding="utf8"))
    before = json.dumps(data, sort_keys=True)
    setter(data)
    if json.dumps(data, sort_keys=True) != before:
        open(path, "w", encoding="utf8", newline="\n").write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print("set version", VERSION, "in", os.path.relpath(path, root))

sync_json(os.path.join(SKILL, "scripts", "humantouch", "rules.json"), lambda d: d.__setitem__("version", VERSION))
for manifest in (("plugin.json",), (".claude-plugin", "plugin.json"), (".codex-plugin", "plugin.json")):
    sync_json(os.path.join(root, *manifest), lambda d: d.__setitem__("version", VERSION))
sync_json(os.path.join(root, ".claude-plugin", "marketplace.json"),
          lambda d: [p.__setitem__("version", VERSION) for p in d.get("plugins", [])])
site = os.path.join(root, "docs", "index.html")
html = open(site, encoding="utf8").read()
new = re.sub(r"(ChatGPT · )v\d+\.\d+\.\d+", r"\g<1>v" + VERSION, html)
if new != html:
    open(site, "w", encoding="utf8", newline="\n").write(new)
    print("set version", VERSION, "in docs/index.html")
STAMP = (2026, 1, 1, 0, 0, 0)  # fixed timestamp -> reproducible zips

def add(z, full, arc):
    info = zipfile.ZipInfo(arc, STAMP)
    mode = 0o755 if full.endswith((".py", ".sh")) else 0o644
    info.external_attr = (0o100000 | mode) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    with open(full, "rb") as f:
        z.writestr(info, f.read())

def add_tree(z, src, prefix):
    for r, dirs, files in sorted(os.walk(src)):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for f in sorted(files):
            if f.endswith((".pyc", ".DS_Store")):
                continue
            full = os.path.join(r, f)
            add(z, full, os.path.join(prefix, os.path.relpath(full, src)).replace(os.sep, "/"))

skill_zip = os.path.join(root, "dist", "human-touch.zip")
with zipfile.ZipFile(skill_zip, "w") as z:
    add_tree(z, SKILL, "human-touch")
print("built", skill_zip)

plugin_zip = os.path.join(root, "dist", "human-touch-plugin.zip")
with zipfile.ZipFile(plugin_zip, "w") as z:
    # One archive for ChatGPT (Plugins > Add > New Plugin), Codex and Claude Code:
    # portable plugin.json at the root, plus the Codex and Claude manifests.
    add(z, os.path.join(root, "plugin.json"), "plugin.json")
    add(z, os.path.join(root, "assets", "logo.svg"), "assets/logo.svg")  # listing logo and composer icon
    add(z, os.path.join(root, ".codex-plugin", "plugin.json"), ".codex-plugin/plugin.json")
    add(z, os.path.join(root, ".claude-plugin", "plugin.json"), ".claude-plugin/plugin.json")
    readme = (f"# Human Touch {VERSION}\n\n"
              "Refines academic and professional writing so it reads clearly and naturally in your own voice, "
              "while keeping your meaning, claims, uncertainty, data, citations and technical content intact. "
              "It shows every change with the reason, runs meaning and citation checks, and drafts an AI-use "
              "disclosure for academic work. It is not for evading AI detectors.\n\n"
              "Use: ask for Human Touch by name, or type @human-touch (ChatGPT), $human-touch (Codex) or "
              "/human-touch (Claude Code).\n\n"
              "More: https://github.com/syed-imadulla/Human-Touch\n")
    info = zipfile.ZipInfo("README.md", STAMP)
    info.external_attr = (0o100000 | 0o644) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, readme.encode("utf8"))
    add_tree(z, SKILL, "skills/human-touch")
print("built", plugin_zip)

rules = json.load(open(os.path.join(SKILL, "scripts", "humantouch", "rules.json"), encoding="utf8"))
js = "/* Generated by scripts/build.sh from skills/human-touch/scripts/humantouch/rules.json. Do not edit. */\n"
js += "window.HT_RULES = " + json.dumps(rules, ensure_ascii=False, separators=(",", ":")) + ";\n"
open(os.path.join(root, "docs", "assets", "rules.js"), "w", encoding="utf8", newline="\n").write(js)
print("built docs/assets/rules.js")

with open(os.path.join(root, "dist", "SHA256SUMS"), "w", newline="\n") as f:
    for name in ("human-touch.zip", "human-touch-plugin.zip"):
        h = hashlib.sha256(open(os.path.join(root, "dist", name), "rb").read()).hexdigest()
        f.write(f"{h}  {name}\n")
print("built dist/SHA256SUMS")

for name in ("human-touch.zip", "human-touch-plugin.zip", "SHA256SUMS"):
    shutil.copyfile(os.path.join(root, "dist", name), os.path.join(root, "docs", "downloads", name))
print("copied zips and SHA256SUMS to docs/downloads/")
