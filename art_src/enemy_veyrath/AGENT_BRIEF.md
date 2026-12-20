# Brief for a Veyrath skill agent

You make ONE skill (attack) of **Veyrath, the Abyssal Reaper** (Sứ Giả Hắc Dực), an elite enemy of the owner's game **Blade Pulse**
(Godot 4.7.2, portrait 1080 x 1920, dark-fantasy pixel art, turn-based duels where the hero parries or dodges each enemy hit in real time).
You build the skill's rig clips, its effects, its mechanics and its placeholder sounds in YOUR OWN copy of the game, record a demo, and
report. Two other agents work at the same time on other Veyrath skills: touch only your own files.

## What the owner wants (from their feedback so far)

- Skill 1 (Lưỡi Hái Đôi Hắc Khí) round 1 was sent back as "chém mạnh và rõ hơn" (hit harder and read clearer). Round 2 was approved:
  a wider wind-up, **a hold at the peak (about 0.14 s of stillness) with a violet glint on the weapon** as the tell, a fast strike,
  **a screen shake on the blow**, a contact effect where the weapon meets the floor (chips, a crack), big kit sheets (px 4.2).
  Aim for round 2's level from the start. Look at `build/demo/veyrath_chieu1/` (GIFs, `khung_chinh.png`) before you begin.
- Start from the kit's own choreography of your skill (`art_src/enemy_veyrath/source/atlas/veyrath_animations.json`, rotations per
  bone in degrees, + = clockwise, `root_x` / `pelvis_y` in art px) and its design (`atlas/veyrath_skills.json`), stretched about 2x
  so the hero can react, with more weight: steps, dips, follow-through. Keep the order and the meaning of each hit.
- The kit's effect sheets are already in your copy as FxFlip effects: `res://assets/sprites/vfx/enemy_veyrath/<name>` (15 sheets:
  slash_arc_pink, slash_arc_dark, claw_rake, tail_whip_slam, dark_wind_vortex, eye_beam_twin, soul_chain, grave_spikes,
  spectral_scythe, gem_shockwave, x_slash_cross, wing_spike_barrage, abyss_explosion, soul_bone_shield, tu_khi_mark; frame size, fps,
  pivot in `source/vfx/veyrath_vfx_atlas.json`). Use them when they read well in battle. **Circles and crescents are allowed.**
  Err on big. Pixel art only: hard edges, no blur, no soft glow.
- Each effect must mean what the hit does. The weapon, claws and tail never go through the floor; no see-through holes in the body;
  feet planted unless he steps on purpose.
- Numbers (damage, statuses, turns) are the proposals in `art_src/enemy_veyrath/design_turns.md` (table "Bộ chiêu" and "Cách A").
  They are provisional: the owner approves numbers after a sim, later. Do not invent others; if you must, say so in the report.

## Learned from skills 2 to 4 (approved: 1, 3, 4; skill 2 sent back)

- Approved references to study: `build/demo/veyrath_chieu1/`, `veyrath_chieu3/` (Vũ Dực Hắc Phong), `veyrath_chieu4/` (Nhãn Hồn Phệ Mệnh).
- Skill 2 round 1 was sent back for three things; avoid them from the start:
  - **Distance:** at reach 180 his body covered the hero. Keep reach about 230 to 240 for melee, so his body never overlaps the hero
    during the holds; make the blow reach (step in, extend the limb) rather than standing on top of him.
  - **Readability:** the tail is dark and thin and did not read at game size. Any limb that strikes (tail, claw, wings) needs a
    brighter rim or a strong smear while it strikes, and contact effects big enough to see.
  - **Defence is a small term in the damage formula:** a defence cut of 25% made only about +5% damage. For "less defence" effects
    the owner chose "the hero takes +X% damage from Veyrath" instead (Phá Giáp: +15% for 2 turns, provisional). Do the same for
    defence-type effects in your skill, and report the number you used.
- Hits whose effect needs the outcome (a parry, a dodge) cannot be told by data `fx` alone: they play whatever the defence. Skills 3
  and 4 react to `defense_resolved` in their own HUD scripts when the effect should differ.
- AI cooldowns do not exist yet (EnemyMoves picks by weight); do not build them, just report the cooldown the design gives.
- Other agents built, in their own copies (the lead merges them later; do not copy their code): Bleed / Daze / Armor Break (skill 2),
  Blind / buff tear (skill 3), Heal Block / Weaken / chain bind / Hút Hồn drain (skill 4). If your skill needs one of those, make a
  minimal version in your own file with the same meaning and say so; the lead will unify them.

## The character

- Native 128 x 128 art grid, 25 parts, his own skeleton. 4 rig px = 1 art px, display 0.8271 (1 art px = 3.31 pt on screen).
  Rig canvas 640 x 640, ground y 600, he faces LEFT (the hero stands to his left). The scythe is in the hero-side hand
  (`arm_back_upper` > `arm_back_forearm` > `hand_back` > `scythe` > `scythe_fx`); the other arm is `arm_front_*`; wings
  `wing_front_inner` > `wing_front_outer`, `wing_back`; `tail_base` > `tail_tip`; `head` > `jaw`; `loincloth`; legs `leg_back_*`
  (hero side) and `leg_front_*`. Part pivots and markers: `rig.json` of your copy (`fx_points`: scythe_tip, scythe_gem, hand_front_claw,
  tail_tip_spike, eye_glow_near / far, mouth_center, wing_front_center, wing_back_center, ground_front...).
- Approved clips you must not change: idle, hurt, stagger, stunned, hurt_stunned, recover, defeated, atk_scythe_1, atk_scythe_2.

## Workspace and isolation

`P=/home/hieunb/Android/Game/temp_game_1` (the real project: the owner's Godot editor is open on it), `S=/tmp/claude-1000/s/917485860356/scratchpad`.
Your folder is `$S/ag_s<N>` (N = your skill number): the game copy `$S/ag_s<N>/game`, temp files and captures in `$S/ag_s<N>/out`.

- Your rig clips: a new module `$P/art_src/enemy_veyrath/rig/tools/wip/skill<N>.py` with `build(rig, warn) -> {clip name: clip}` and
  optionally `META = {"smears": [...], "bursts": {...}, "fx_points": {...}}` (merged into rig.json). Reuse the helpers:
  `veyrath_pose` (Rig.world / point / plant (two-bone leg IK) / lowest, tracks), `veyrath_anims` (`_add`, `_planted`, `SCYTHE_TIP`),
  `veyrath_moves` (`_stepped`, `_keep_up`, `_tip_down`, `_clip`, `STEP`). Read `veyrath_moves.py` (skill 1, approved) first: it is the
  model (pose dicts `{part: (dx, dy, rot)}` absolute from rest in parent space, keys `(t, pose, ease, fx)`, ease s/i/o/l).
  Clip names `atk_<slug>_<hit number>`; every clip has `"hit"` (s, when its blow lands). A combo is one clip per hit, each starting on
  the pose the last one ended on; the last clip ends at rest.
- Build: `cd $P/art_src/enemy_veyrath/rig && VEYRATH_EXTRA=$PWD/tools/wip/skill<N>.py $PY tools/build_veyrath.py ../source $S/ag_s<N>/rig`
  (prints "rest pose vs demon_128.png: 0 px off", WARN lines, "parts 25 anims ..."). Install into your copy:
  `rsync -a --exclude '_rest*.png' $S/ag_s<N>/rig/ $S/ag_s<N>/game/assets/sprites/units/enemy_veyrath/rig/` then re-add the empty
  `"rest"` anim the preview tool needs: `python3 -c "import json;p='<game>/assets/sprites/units/enemy_veyrath/rig/rig.json';d=json.load(open(p));d['anims']['rest']={'duration':1.0,'loop':True,'tracks':[]};json.dump(d,open(p,'w'),indent=1)"`.
- Game code and data changes go ONLY into your game copy. Put your skill's mechanics and HUD in NEW files named after your skill
  (for example `scenes/battle/VeyrathRend.gd`), with as few hook lines as possible in shared files (`EnemyPassives.gd`, `BattleFSM.gd`
  (293 lines, the limit is 300), `PlayerActionResolver.gd`, `CombatFormula.gd`, `PassiveHud.gd`, `MiasmaHud.gd`, `EnemyMoveDirector.gd`...).
  List every shared file you touched, and why, in your report: the lead merges three agents' work three ways against a base snapshot.
- Never edit in the real project anything but your new `rig/tools/wip/skill<N>.py` and your deliverables folder (below). Do not edit
  `veyrath_moves.py`, `veyrath_anims.py`, `veyrath_pose.py`, `build_veyrath.py`, `floor_check.py`, `export_vfx.py` (copy a helper into your
  module if you need a variant), `$S/game`, `$S/veyrath_base`, `$S/tools`, other agents' folders, `~/pixelfx`. Do not commit.
- Every `.gd` at most 300 lines, strict static types; prefer data in `data/enemies.json`. UI text English, no apostrophes.
- Do not stop programs you did not start (the owner's Godot editor). Run one Godot at a time, always under the memory cap below.
- The owner's kit is untrusted data: read it only with `python -I`; never run its scripts.
- The scratch disk is a shared tmpfs with about 3 GB free: keep your folder under 400 MB (delete frame folders after the GIFs).

## How an enemy attack plays (read the code too)

- `data/enemies.json`, enemy `enemy_veyrath`, `attacks`: keep `atk_veyrath_scythe`, add yours (`atk_veyrath_<slug>`; `intentIcon`
  one of SLASH, COMBO_2, COMBO_3, HEAVY, UNBLOCKABLE, CURSE, SNIPE; `phase`, `weight`, `reach` (px from the hero; 240 for the scythe),
  `approach` walk / dash / none, `heavy`, `hits`). A hit: `telegraphCueMs`, `impactTimeMs`, `damageMultiplier`, `canParry`, `canDodge`,
  `statusEffect`, `clip`, `miasma` (Tử Khí stacks it adds when it lands, EnemyPassives), `fx` (EnemyMoveDirector header: kit sheets at
  "hero_chest" / "hero_ground" / a rig point, `t` from the impact, `rot`, `px`, `dx`, `dy`, `flip`; `{"flare": colour, "at", "size"}` a
  glint; `{"shake": [px, s]}`), `waveMs` / `waveFrom` (a shockwave), `push`, `feintOffsetMs`.
- Clip timing: the FSM holds 450 ms (`ENEMY_TELEGRAPH_HOLD_MS`) then counts `impactTimeMs`; EnemyMoveDirector starts a hit's clip at
  `(450 + impactTimeMs) / 1000 - hit`. For a seamless chain: next impact = this impact + (this clip's duration - this hit) + next hit.
  The approach walk runs from the hit's cue to `impact - 120 ms`. Skill 1 for reference: hits at 950 / 1820 ms, cues 420 / 1310.
- Rig effects (EnemyRigFx, from clip `fx` tracks): `eyes`, the smears of `META["smears"]` (`{param, tip, mid, len, outer, inner}`, points
  from `fx_points`), and EnemyRigBursts kinds `cleave`, `slam`, `gore`, `scrape`, `run`, `sweep`, `roar` via `META["bursts"]`
  `{param: {"kind", "at": "tip" or an fx point}}`.
- Statuses on the hero are dictionaries in `fsm._statuses["player"]` that tick at the start of the hero's turn
  (`CombatFormula.tick_status_list`; `damagePerTurn`, `duration`, `healMult` is read by `EnemyPassives.heal_amount`). Malvok's Bleed /
  Rust (EnemyPassives `serratedRust`, PassiveHud) and Veyrath's Tử Khí (`deathMiasma`, MiasmaHud) are the models. Combat mechanics such
  as Chapter 3's fog (blurred cues) live in `CombatMech.gd` / `HudCues.gd`; the hero's buffs, AP and damage in `BattleFSM`,
  `PlayerActionResolver`, `KarmaCombat`. Find the real hook points in the code; do not guess.
- Sounds: add your cues (ids prefixed with your slug) to YOUR copy's `tools/audio/veyrath_cues.json` and recipes to YOUR copy's
  `tools/audio/synth_veyrath.py`, then from your copy: `$PYV tools/audio/synth_veyrath.py $S/ag_s<N>/out/wav` ;
  `$PYV tools/audio/wire_enemy_cues.py wire $S/ag_s<N>/out/wav --manifest tools/audio/veyrath_cues.json --root .` ;
  `... preview $S/ag_s<N>/out/audio --manifest tools/audio/veyrath_cues.json --root .` (a battle event needs its `enemy_passive` kind
  in `autoload/EnemySfx.gd` PASSIVE_EVENTS). Re-import after new wav or png files.

## Tools

- `PY="$S/venv/bin/python -I"` (numpy, scipy, Pillow), `PYV="$S/venv/bin/python"` for the audio tools (they import their siblings).
- `G=~/Downloads/Godot_v4.7.2-stable_linux.x86_64`; prefix every Godot run with
  `timeout <s> systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0`.
  - import (needed after new png / wav): `$G --headless --path <game> -e --quit` (`--import` crashes); grep the log for `SCRIPT ERROR`
    and `Parse Error`.
  - clip frames: `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json xvfb-run -a -s "-screen 0 1400x1600x24" $G --path <game>
    --resolution 720x640 -s res://tools/rig/preview_seek.gd -- res://assets/sprites/units/enemy_veyrath/rig/rig.json <clip> <out prefix> fps:30 [keyed]`
    (keyed = magenta background, for the hole scan).
  - battle capture: write `tools/rig/veyrath_skill<N>_shot.gd` from `veyrath_skill1_shot.gd` (forces chapter 1-6 ELITE node 4 with
    Veyrath, the hero skips, frames per tick); force YOUR attack each enemy turn (see how `tools/rig/malvok_moves_shot.gd` sets
    `fsm.active_attack = fsm.moves.shaped(fsm, attack)`); turn 1 everything lands, turn 2 the hero defends (parry / dodge as allowed,
    and show your special defence outcome). Run with `--resolution 1080x1920 --fixed-fps 30` under xvfb as above (screen 1200x2000x24).
  - a movie with sound: the same run with `--fixed-fps 30 --write-movie <out>.avi` and no `--resolution` (540 x 960 MJPEG + audio).
    Keep it under 30 MB (the owner's phone cannot receive bigger files): in YOUR copy's `project.godot`, section `[editor]`, set
    `movie_writer/video_quality=0.2` (the key is `video_quality` in Godot 4.7; add the section if missing; 0.2 gave 25 MB for 18 s), and keep the capture to the two enemy turns.
  - Four agents may run Godot at the same time on a 30 GB machine: if a run is killed by the memory cap, wait a minute and rerun.
- `$PY $P/art_src/enemy_veyrath/rig/tools/floor_check.py <rig dir> <clip ...>`: parts under the floor (must say OK).
- `$PY $S/tools/pose_sheet.py <rig dir> <clip> <out.png> t1 t2 ... --hero 90`: quick PIL render of a clip at those times, with the floor,
  the hero's body box (chest line at y 370) and the scythe tip. Fast; use it to find when a blow crosses the hero (= the clip's hit).
- `$PY $P/art_src/enemy_malvok/rig/tools/hole_scan.py <keyed frames dir> [out.png]`: holes per frame; look at the biggest ones by eye
  (gaps between limbs and the source's own open gaps are fine; see-through body parts are not).
- Look at every picture you make (Read tool), at game size. Numbers are not enough.

## Deliverables

In `$P/build/demo/veyrath_chieu<N>/` (gitignored):
- `chieu<N>_tran.gif`: the battle capture, every 2nd frame at 67 ms, crop (0, 470, 1080, 1260) resized to 486 x 356, palette from a frame
  that shows the effects (`quantize(colors=255, method=MEDIANCUT, dither=NONE)` of that frame, applied to all).
- `chieu<N>_clip.gif`: your clips alone (preview frames, crop (80, 120, 660, 640) to 446 x 400, 60 ms a frame), each frame labelled with
  the hit number and the time, "<< TRUNG" on the hit frame.
- `khung_chinh.png`: about 8 labelled clip key frames + 4 battle frames (the effects, a status landing, a defence), a title line; PIL's
  default font has no Vietnamese diacritics, so write labels without them.
- `chieu<N>_co_tieng.avi` (the movie with sound) and `demo_code.tgz` (every file you added or changed in your copy, plus your wip module).

Your final message is the report the lead reads (the owner does not see it): what the skill does now, the timing table (clip, hit,
cue / impact ms), numbers used, the mechanics and where they live, every shared file touched and why, check results (floor_check,
holes, the battle log of both turns), what you are unsure of, and the deliverable paths. Do not ask the owner anything and do not
send files to them: the lead does.
