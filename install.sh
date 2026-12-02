#!/usr/bin/env bash
# Human Touch installer: copies the skill into Claude Code, Antigravity and Codex skill folders,
# and builds dist/human-touch.zip for uploading to Claude.ai and ChatGPT.
# Usage:  ./install.sh            (install everywhere + build zip)
#         ./install.sh claude     (only Claude Code)
#         ./install.sh antigravity | codex | zip
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$HERE/skills/human-touch"
TARGET="${1:-all}"

copy_skill () {
  local dest="$1"
  mkdir -p "$dest"
  rm -rf "$dest/human-touch"
  cp -R "$SRC" "$dest/human-touch"
  echo "  ✓ $dest/human-touch"
}

install_claude () {
  echo "Claude Code (use /human-touch):"
  copy_skill "$HOME/.claude/skills"
}

install_antigravity () {
  echo "Antigravity (use /human-touch):"
  copy_skill "$HOME/.gemini/config/skills"          # Antigravity 2.0 app / IDE (global)
  copy_skill "$HOME/.gemini/antigravity/skills"     # older Antigravity builds
  mkdir -p "$HOME/.gemini/antigravity/global_workflows"
  cp "$HERE/antigravity/workflows/human-touch.md" "$HOME/.gemini/antigravity/global_workflows/human-touch.md"
  echo "  ✓ global workflow /human-touch"
}

install_codex () {
  echo "OpenAI Codex (use \$human-touch):"
  copy_skill "$HOME/.agents/skills"
  copy_skill "$HOME/.codex/skills"
}

build_zip () {
  echo "Zip for Claude.ai and ChatGPT upload:"
  mkdir -p "$HERE/dist"
  rm -f "$HERE/dist/human-touch.zip"
  (cd "$HERE/skills" && zip -qr "$HERE/dist/human-touch.zip" human-touch)
  echo "  ✓ $HERE/dist/human-touch.zip"
}

case "$TARGET" in
  claude) install_claude ;;
  antigravity) install_antigravity ;;
  codex) install_codex ;;
  zip) build_zip ;;
  all) install_claude; install_antigravity; install_codex; build_zip ;;
  *) echo "Unknown target: $TARGET"; exit 1 ;;
esac
echo "Done. Restart the app or start a new chat so the skill is picked up."
