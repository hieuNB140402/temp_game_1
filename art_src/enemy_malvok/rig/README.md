# Malvok, the Rustbone Warden: cut-out rig built from the owner's art

Malvok is the first enemy on his own skeleton (an ELITE at every node where Iron Flagellant used to be). The owner supplied
`source/full.png` (the full pose, a 16x blow-up of a 128x128 piece: sample the art with `F[8::16, 8::16]`) and a parts sheet
(`path.png`, kept in the owner's folder `~/Downloads/Game/Malvok — Vệ Binh Xương Rỉ/`, not in the repo). The runtime rig is in
`assets/sprites/units/enemy_malvok/rig/` (24 part PNGs, `portrait.png`, `rig.json`) and plays through the same `CutoutRig` / `RigView` as the samurai.

## Pipeline (run from this folder, Python 3 with numpy, scipy and Pillow, `-I`)
1. `tools/extract_parts.py <path.png> work` cuts the sheet into `work/sheet_<name>.png` + `work/sheet_parts.json` (labels removed).
2. `tools/cut_cleaver.py ../source/full.png work` cuts the curved serrated cleaver from full.png (`work/cleaver.png`, `cleaver.json`); the sheet's sword is straight.
3. `tools/fit_parts.py work ../source/full.png` fits every sheet part onto full.png (`work/fit.json`: centre, angle, scale); `tools/optimize_pose.py work` and
   `tools/assemble.py work ../source/full.png <out.png>` check the fit.
4. `tools/faithful_parts.py work ../source/full.png` cuts the parts from full.png itself on its art grid, so the rest pose IS the original art; the sheet fit only decides
   which part owns which pixel and gives the shape of what is hidden. `work/` already holds the outputs of steps 1-3, so this is where a rebuild starts.
5. `tools/build_malvok.py work <out> 4 --faithful --full=../source/full.png` writes the part PNGs, the portrait and `rig.json` (skeleton from `tools/skeleton.py`,
   clips from `tools/malvok_anims.py` and `tools/malvok_moves.py`); copy `<out>` into the rig folder above, without `_rest.png`, and import in Godot.

## Clips and effects
- `tools/malvok_anims.py` holds the pose solver and the pilot clips (idle, telegraph, `atk_cleave`, hurt, defeated); `tools/malvok_moves.py` the other moves
  (`atk_claw`, `atk_ripper_1..3`, `atk_dash`, `atk_dash_feint`, `atk_cleave_chain`, `atk_horn`, `atk_stomp`, `atk_tailwhip`, `atk_roar`). Each attack clip names
  its `hit` (s into the clip when the blow lands); `data/enemies.json` gives each hit its `clip`, and the battle starts the clip so the hit lands on the hit's impact.
- Pose keys: see the docstring of `malvok_anims.py`; `spin` scales the root on x (-1 = his back to the hero, for the tail lash). The build checks every key and
  three points between keys for limbs under the floor (`GROUND` lines) and arms or legs stretched past their length (`WARN` lines; up to about 6 px is accepted).
- FX tracks drive `scenes/battle/EnemyRigFx.gd` (the weapon trail, `smears`: the three claw streaks and the tail's lash, eyes, ash, dissolve) and
  `EnemyRigBursts.gd` (`bursts`: which fx param fires which ground or contact effect at which `fx_points` point: cleave crack, slam, gore, blade scrape,
  running dust, tail sweep, the roar's rumble). The roar's shockwave crosses the arena outside the rig (`EnemyWave.gd`, the hit's `waveMs`).
- Review in a battle: `godot --path <project> --resolution 540x960 --fixed-fps 30 -s res://tools/rig/malvok_moves_shot.gd -- <out dir> [scene ...]` forces each move
  and answers every hit as planned (scenes: claw, ripper, dash_hit, feint, horn, tailwhip, roar, frenzy_dash).
- Spined Carapace on the rig: meta `glow` (`parts`: the three back spines, `tips`: the fx points `spine0..2` at their points) drives `EnemyRigGlow.gd` (the spines
  burn and shed embers while he is braced, sparks when a leap glances off). The passives' rules and HUD: `scenes/battle/EnemyPassives.gd`, `PassiveHud.gd`; review both
  in a battle with `tools/rig/malvok_passives_shot.gd -- <out dir> [rust|carapace]`.

## Hidden parts (the see-through fixes)
Where one part covers another in the art, the covered part has to be filled in, or a hole opens when they move apart. `faithful_parts.py` does this in three ways:
- **Limb capsules (`LIMBS`, `EXTRA_CAPSULES`):** each leg and tail segment is filled solid from joint to joint, as thick as its visible pixels, in its own colours, with a dark edge.
  The back thigh is almost hidden in the art (about 74 px around the knee), so it gets an extra capsule from the hip to the knee.
- **Backing (`GROUPS`, `BACK_REACH`):** behind the arms, the front leg, the head and jaw, the loincloth and the spines, the body is filled where they overlapped it in the art.
  The tail is never backed: it swings free of the cape and the fill floated away as dark wedges.
- **Owner fixes (`OWNER_FIX`, `COLOUR_DONOR`):** the sheet fit gave the back knee pad and lower thigh to the tail base, so the tail carried them away when it swung (the
  thigh looked see-through in Trọng Trảm). They now belong to the back thigh; the tail base is a thin capsule hidden behind the leg, coloured from the tail.

Checks: the rest pose matches full.png pixel for pixel (IoU 1.0000); `tools/hole_scan.py` finds enclosed holes in keyed frames (`tools/rig/preview_seek.gd ... keyed`);
the gaps that remain (between the loincloth tatters, between the cleaver arm and the cape, between the cleaver arm and the belly, at the notch in the cape's edge
beside the free arm, under the bent knee when he kneels) are open in the original art too: they only look enclosed when an arm closes over them.
`tools/below_floor.py` checks that nothing but the cleaver tip goes under the floor in the death clip.

## Clips (pilot, approved 2026-12-17)
`idle` (cut from full.png, a very light breath), `atk_cleave` (Trọng Trảm: crouch, cleaver over the head, hold, dip, a diagonal blow into the ground, the body sinks
with it, pull the cleaver free; dodge-only, 1.4 s to impact), `hurt`, `defeated` (staggers, kneels, the cleaver stuck in the ground, burns to ash top-down through
`assets/shaders/rig_dissolve.gdshader`). The impact effects (slash streak, debris, ground crack, a light running along the ground, eye flare) are drawn by
`scenes/battle/EnemyRigFx.gd` from the clip's `fx` tracks; nothing is round.

## Runtime
- `rig.json` meta: `display` (0.8271, sizes a rig cut 1:1 from its art to 1.25x the samurai), `reach` (240, how far off he stops when he closes in), `grid` 4, `weapon`
  (creates `EnemyRigFx`).
- An attack in `data/enemies.json` may name a `clip`; `BattleHUD` plays it through `UnitActor.play_clip`, which holds it (`CutoutRig.play_held`) through its own windup and
  strike instead of the telegraph / strike poses. `UnitActor.return_to_home` waits for a held blow to land first, so a dodged Cleave still hits the spot where the hero stood.
- Preview a clip: `godot --path . --resolution 720x640 -s tools/rig/preview_seek.gd -- res://assets/sprites/units/enemy_malvok/rig/rig.json <anim> <out_prefix> <t0,t1..|fps:N> [keyed]`.
- A battle capture (layout, Trọng Trảm landing and dodged, the death): `godot --path . --resolution 540x960 --fixed-fps 30 -s res://tools/rig/malvok_shot.gd -- <out dir>`.

## Sounds
30 cues of his own (`tools/audio/synth_malvok.py`, mixed from recordings, approved 2026-12-24; cues in `tools/audio/malvok_cues.json`) are in `assets/audio/sfx/enemies/enemy_malvok/` and
timed on his clips in `data/audio.json` `enemies.enemy_malvok` (`clips`: layers from the clip's start; `events`: the passives). `EnemySfx` plays them. Spec 04, "The enemies' sounds".
If a clip's timing changes in `malvok_moves.py`, move its cue times in `malvok_cues.json` and run `wire` again.

## Still to do
Nothing: the moves, the AI, the two passives and the sounds are in the game.

## Rework, one item at a time (approved 2026-12-23, Task 20.21)

The idle is kept. `malvok_states.py`: hurt, stagger, stunned, jolt, recover (one knee, the cleaver as a crutch), defeat. `malvok_attacks.py`: all the moves; `malvok_walk.py`: heavy steps on planted feet, dragging the cleaver.
`malvok_clean.py`: parts recut so that bent joints show no gap (the rest picture stays the same); `malvok_hand.py`: the drawn open and striking claw. Ripper Combo 3 is a leaping chop, not a spin with the tail.
Effects, 60 fps: `../fx/` (`states.py`, `ground.py`, `trail.py`, `lunge.py`, `quake.py`, `howl.py`; `trail.py` is painted from the rig, run it again after changing a clip). Demo: `build/demo/enemy_review/malvok/`.

## He comes in (approved 2026-12-25, Task 20.148)

1.6 s. A rusted prison door full of keys rises out of the floor, his eyes behind the bars; the cleaver splits it from above, he steps through, the broken iron hangs for a beat and is drawn back into him, the spines take fire and he roars.
`tools/malvok_enter.py`, `../fx/enter.py` (`enter_door`), `../fx/trail.py` (`enter_arc`), `../fx/trail_points.py` (where a point of the rig is during a clip). Demo `build/demo/entrance/malvok/`.

## Effects and sounds, second round (approved 2026-12-27, Task 20.182)

"The iron he melted down": he melted his keys and drove them into his bones, so every attack is that iron. Clips, hit times and numbers did not change.
- `../fx/molten.py <rig dir> <out dir> [names]`, then `art_src/enemy_veyrath/fx/pack.py <out dir>` (cells of 4.96 pt, 60 fps; the header says what each sheet is). The wakes are laid on the rig's own way: run it again after changing a clip.
  Torn black iron with a red heart that drips and cools; four glowing furrows; a chain torn out of the floor (Ripper 2); one great key through the hero that turns as in a lock (the lunge); three keys out of his back (the horns);
  chains out of the paving that bind him and break (the stomp); a lock on a chain thrown by the tail; two waves of keys, links and rust for the howl.
- What bursts out of the hero is `"on": "HIT"`. The broken floor (`cleave_burst`, `stomp_quake`, `stomp_back`) has `"stays": true`, so it comes after an early dodge too.
- `trail.py`, `ground.py` and `lunge.py` keep only his steps, his walk, the rush and the entrance; `quake.py` and `howl.py` are replaced and stop without `--old`.
- Twelve new sounds in `tools/audio/synth_malvok.py` (`chop`, `tear`, `links`, `hiss`, `tone`): blunt iron into meat and bone, dull chain and keys, little over 3 kHz, a fuller howl. The recordings strike late: `SLAM` at 1.48 s, `DOOR` at 1.48 s.
- Test: `tests/test_malvok.gd`. Demo: `build/demo/foe_fx_1/malvok/`.

## The arm that spun (fixed 2026-12-26, Task 20.156)

`atk_ripper_3`, `atk_cleave_chain` and `recover` end with arm joints at 360 or -360 degrees (the solver's angles run on), and the game blended them to 0 by the numbers: the arm went once round. The clips are as they were;
`RigPose._unwind` now takes whole turns out before a blend. Check with `RIG=enemy_malvok` and `tests/test_arm_turns.gd`. Demo `build/demo/malvok_arm_spin/`.
