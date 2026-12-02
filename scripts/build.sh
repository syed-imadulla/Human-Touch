#!/usr/bin/env bash
# Builds human-touch.zip (skill upload) and human-touch-plugin.zip (ChatGPT/Claude plugin upload)
# into dist/ and docs/downloads/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/dist" "$ROOT/docs/downloads"
python3 - "$ROOT" <<'EOF'
import os, sys, zipfile
root = sys.argv[1]

def add_tree(z, src, prefix):
    for r, _, files in os.walk(src):
        for f in sorted(files):
            if f.endswith((".pyc", ".DS_Store")) or "__pycache__" in r:
                continue
            full = os.path.join(r, f)
            rel = os.path.relpath(full, src)
            z.write(full, os.path.join(prefix, rel))

skill_zip = os.path.join(root, "dist", "human-touch.zip")
with zipfile.ZipFile(skill_zip, "w", zipfile.ZIP_DEFLATED) as z:
    add_tree(z, os.path.join(root, "skills", "human-touch"), "human-touch")
print("built", skill_zip)

plugin_zip = os.path.join(root, "dist", "human-touch-plugin.zip")
with zipfile.ZipFile(plugin_zip, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(root, ".claude-plugin", "plugin.json"), ".claude-plugin/plugin.json")
    add_tree(z, os.path.join(root, "skills", "human-touch"), "skills/human-touch")
print("built", plugin_zip)
EOF
cp "$ROOT/dist/human-touch.zip" "$ROOT/docs/downloads/human-touch.zip"
cp "$ROOT/dist/human-touch-plugin.zip" "$ROOT/docs/downloads/human-touch-plugin.zip"
echo "copied zips to docs/downloads/"
