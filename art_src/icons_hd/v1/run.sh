#!/usr/bin/env bash
# ARCHIVED: v1 sheet (HD, framed cells), replaced by the v2 pixel sheet on 2026-12-20.
# Cut icon_sheet.png into the game's icons: UI atlas (96 px cells), equipment (128), Hell Ember, pause/dot/chevron, app icon.
# Run from this folder. Then open Godot (or `godot --headless --path ../.. --import`) to re-import.
set -e
cd "$(dirname "$0")"
R="uv run -q --with numpy --with pillow python"
$R ui.py 13 50 >/dev/null   # 32 UI icons (chest_gold is redone by gold.py)
$R gold.py                  # golden chest = plain chest with gold bands
$R eq.py 9 44 >/dev/null    # 16 equipment icons
$R build.py                 # write assets/sprites/...
rm -f ui.pkl eq.pkl ui_preview.png eq_preview.png cg2.png review.png
