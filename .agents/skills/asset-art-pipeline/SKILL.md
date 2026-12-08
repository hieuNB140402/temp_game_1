---
name: asset-art-pipeline
description: >-
  Generate and post-process Dark Fantasy Pixel Art 2D game assets for Blade Pulse:
  distinct 6-pose character and enemy sprites (idle, telegraph, strike, parry_dodge, hurt, defeated),
  1080x1920-baseline adaptive portrait pixel-art battle/home backgrounds, and pixel equipment/item icons.
  Use when creating, updating, or aligning visual sprites, backgrounds, or UI icons.
---

# Blade Pulse — Dark Fantasy Asset Pipeline

Use this skill whenever you need to create or refine 2D art assets for **Blade Pulse** (`res://assets/sprites/`).

## Core Rules
1. **Key-Pose Pixel Art Only (No Sprite Sheets):** Every Hero and Enemy uses **6 distinct Pixel Art PNG poses** (`idle.png`, `telegraph.png`, `strike.png`, `parry_dodge.png`, `hurt.png`, `defeated.png`) rendered with nearest-neighbor scaling (`TEXTURE_FILTER_NEAREST`) per `docs/ai_specs/04_ai_asset_and_juice.md`.
2. **Dark Fantasy Pixel Style Consistency:** Always read [dark_fantasy_style_guide.md](./references/dark_fantasy_style_guide.md) before generating sprites. Every pose MUST change silhouette clearly (coiled wind-up for `telegraph`, forward lunge + slash arc for `strike`, raised guard for `parry_dodge`, staggered lean for `hurt`, downed on ground for `defeated`).
3. **Clean Chroma Backdrop for Sprites/Icons:** When generating sprites or item icons, always request a **flat solid bright green (`#00FF00`) or magenta (`#FF00FF`) background with zero floor shadows or smoke touching the background** so [process_sprite.py](./scripts/process_sprite.py) can produce crisp alpha transparency.
4. **Foot-Anchor Alignment:** All 6 poses of a character MUST share the same canvas size and ground-line anchor (`--anchor-bottom`) so swapping poses during attacks/parries never jitters vertically.

## Workflow: 6-Pose Character / Enemy
1. Review [dark_fantasy_style_guide.md](./references/dark_fantasy_style_guide.md) for palette, lighting, silhouette, and facing rules (Heroes face **right**, Enemies face **left**).
2. Generate `idle.png` first using the `image-generator` subagent. Save raw output to a staging folder (e.g., `assets/sprites/_raw/<unit_id>/`).
3. Generate the remaining 5 poses (`telegraph`, `strike`, `parry_dodge`, `hurt`, `defeated`) by passing `idle.png` as visual reference to `image-generator` so armor, proportions, weapon, and lighting stay consistent.
4. Post-process the folder into transparent, foot-aligned PNGs:
   ```powershell
   python .agents/skills/asset-art-pipeline/scripts/process_sprite.py `
     --input assets/sprites/_raw/<unit_id> `
     --output assets/sprites/units/<unit_id> `
     --mode sprite `
     --size 512x512 `
     --pad-bottom 28 `
     --key-color auto
   ```
5. Inspect the resulting PNGs with `read_file` to verify clean cutouts, zero background halo, and consistent foot line across all 6 poses.

## Workflow: Equipment & Item Icons
1. Generate 1:1 square icon on a flat solid chroma backdrop (`#00FF00` or `#FF00FF`), centered, bold Dark Fantasy silhouette, rarity-coded glow only inside the object (not spilling onto the chroma backdrop).
2. Post-process into centered `256x256` transparent PNG:
   ```powershell
   python .agents/skills/asset-art-pipeline/scripts/process_sprite.py `
     --input assets/sprites/_raw/items `
     --output assets/sprites/items `
     --mode icon `
     --size 256x256 `
     --key-color auto
   ```

## Workflow: Adaptive Portrait Backgrounds (9:16 Reference, `expand`-Safe)
1. Generate vertical portrait artwork (`1080x1920` baseline) with **upper 55% framing the battle arena floor + Gothic/Dark Fantasy backdrop** (safe horizontal center composition so wider/taller portrait devices crop cleanly with `STRETCH_KEEP_ASPECT_COVERED`) and **lower 45% dark, low-contrast atmospheric vignette** so the thumb HUD (Skills / DODGE / PARRY buttons) remains highly readable across any portrait device aspect ratio.
2. Resize/crop cleanly to the `1080x1920` reference canvas (no transparency removal):
   ```powershell
   python .agents/skills/asset-art-pipeline/scripts/process_sprite.py `
     --input assets/sprites/_raw/backgrounds `
     --output assets/sprites/backgrounds `
     --mode background `
     --size 1080x1920
   ```

## Validation Checklist
- All 6 pose filenames match exactly: `idle.png`, `telegraph.png`, `strike.png`, `parry_dodge.png`, `hurt.png`, `defeated.png`.
- All sprite/icon PNGs are RGBA with transparent outer edges (`alpha == 0` at corners).
- No raw `_raw/` temporary images are referenced in `res://data/*.json` or `.tscn` scenes.
