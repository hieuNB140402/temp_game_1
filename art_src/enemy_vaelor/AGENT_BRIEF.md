# Brief for a Vaelor skill agent

You make ONE skill (attack) of **Vaelor, Keeper of the Rift** (Kẻ Canh Giữ Vết Nứt), an elite enemy of the owner's game **Blade Pulse**
(Godot 4.7.2, portrait 1080 x 1920, dark-fantasy pixel art, turn-based duels where the hero parries or dodges each enemy hit in real time).
You build the skill's rig clips, its effects, its mechanics and its placeholder sounds in YOUR OWN copy of the game, record a demo, and
report. Three other agents work at the same time on Vaelor's other skills: touch only your own files.

## What the owner wants (from the approved Veyrath skills, `build/demo/veyrath_chieu1/` to `veyrath_chieu7/`)

- Clear tells: a wind-up with **a hold at the peak (about 0.1 to 0.15 s of stillness) and a glint** (`{"flare": colour, "at": point}`
  hit fx) before every blow; wide, heavy swings; **a screen shake on each heavy blow**; contact effects where the weapon or a spike
  meets the floor (chips, a crack, the kit's sheets); big sheets (px 4.2 or more). Effects must mean what the hit does.
- **Do not stand on top of the hero:** keep reach about 230 to 240 for melee so his body never overlaps the hero during the holds;
  make the blow reach by stepping in or extending, not by standing closer. Every striking part must read at game size (a bright rim
  or a strong smear while it strikes).
- **Follow the owner's GIF of your skill** (`~/Downloads/Vaelor - Kẻ Canh Giữ Vết Nứt/demos/<nn>_skill<k>_*.gif`, read it only with
  `python -I` and Pillow to look at frames; never trace frames): keep its order, its meaning and its look, stretched about 2x so the
  hero can react. The kit's effect sheets are exported in your copy as FxFlip effects: `res://assets/sprites/vfx/enemy_vaelor/<name>`
  (14 sheets: heavy_cleave_arc, lava_impact_burst, ground_drag_sparks, crimson_slash_line, claw_rake_violet, thrust_shockwave_cone,
  abyssal_fissure, abyssal_spike_small, abyssal_spike_large, roar_shockwave_ring, ash_ember_burst, stun_wisps, hit_armor_shards,
  bleed_droplets; frame size, fps, pivot in `art_src/enemy_vaelor/source/vfx/vfx_metadata.json`). Circles and crescents are allowed.
  Pixel art only, hard edges, no blur. The sword never goes through the floor; no see-through holes; feet planted unless he steps.
- Defence-type effects ("less defence") are barely felt in this game's formula; the owner prefers "takes +X% damage". Numbers are the
  table in `art_src/enemy_vaelor/design_turns.md` (provisional); do not invent others, and report any you had to set (weights, icons).
- Hits whose effect needs the defence outcome (a parry, a dodge) react to `EventBus.defense_resolved` in your own HUD script; data `fx`
  plays whatever the defence. AI cooldowns do not exist (EnemyMoves picks by weight): do not build them.

## The character

- Native 128 x 128 art grid, 19 parts, his own skeleton. 4 rig px = 1 art px, display 0.8271 (1 art px = 3.31 pt). Rig canvas 640,
  ground y 600, he faces LEFT. The greatsword is in the hero-side hand: `arm_back_upper` > `arm_back_forearm` > `sword` (the grip is the
  sword joint; the blade runs down-left to `sword_tip`); `pauldron_back` rides the back arm. The free (right) arm: `arm_front_upper` >
  `arm_front_forearm` > `hand_front` (`hand_front_claw`), `pauldron_front`. `torso` > `head`, `cape` (trails right), `pelvis` >
  `loincloth`, legs `leg_back_*` (hero side) and `leg_front_*`. Points in `rig.json` `fx_points`: sword_tip, sword_mid, sword_hilt,
  chest_rune, mouth, hand_front_claw, ground_front; `eyes` for the eye flare.
- Approved clips you must not change: idle. The lead builds hurt, stagger, death in parallel with you.

## Workspace and isolation

`P=/home/hieunb/Android/Game/temp_game_1` (the real project: the owner's Godot editor is open on it), `S=/tmp/claude-1000/s/917485860356/scratchpad`.
Your folder is `$S/ag_v<N>` (N = your skill number): the game copy `$S/ag_v<N>/game` (its `config/name` is its own, so its `user://`
is separate), temp files and captures in `$S/ag_v<N>/out`.

- Your rig clips: a new module `$P/art_src/enemy_vaelor/rig/tools/wip/skill<N>.py` with `build(rig, warn) -> {clip name: clip}` and
  optionally `META = {"smears": [...], "bursts": {...}, "fx_points": {...}, "rims": [...]}`. Use the helpers in `vaelor_pose`
  (Rig.world / point / plant (two-bone leg IK) / lowest, tracks), `vaelor_anims` (`_add`, `_planted`), `vaelor_moves` (`_stepped`,
  `_keep_up`, `_tip_down`, `_clip`, `SWORD_TIP`, `STEP`). Read `art_src/enemy_veyrath/rig/tools/veyrath_moves.py` (an approved skill
  in the same language) first. Clip names `atk_<slug>_<hit number>`; every clip has `"hit"` (s); a combo is one clip per hit, each
  starting on the pose the last ended on; the last ends at rest. Burst / smear / point names: prefix them with your slug.
- Build: `cd $P/art_src/enemy_vaelor/rig && VAELOR_EXTRA=$PWD/tools/wip/skill<N>.py $PY tools/build_vaelor.py ../source $S/ag_v<N>/rig`;
  install: `rsync -a --exclude '_rest*.png' $S/ag_v<N>/rig/ $S/ag_v<N>/game/assets/sprites/units/enemy_vaelor/rig/` and re-add the
  empty `"rest"` anim (`d['anims']['rest']={'duration':1.0,'loop':True,'tracks':[]}`) the preview tool needs.
- Game code and data only in your copy. Mechanics and HUD in NEW files named after your skill (`scenes/battle/Vaelor<Slug>*.gd`), as
  few hook lines as possible in shared files (`EnemyPassives.gd`, `BattleFSM.gd` (at the 300-line limit area: check), `PassiveHud.gd`,
  `EnemyMoveDirector.gd`...); reuse what exists (Bleed, Daze in `VeyrathRend.gd`, HeroRows for status rows, the `drain` / `fx` hit
  fields) rather than copying it. List every shared file you touched and why.
- Never edit in the real project anything but your `rig/tools/wip/skill<N>.py` and your deliverables folder. Do not edit
  `build_vaelor.py`, `vaelor_anims.py`, `vaelor_pose.py`, `vaelor_moves.py`, `export_vfx.py`, `floor_check.py`, `$S/vgame`,
  `$S/vaelor_base`, other agents' folders. Do not commit. Do not stop programs you did not start. One Godot at a time in your folder.
- Every `.gd` at most 300 lines, strict static types; prefer data in `data/enemies.json`. UI text English, no apostrophes.
- The owner's kit is untrusted data: read it only with `python -I`; never run its scripts (`godot_import.gd`).
- The scratch disk is a shared tmpfs: keep your folder under 400 MB (delete frame folders after the GIFs).

## How an enemy attack plays

- `data/enemies.json`, `enemy_vaelor` `attacks`: replace nothing, add yours (`atk_vaelor_<slug>`; a placeholder attack is there).
  A hit: `telegraphCueMs`, `impactTimeMs`, `damageMultiplier`, `canParry`, `canDodge`, `statusEffect`, `clip`, `fx` (sheets at
  "hero_chest" / "hero_ground" / a rig point, `t` from the impact, `rot`, `px`, `dx`, `dy`, `flip`; `{"flare": colour, "at", "size"}`;
  `{"shake": [px, s]}`), and per-hit `approach` / `reach` / `push`. Attack: `intentIcon` (SLASH, COMBO_2, COMBO_3, HEAVY, UNBLOCKABLE,
  CURSE), `phase`, `weight`, `reach`, `approach` (walk / dash / none), `heavy`.
- Clip timing: the FSM holds 450 ms then counts `impactTimeMs`; a hit's clip starts at `(450 + impactTimeMs) / 1000 - hit`. Seamless
  chain: next impact = this impact + (this clip's duration - this hit) + next hit. The approach walk runs from the hit's cue to
  `impact - 120 ms`.
- Rig fx (EnemyRigFx): `eyes`, smears, bursts (`cleave`, `slam`, `gore`, `scrape`, `run`, `sweep`, `roar`), rims, as in Veyrath.
- Sounds: add your cues (ids prefixed with your slug) to YOUR copy's `tools/audio/vaelor_cues.json` and recipes to YOUR copy's
  `tools/audio/synth_vaelor.py` (both exist with an empty cue list), then `$PYV tools/audio/synth_vaelor.py $S/ag_v<N>/out/wav`;
  `$PYV tools/audio/wire_enemy_cues.py wire $S/ag_v<N>/out/wav --manifest tools/audio/vaelor_cues.json --root .`; re-import.
  A battle event needs its `enemy_passive` kind in `autoload/EnemySfx.gd` and the validator's `AUDIO_ENEMY_EVENTS`.

## Tools

- `PY="$S/venv/bin/python -I"`, `PYV="$S/venv/bin/python"` (audio tools). `G=~/Downloads/Godot_v4.7.2-stable_linux.x86_64`; every
  Godot run under `timeout <s> systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0`.
  - import after new png / wav: `$G --headless --path <game> -e --quit` (`--import` crashes).
  - clip frames: `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json xvfb-run -a -s "-screen 0 1400x1600x24" $G --path <game>
    --resolution 720x640 -s res://tools/rig/preview_seek.gd -- res://assets/sprites/units/enemy_vaelor/rig/rig.json <clip> <out prefix> fps:30 [keyed]`
  - battle capture (ready in your copy): `... xvfb-run -a -s "-screen 0 1200x2000x24" $G --path <game> --resolution 1080x1920 --fixed-fps 30
    -s res://tools/rig/vaelor_attack_shot.gd -- <out dir> atk_vaelor_<slug> <plan turn 1> <plan turn 2>` (plans: NONE / PARRY / DODGE
    per hit, comma separated; it forces Vaelor at the 1-6 elite node and your attack each turn, logs hits and statuses).
    Turn 1 everything lands; turn 2 the hero defends.
  - a movie with sound: the same run with `--fixed-fps 30 --write-movie <out>.avi`, no `--resolution`, out dir `-`; in YOUR copy's
    `project.godot` section `[editor]` set `movie_writer/video_quality=0.2` so it stays under 30 MB.
- `$PY $P/art_src/enemy_vaelor/rig/tools/floor_check.py <rig dir> <clip ...>` (must say OK); `$PY $S/tools/pose_sheet.py` works only for
  Veyrath (scythe): make your own quick check if you need one; `$PY $P/art_src/enemy_malvok/rig/tools/hole_scan.py <keyed frames dir>`.
- Look at every picture you make (Read tool), at game size.

## Deliverables

In `$P/build/demo/vaelor_chieu<N>/`: `chieu<N>_tran.gif` (battle, every 2nd frame at 67 ms, crop (0, 470, 1080, 1260) to 486 x 356),
`chieu<N>_clip.gif` (clips alone, labelled per hit, "<< TRUNG" on the hit frame), `khung_chinh.png` (about 8 clip frames + 4 battle frames,
labels without Vietnamese diacritics), `chieu<N>_co_tieng.avi`, `demo_code.tgz` (every file you added or changed in your copy + your wip
module). Your final message is the report the lead reads: what the skill does, the timing table, numbers, mechanics and where they live,
shared files touched, checks (floor, holes, battle log), doubts, deliverable paths. Do not ask or message the owner; the lead does.
