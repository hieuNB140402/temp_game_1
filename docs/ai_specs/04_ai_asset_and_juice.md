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

### Per-hero / per-skill sounds (`data/audio.json`)
Character sounds are data, not code. `data/audio.json` has `sounds` (key -> `{file, volumeDb, delayMs, pitchVariance}`), `defaults` and `heroes.<hero_id>` (hero-level events plus `skills.<skill_id>`). `SfxBank.sound_key` resolves an event as: the skill's own entry, then the hero's, then `defaults`; the value is a sound key (a `sounds` entry or a built-in SFX such as `sfx_hit_light`), a list (one picked at random) or `"none"` (silence). `AudioManager` plays it with `play_key(key)`.
- **Skill events:** `start` (the action begins, `player_action_started`), `impact` and `impactCrit` (the hit lands, `player_action_impact`). **Hero events:** `counter`, `parry`, `perfectParry`, `dodge`, `hurt`. Defaults reproduce the old behaviour (a light/heavy hit on impact, parry clang, dodge whoosh...), so nothing changes until a sound is declared.
- **Samurai basic attack (`sk_hellfire_basic`):** `start` = `samurai_basic_attack` (`assets/audio/sfx/heroes/hero_hellfire_samurai/basic_attack.wav`, 0.88 s, converted from the supplied m4a; source in `art_src/audio_src/`), `impact` = `none` so the generic hit does not play over it. The clip starts with the action and its loudest part (0.35 s) lands on the impact (0.33 s); a crit still adds the heavy hit.
- **Adding a sound:** convert with `tools/audio/to_wav.sh <in> <out.wav>` (Godot cannot import m4a/aac), save it under `assets/audio/sfx/heroes/<hero_id>/`, declare it in `sounds`, point `heroes.<hero_id>.skills.<skill_id>.start|impact|impactCrit` at it. Use `delayMs` to line a sound up with a later beat and `pitchVariance` (0..0.5) to vary repeats. `validate_data.py` checks files, keys, hero / skill ids and event names.
- Battle signals carry a skill's display name; `DataManager.get_skill_id_by_name` maps it to the id (names are unique). The hero in battle is `SaveManager` `roster.selectedHeroId`. The SFX pool is 8 players so a ~1 s character sound is not cut by the next effects.

### No circular effects (project rule)
No VFX may be a ring, circle, halo, dome, ground ellipse or round bloom. Use streak sparks, flares (a thin horizontal + vertical sliver: `VfxKit.flare`), slashes and smears, flame tongues / walls (`VfxKit.tongues`), embers, dust, cracks and shards. Replaced: parry rings / halo / glow (-> flares + streaks), counter ground ellipse (-> sparks racing along the ground), shock rings in `BattleJuiceController` (-> streaks / flare; heal = rising green motes), Cinder Brand sigil, Blood Oath rings, Soul Sever ring, Ashen Chains wrap band (-> crossing strokes), Burning Ward dome / rim / ring (-> two flame walls), Naraka Gate's arched top (-> a torii-like lintel), `RigFx` ground seal (-> a fissure of flame stubs) and flame cage (-> a wall behind him and a post at each side). `ClashVfx` / `VfxKit` no longer have ring or circle helpers. Not covered: the baked `vfx_hellfire_eruption` sprite (a pixelfx fireball), the brazier glows in `BattleAtmosphere` (environment) and the old baked 12-frame Oath / Ward atlases (only a fallback for units without a rig).

## Procedural Skill VFX (Hellfire Samurai)
- `SkillVfx.gd` plays one distinct effect per `vfxId` (`vfx_cinder_brand`, `vfx_grudge_slash`, `vfx_blood_oath`, `vfx_soul_sever`, `vfx_ashen_chains`, `vfx_burning_ward`, `vfx_naraka_gate`); `vfx_hellfire_eruption` keeps its sprite atlas and is chained by Naraka Gate. Built from `Polygon2D` / `Line2D` / tweens in `VfxKit.gd` (additive blend, pixel-square embers), no image assets.
- Gotcha: `Polygon2D.polygon` must be built with `VfxKit.poly([x0, y0, x1, y1, ...])`; `PackedVector2Array([1, 2, 3, 4])` with plain numbers yields an empty polygon.
- `BattleJuiceController` routes any id in `SkillVfx.IDS` to `SkillVfx.play`. Self-buff skills (`selfOnly`) emit the VFX at the hero (`from_player = false`).

## Skill Windup Clips (per-skill animation, code-drawn)
- A skill may declare `buffLook` (`blood` | `ward`) so the hero's rig keeps a katana look while its self-buff lasts (BuffLook node + RigFx.LOOKS); see the rig README.
- A skill may define `windupAnim` (a SpriteFrames animation) and `windupMs` (its length). The hero plays that clip in place, then dashes and strikes as usual; the impact and action timeline shift by `windupMs` (`SkillEffects.windup_ms`, `BattleThemeHelper.play_windup_strike`). Counterattacks ignore windups.
- `skill_brand` (Cinder Brand, 12 frames, 1.1 s): dark katana held horizontally, the off-hand wipes along the blade, fire runs to the tip, the blade whips up into the telegraph pose. It is a **2D/3D hybrid** (`art_src/hero_hellfire_samurai/skill_brand_hybrid/`): 2D bodies and arms, with the katana, flames, sparks, glow and swing trail rendered in 3D by `tools/pixel3d/WeaponRig.gd` (the older fully code-drawn version is in `skill_brand/`), because no image/video generation route was available; `SkillVfx.windup_fx` adds sparks timed to frames 4, 6 and 7.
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
- `skill_grudge` (Grudge Slash, 12 frames, 1.07 s): kneel, absorb the hit, crimson blade + rage aura, rise and swing; 2D bodies + 3D layer with the `blood` ramp (`WeaponRig` ramps: `fire`, `blood`; extras: `aura`, `trail`). Plans live next to each clip in `art_src/hero_hellfire_samurai/skill_*_hybrid/`.
- `skill_oath` (Blood Oath, 12 frames, 1.18 s, self-only): raise the blade, blood drips onto it, a blood seal opens, the blade blazes crimson. `WeaponRig` adds `drip` / `drip_from` and `ring` / `ring_center` / `ring_rx` / `ring_ry` keys. Self-only skills with `windupAnim` play the clip in place; the FSM extends the action by `windupMs - 600` (`SkillEffects.timeline_extra_ms`). Cancel the "hurt" tween before playing a clip on a skill that costs HP.
- `skill_ward` (Burning Ward, 12 frames, 1.17 s, self-only): katana upright in guard, a cage of hellfire rises around the hero. `WardRig` (flame columns on a ground ellipse + orbiting embers) renders in two passes: `b%02d.png` (back half, composed behind the 2D body) and `w%02d.png` (front half and katana, composed over it); a plan frame opts in with `ward`, `ward_center`, `ward_rx/ry/h`, `ward_spin`, `orbit*` keys. Before a self-cast clip starts, `UnitActor.return_to_home(duration, false)` cancels pending hurt/return tweens without resetting the pose.

### Cut-out rigs (60 fps)
A unit may ship `rig/rig.json` next to its SpriteFrames (`parts`: texture, z, parent, pivot, origin; `anims`: duration, loop, `tracks` of keyframes or sine waves). `UnitActor` attaches a `RigView` (SubViewport + Sprite2D) when the file exists and plays a rig animation for `set_pose(name)` if it has one, otherwise the SpriteFrames animation. Keyframes are `[t, dx, dy, rot_deg, sx, sy, ease]` with ease `s` smooth, `l` linear, `i` in, `o` out, `b` overshoot (a string may sit anywhere in the array). The rig is evaluated every rendered frame, so no frames are baked; part textures are cut from the 512 cell and the viewport stays 512 (a 256 viewport frays rotated edges).

Rig skill clips: an animation may declare `ramp` (`fire` | `blood`) and `fx` tracks `{param: [[t, value, ease], ...]}` for `RigFx` (`heat` runs the katana shader's heat front hilt -> tip, `flame`, `sparks`, `aura`, `drip`, `seal`, `ward`, `trail`). `UnitActor.set_pose(clip)` plays the rig clip when present, and `windupMs` must equal the clip duration. Procedural `SkillVfx.windup_fx` is limited to camera beats for rig clips. `CutoutRig.play(anim, blend)` blends from the current pose.

All Hellfire Samurai animations, including `skill_eruption` and `defeated`, are rig clips; `defeated` holds its last pose and fades via the actor's modulate tween as before. For a rig clip that replaces a dash-and-strike pose (`skill_eruption`), the damage event fires when `set_pose` is called, so put the slash at the start of the clip.

### Scene wiring rule
A Node-typed `@export` (for example `@export var hero_actor: UnitActor`) assigned in a `.tscn` as `hero_actor = NodePath("../HeroActor")` is only resolved if the node header lists it: `[node name="X" type="Node" parent="." node_paths=PackedStringArray("hero_actor")]`. Without it the property stays null with no error. `BattleJuiceController` (camera shake, hit flash, telegraph outline, VFX anchors) and `BuffLook` rely on this; `BattleHUD` uses `NodePath` exports and `get_node` instead.

Rig clips `parry` (the katana scoops up into an upright block at chest height = contact, then carries on over the head and is held there, burning; steel-blue `spark` ramp, no `heat` track so the katana keeps its look) and `counter` (starts on the raised katana: hold, coil with the spine arched, then ONE overhead chop in ~70 ms with a lunge: rear leg straight and heel up, front knee deeply bent, hips low; wide flame trail). `ThemeHelper._rig_counter` only moves the body (afterimages, lunge) and `UnitActor.adopt_action_tween` lets it own the action tween; `COUNTER_CHOP_SEC` (0.19) and `COUNTER_REACH` live in `BattleThemeHelper`. The clip's impact key sits at 0.26 s, matching `BattleFSM.COUNTER_IMPACT_MS`. A rig clip without a `heat` track never forces the blade shader; any buff / carried look is merged under the clip's own fx. Units without these clips fall back to `parry_dodge` and `strike`.

The katana is a child of the rig's `hand_front` part (fist + hilt) and turns rigidly with it about the wrist, so a swing of any angle never detaches the blade from the hand. The rig `parry` clip is authored against the enemies' art, whose weapons all sit at chest height (140-190 px above the feet) and reach towards the hero: the contact is an upright block at that height, and only after the freeze does the katana rise over the head (a blade held overhead can never touch a chest-high weapon). The counter's smear is drawn from `anims.counter.sweep` in rig.json (blade tip and two inner points sampled every 2.5 ms by `tools/rig/sample_sweep.gd`, run it after `build_rig.py build` whenever the clip changes), so it always hugs the blade. `ClashVfx` (streaks, embers, thin and soft rings via radial `GradientTexture2D`, sweep, dust) animates in real time so sparks fly during the hit-stop. Poses must keep each foot within the leg's reach: `build_rig.py` prints `WARN leg:` for a pose that asks for more (the foot would float). A clip may set `"blend": 0` (hard cut) in `rig_pose.anim(..., blend=0.0)`; `CutoutRig.play` reads it per clip.
