#!/usr/bin/env bash
# Cut icon_sheet.png (v2, the owner's pixel sheet approved 2026-12-20) into every game icon:
# UI atlas (96 px cells, step 100), equipment (128), Hell Ember (static + 4-frame flicker), pause/dot/chevron, app icon.
# Usage: ./run.sh [project dir]   (default: the repo root). Needs numpy, scipy, Pillow. Re-import in Godot afterwards.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PROJ="${1:-$HERE/../..}"
uv run -q --with numpy --with scipy --with pillow python -I "$HERE/build.py" "$PROJ"
