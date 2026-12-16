# SPEC 04: DARK FANTASY PIXEL ART ASSET & GAME FEEL (JUICE) GUIDE

## 1. Pixel Art Key-Pose Sprite Rule (Clear State Silhouettes)
- **Pixel Art Key-Pose & SpriteFrames Rule:** Every Hero and Enemy uses crisp **Dark Fantasy Pixel Art** (`TEXTURE_FILTER_NEAREST`) either via a Godot `SpriteFrames` package (`<unit_id>.tres` + atlas PNG, 4+ frames per clip) or **6 distinct static PNG poses** (transparent background, consistent bottom foot anchor):
1. `idle.png` — Balanced ready combat stance, weapon held calmly (breathing simulated via Godot `Tween` Y-scale `1.0 -> 1.03` loop).
2. `telegraph.png` — **Unmistakable wind-up stance**: torso coiled back, knees bent, weapon drawn high overhead or far back with a glowing cue glint on the tip.
3. `strike.png` — **Unmistakable attack impact pose**: deep forward lunge, weapon extended forward with a crisp pixel-art slash arc / energy cleave.
4. `parry_dodge.png` — **Unmistakable defensive stance**: blade/shield raised diagonally in front of torso with a deflection guard spark, or evasive lean-back.
5. `hurt.png` — **Unmistakable recoil pose**: staggered backward, head snapped back, weapon lowered, damaged flash tint.
6. `defeated.png` — **Unmistakable downed pose**: collapsed/kneeling low on the ground line, cloak slumped, weapon dropped flat.

## 2. Responsive Portrait Arena & Deliberate Procedural Motion (Code-Driven)
- **Responsive Arena & Split:** Always derive arena positions from `get_viewport().get_visible_rect().size` (`arena_bottom_y = vp.y * 0.55`, `ground_y = arena_bottom_y - clampf(vp.y * 0.052, 68.0, 120.0)`), centering `Camera2D` at `vp * 0.5`. Never hardcode `1080` or `1920` world coordinates in battle scripts.
- **Hero Attack Dash:** Tween Hero `position.x` toward target in `0.20s` (`TRANS_EXPO`, `EASE_OUT`) after brief `0.14s` `telegraph` wind-up, swap to `strike.png` right at impact (`0.34s`), trigger hit-stop, then tween back in `0.28s`.
- **Enemy Telegraph Approach -> Strike Frame:** At `telegraphCueMs`, Enemy enters `telegraph.png` (gold/red outline) and rushes across to melee clash range in front of Hero over `time_to_impact_ms - active_lead_ms`, then snaps into `strike.png` right when `enemy_strike_frame_started` opens the Parry/Dodge window. After the combo ends, Enemy returns smoothly to home position in `0.28s`.
- **Hit-Stop:** On Parry, Counterattack, or Critical Hit, set `Engine.time_scale = 0.05` for `0.06s` using `get_tree().create_timer(0.06, true, false, true)` (`ignore_time_scale = true`), then restore `1.0`.
- **Screen Shake:** `Camera2D` offset noise decaying over `0.15s` (Light: 6px for normal hit, Heavy: 16px for Counterattack / Guard Break).
- **Shaders (`.gdshader`):**
  - `hit_flash.gdshader`: Uniform `flash_amount` (`0.0 -> 1.0` white flash for `0.08s` on damage).
  - `telegraph_glow.gdshader`: White/Gold outline (`#FFE98A`) for parryable attacks; bright Red outline (`#FF2A3B`) for `canParry == false`.
- **Particles:** Use `GPUParticles2D` bursts for Parry sparks (gold) and Guard Break shards (cyan/white).

## 3. Mandatory Audio Cues (Readability for Timing)
Every enemy hit MUST sync SFX with `telegraphCueMs` and `impactTimeMs`:
- `sfx_cue_parryable.wav` (sharp metallic glint)
- `sfx_cue_unblockable.wav` (low warning horn/buzz)
- `sfx_parry_clang.wav` (crisp sword clash on Parry)
- `sfx_dodge_whoosh.wav` (fast air swoosh on Dodge)
- `sfx_guard_break.wav` (glass/armor shatter on Break)

## Procedural Skill VFX (Hellfire Samurai)
- `SkillVfx.gd` plays one distinct effect per `vfxId` (`vfx_cinder_brand`, `vfx_grudge_slash`, `vfx_blood_oath`, `vfx_soul_sever`, `vfx_ashen_chains`, `vfx_burning_ward`, `vfx_naraka_gate`); `vfx_hellfire_eruption` keeps its sprite atlas and is chained by Naraka Gate. Built from `Polygon2D` / `Line2D` / tweens in `VfxKit.gd` (additive blend, pixel-square embers), no image assets.
- Gotcha: `Polygon2D.polygon` must be built with `VfxKit.poly([x0, y0, x1, y1, ...])`; `PackedVector2Array([1, 2, 3, 4])` with plain numbers yields an empty polygon.
- `BattleJuiceController` routes any id in `SkillVfx.IDS` to `SkillVfx.play`. Self-buff skills (`selfOnly`) emit the VFX at the hero (`from_player = false`).

## Skill Windup Clips (per-skill animation, code-drawn)
- A skill may define `windupAnim` (a SpriteFrames animation) and `windupMs` (its length). The hero plays that clip in place, then dashes and strikes as usual; the impact and action timeline shift by `windupMs` (`SkillEffects.windup_ms`, `BattleThemeHelper.play_windup_strike`). Counterattacks ignore windups.
- `skill_brand` (Cinder Brand, 12 frames, 1.1 s): dark katana held horizontally, the off-hand wipes along the blade, fire runs to the tip, the blade whips up into the telegraph pose. It is **code-drawn** (`art_src/hero_hellfire_samurai/skill_brand/build_frames.py`), because no image/video generation route was available; `SkillVfx.windup_fx` adds sparks timed to frames 4, 6 and 7.
- New clips follow the same recipe: end on the first pose of the next clip (here cell 4 = start of `strike`), keep feet at the shared ground line and the 512x512 cell with offset (-256, -488).

## Hell Ember Icon (pixel-art-mcp)
- `assets/sprites/items/icon_hell_ember.png` (static 32x32) and `icon_hell_ember_idle.png` (4-frame flicker sheet) were drawn with the pixel-art-mcp server on the samurai's 11-colour palette; the editable source is `art_src/pixel-art-mcp/` (`_source/draw_hell_ember.py`).
- `scenes/ui/EmberIcon.gd` (`EmberIcon`) plays the sheet; it currently sits beside the Hell Ember balance in `SkillTreePopup`. Use it anywhere the currency is shown.

## Home UI Kit (pixel-art-mcp)
- `assets/sprites/ui/home_icons.png` (18 icons, 24x24 cells at origin 2 / step 26, order in `UiKit.ICON_NAMES`) and six 9-slice frames `ui_panel/btn/btn_press/btn_hot/nav_active/chip.png` were drawn with pixel-art-mcp on the 29-colour `ui_dark` palette; sources in `art_src/pixel-art-mcp/_source/`.
- Show icons at multiples of 24 px (48/72/96) so pixels stay square; `UiKit.frame_box()` upscales the 9-slice frames 3x with nearest filtering so borders match. Layout constants `UiKit.TOP_H` / `UiKit.NAV_H` define the home chrome heights.

## Hub Tabs & Popups UI (pixel theme)
- `UiKit.build_theme()` is assigned to `MainHome.theme`, so every tab, popup and modal inherits framed buttons, gold-bevel panels, ember progress bars and outlined cream labels. Scene-level `theme_override_styles/panel` overrides were removed so the theme applies.
- Icons added to the atlas (indices 18-28): `heart, shield, lock, armor, ring, talisman, chest_gold, bolt, close, check, stone`. Helpers: `UiKit.currency_icon(id, px)` (Hell Ember returns the animated `EmberIcon`) and `UiKit.setup_popup(card, title)` (card shrinks to its content, gold title).
- Tabs: Hero & Gear (`HeroShowcase` podium + stat icons, lock icon on locked heroes, `ItemSlot` slot silhouettes and rarity-tinted frames), Shop (chest cards with pity bar, currency-icon cost buttons, last-pull panel), Modes (`ModesTab`) and Talents (`TalentsTab`, includes the Skill Tree entry) built from `InfoCard` + `TabHeader`.
- Popups: Daily Login is a 7-tile reward grid, Quests/Ads rows show currency icons, AFK shows the golden chest.
