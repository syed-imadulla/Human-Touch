#!/usr/bin/env bash
# Builds the release artefacts. The work is done by scripts/build.py (also runnable directly,
# including on Windows: py scripts\build.py).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$(command -v python3 || command -v python || command -v py)"
exec "$PY" "$ROOT/scripts/build.py"
