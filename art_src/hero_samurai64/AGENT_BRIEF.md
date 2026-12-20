# Brief for a skill agent (64 x 64 samurai, x1.5)

You make ONE skill of the Hellfire Samurai for the owner's game **Blade Pulse** (Godot 4.7.2, portrait 1080 x 1920, dark-fantasy pixel art,
turn-based combat with real-time parry/dodge). The hero is the 64 x 64 chibi samurai cut-out rig drawn at x1.5: G = 6 rig px per art px,
display 0.8271, so **one art pixel = 4.963 pt** on the 1080-wide screen. You build the skill's own rig clip and its pixel effects in YOUR OWN copy
of the game, record a demo, and report. Several agents work at the same time on other skills: touch only your own files.

## What the owner wants (from their feedback on the approved skills)

- **Big, flashy effects** ("hoành tráng"): they asked to double the size of the sword-qi X and of the opened cut. Err on big.
- **Pixel art on the samurai's grid only**: every effect pixel is 4.963 pt (FxFlip / FxLayers `px` 4.963), binary alpha, hard edges.
  No soft glow, no blur, no additive soft particles, no smooth gradients. The owner hates anything blurred ("nhòe").
- **Circles and crescents are allowed** since 2026-12-20 (the owner lifted the old rule). Keep the approved effects as they are.
- Each effect must mean what the skill does (no decorative spikes or shapes).
- Fire that looks real: tall tongues, wide white-hot root, wavering red tips that tear off and rise (see `ground()` in `fx/make_rush_fx.py`).
- Motion: strong anticipation, a straight arm on draws, the blade never through the floor, the direction of the slash matches its effect
  (on Địa Ngục Xung Kích they rejected a swing that read as "from below" and asked for a level cut).
- The samurai stays readable: effects must not bury him or the enemy for long.
- **Scabbard and katana are one line until the draw** (owner, on Nghịch Lân Phản Trảm): while the blade is in, the scabbard moves with the
  katana (rotate the scabbard with the hilt in the sheathed keys) so the steel never looks like it spills out of the side; the draw comes out
  along the scabbard's line, and only once the draw has started does the scabbard stop and stay put.

Study the approved skills before you start (open the GIFs and key-frame sheets in `build/demo/samurai64_skills/`):
- Huyết Hỏa Đao Khí: clip `skill_wave` in `rig/tools/build_rig64.py`, effects `fx/make_qi_fx.py`, timing in the demo copy's `KarmaVfxEx.gd` (`_wave`).
- Địa Ngục Xung Kích: clip `skill_rush`, effects `fx/make_rush_fx.py`, motion `SkillMotion._pierce` + `DashTrail.gd` + `UnitGhost.crisp`.
- Thiên Hỏa Phần Thành: clip `rig/tools/clips/pyre.py`, effects `fx/make_pyre_fx.py` (layers with `shake` / `shakeT`, five eruptions).

## Your workspace and the isolation rules

Paths: project root `P=/home/hieunb/Android/Game/temp_game_1`, sources `$P/art_src/hero_samurai64`, scratch `S=/tmp/claude-1000/s/884660126822/scratchpad`.
Your agent folder is `$S/ag_<skill>`: the game copy is `$S/ag_<skill>/game`, put captures and temp files in `$S/ag_<skill>/out`.

- Your rig clip: `rig/tools/wip/<skill>.py`. It runs inside `anims()` of `build_rig64.py` with all its helpers and locals
  (`A, clip, cut, merge, READY, HID, REST, BLADE_Z, crouch, wide, low, lunge, ...`); set `A["skill_<x>"] = clip([...], ...)`;
  you may append to `SMEARS` / `QI`. Build only with your clip added:
  `cd rig/tools && rm -rf $S/ag_<skill>/rig && RIG_EXTRA_CLIPS=$PWD/wip/<skill>.py $PY build_rig64.py ../../source $S/ag_<skill>/rig 6`
  then install: `R=$S/ag_<skill>/game/assets/sprites/units/hero_hellfire_samurai/rig; rm -rf $R; mkdir -p $R; cp $S/ag_<skill>/rig/* $R/; rm -f $R/qi.json`.
- Your effects generator: `fx/make_<skill>_fx.py` (`from fxkit import ...`; do not edit `fxkit.py`, copy a helper into your script if you need a
  variant). It writes FxFlip sheets `assets/sprites/vfx/karma/<skill>64_*/sheet.png + sheet.json` into YOUR game copy and prints the layers JSON.
- Game code and data changes go ONLY into your game copy (`scenes/`, `data/`, `tools/`).
- Never edit: anything in the real project except your own new files under `art_src/hero_samurai64` (and the deliverables below);
  `build_rig64.py`, `rig/tools/clips/` (approved clips), `fxkit.py`, the other `fx/make_*_fx.py`, other agents' files, `$S/demo_shogun` and `$S/integ` (the integration copies), your own `base/`, `~/pixelfx`.
- Do not change balance numbers (damage, AP, hits, stacks). Timing fields (`impactMs`, `stayMs`, `behindPx`...) are fine; report them.
- Each `.gd` stays at or under 300 lines; strict-typed GDScript; prefer data in `skills.json` / `karma_fx.json`. UI text English, no apostrophes.
- Do not commit. Do not stop programs you did not start (the owner's Godot editor and Blender are open). Run one Godot at a time.

## Tools

- Python: `PY="/tmp/claude-1000/s/521384565402/scratchpad/venv/bin/python -I"` (numpy, Pillow); pipe output through
  `| grep -v "sys.prefix\|sys.exec_prefix"` (the exit code is then 1 even on success).
- Clip check without Godot: `$PY $S/tools/wave_check.py <rig/tools dir> ../../source <rig out dir> <out.png> <clip> t1 t2 ...` renders the clip
  at those times x3 (run it from `rig/tools`, with `RIG_EXTRA_CLIPS` set as for the build).
- Godot `G=~/Downloads/Godot_v4.7.2-stable_linux.x86_64`, always under a memory cap:
  - import: `timeout 400 systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 $G --headless --path <game> --import`
    (grep the log for `SCRIPT ERROR` / `Parse Error`);
  - capture: `cd <game> && VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 900 systemd-run --user --scope -q -p MemoryMax=3G
    -p MemorySwapMax=0 xvfb-run -a -s "-screen 0 1400x1600x24" $G --path . --resolution 540x960 --fixed-fps 30 -s tools/rig/shogun_shot.gd -- <shots dir> <skill id>`
    gives 60 frames `<id>_000.png ...` at 30 fps (540 x 960; the battle area is the crop (0, 200, 540, 610)); the log says `<id> cast true`.
- Look at every picture you make (Read tool) and judge it by eye at game size. Numbers are not enough.

## How the battle plays a skill

- `BattleFSM.PLAYER_IMPACT_MS` 340 ms + `SkillEffects.timeline_extra_ms(skill)` (the `impactMs` field) = the impact; damage resolves once per
  impact (`hits` multiplies the multiplier; one damage number).
- `BattleHUD` dispatch: `selfOnly` -> `BattleThemeHelper.play_self_cast` (and `KarmaVfxEx.start_self`); `windupMs > 0` -> a windup strike;
  otherwise `SkillMotion.play` (motions `stay`, `lunge`, `pierce`, `shadow_step`, `execute`; `stay` uses `stayMs`).
- `KarmaVfxEx.start` runs at the start of the action: `FxLayers.play` for the data layers, then the skill's procedural effects.
  `KarmaVfx.play` runs at the impact (through `SkillVfx`).
- `data/karma_fx.json`: `layers[vfxId]` = list of `{fx, anchor (enemy_chest, enemy_ground, hero_chest, hero_ground, blade_hand, blade_tip),
  dx, dy, t (s from the action start), px, z, to, to_dx, to_dy, travel, loop, flip, rot, speed}`; `drop[vfxId]` = names of the old procedural
  parts the layers replace (`FxLayers.dropped`). The layers there now for your skill come from the OLD HD hero (4 px pixelfx): replace them.
- Rig clip language (header of `build_rig64.py`, `cut()`, `merge()`, `clip()`): keys `(t, pose, ease)`; `kat` = blade angle as authored
  (0 forward, -90 up, 90 down, sheathed 154; numbers are unwrapped, so the numbers decide which way it turns); `reach` = straight arm at a
  world angle; `two` = two hands; `HID` = sheathed (blade scale 0); `"blade": (sx, sy)` scales the blade from the tsuba (a draw that grows
  out towards us); `slide` = hilt pulled out of the scabbard; `feet`; `fx={flame, sparks, heat}` tracks (the blade's pixel fire);
  `SMEARS.append((clip, t0, t1, sweep))` bakes a pixel slash smear.

## Deliverables of each round

- `build/demo/samurai64_skills/<n>_<slug>.gif` (real speed: 33 ms a frame, crop (0, 200, 540, 610), enough frames to see him home),
  `<n>b_<slug>_cham.gif` (80 ms a frame), `<n>c_<slug>_khung.png` (3 x 3 labelled key frames, labels in Vietnamese without diacritics, like
  the existing sheets). Add `_v2`, `_v3` to the names in later rounds and delete the older round's three files.
- Backup: `build/demo/samurai64_skills/backup/<skill>_v<k>/` (your changed `.gd` and json files and your sheets).
- Patch: `art_src/hero_samurai64/patches/<skill>.patch` = `cd $S/ag_<skill> && diff -ruN -x '*.import' base/<dir> game/<dir>` for
  `scenes data tools` (redo it each round), so the integrator can merge your work with the others'. (The first three agents had no `base/`
  folder and diffed against `$S/demo_shogun`; keep doing that if your folder has no `base/`.)
- Your final message (the report): the sequence with times, the effects, every changed file (code, data, new sheets), the deliverable
  paths, what you could not check, and any question for the owner. Factual and short. Do not claim the owner approved anything.

After the demo, stop and report. Changes from the owner will come back to you as a message; continue from where you are.
