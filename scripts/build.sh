#!/usr/bin/env bash
# Builds human-touch.zip (for Claude app + ChatGPT upload) into dist/ and docs/downloads/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/dist" "$ROOT/docs/downloads"
python3 - "$ROOT" <<'EOF'
import os, sys, zipfile
root = sys.argv[1]
out = os.path.join(root, "dist", "human-touch.zip")
os.chdir(os.path.join(root, "skills"))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, files in os.walk("human-touch"):
        for f in sorted(files):
            if f.endswith((".pyc", ".DS_Store")) or "__pycache__" in r:
                continue
            z.write(os.path.join(r, f))
print("built", out)
EOF
cp "$ROOT/dist/human-touch.zip" "$ROOT/docs/downloads/human-touch.zip"
echo "copied to docs/downloads/human-touch.zip"
