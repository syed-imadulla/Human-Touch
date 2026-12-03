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

# Remove a copy left by an older installer in a legacy folder, so the skill isn't listed twice.
remove_old () {
  if [ -f "$1/human-touch/SKILL.md" ]; then
    rm -rf -- "$1/human-touch"
    echo "  removed old duplicate: $1/human-touch"
  fi
}

install_antigravity () {
  echo "Antigravity app, IDE and CLI (use /human-touch):"
  copy_skill "$HOME/.gemini/config/skills"          # global folder shared by the app, IDE and CLI
  remove_old "$HOME/.gemini/antigravity/skills"     # legacy folder, also read by the IDE: duplicate
}

install_codex () {
  echo "OpenAI Codex (use \$human-touch):"
  copy_skill "$HOME/.agents/skills"                 # Codex user skills folder
  remove_old "$HOME/.codex/skills"                  # older folder: would show the skill twice
}

build_zip () {
  echo "Zip for Claude.ai and ChatGPT upload:"
  bash "$HERE/scripts/build.sh"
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
