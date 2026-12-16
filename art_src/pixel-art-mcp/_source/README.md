# Source of hell_ember_icon / hell_ember_idle
Drawn with the pixel-art-mcp server (drawing calls: draw_grid, draw_path, set_pixels, layers, frames), driven from a small stdio client
(mcpc.py; SERVER path points at the npx cache of @davidkim9/pixel-art-mcp@0.2.0 - adjust it). Palette = samurai sprite colours.
Plain `python3 draw_hell_ember.py` regenerates art_src/pixel-art-mcp/hell_ember_*.png/json.

## Home UI kit
- `draw_home_icons.py`: 18 icons (24x24) as one icon set on the `ui_dark` palette -> `home_icons.png/json` (atlas, 6 columns, padding 2, extrude 1, `icons` name->index).
- `draw_ui_frames.py`: six 24x24 9-slice frames (`panel`, `btn`, `btn_press`, `btn_hot`, `nav_active`, `chip`) -> `ui_frames/*.png`.
- Both copied to `assets/sprites/ui/` (frames as `ui_<name>.png`). In game: `UiKit` (icon atlas + scaled 9-slice boxes), `HomeIconButton`, `CurrencyChip`.
