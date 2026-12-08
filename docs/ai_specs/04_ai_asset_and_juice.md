# SPEC 04: DARK FANTASY PIXEL ART ASSET & GAME FEEL (JUICE) GUIDE

## 1. Pixel Art Key-Pose Sprite Rule (Clear State Silhouettes)
Every Hero and Enemy uses crisp **Dark Fantasy Pixel Art** (`TEXTURE_FILTER_NEAREST`, no blurry anti-aliased filtering) across **6 distinct static PNG poses** (transparent background, consistent bottom foot anchor):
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
