# The Eclipsed Knight (Kỵ Sĩ Nhật Thực), approved 2026-12-24

A normal B enemy: the man who stood on Aldric's left on the night of the Black Eclipse, with a dead sun where his face was. PLAN Task 20.58.

## Source
Four pictures of the owner in `source/` (128 grid, 16 px blocks on 2048): standing with the sword down, sword raised, back view, and a stride seen from the side (sent later, "chú ý chân": its legs are the second
set). `rig/tools/pixelize.py` brings them to their grid (`grid_*.png`). `cut_parts.py` cuts 30 layers plus the stride's legs; what one picture hides comes from another or is painted in (the claw's elbow, the knees).

## Files
- `rig/tools/knight_pose.py`: the pose solver (`clip`). Fields: pel, tor, sun, `ss` (the sun's size, 1 as drawn), hand, bw (the blade: 0 as drawn, +41 level, +131 up), fa (shoulder, arm, hand of the claw), set a / b
  (two drawn claws; never swap inside a swing), lf / rf, `legs: "w"` (the side view legs; swap only while a foot is in the air). Never hide the pelvis: everything hangs on it.
- `knight_states.py` (hurt, stagger, stunned, recover, defeated 2.4 s), `knight_attacks.py`, `knight_anims.py` (idle), `build_knight.py` (points, loops, reach, display 0.745).
- `fx/`: `flames.py` (his own fires: corona, blade), `state_fx.py`, `atk_vanguard.py`, `atk_claw.py`, `atk_eclipse.py`; `rigtrail.py` draws a blade's trail out of the finished clip, `fxkit.py` saves, `pack.py` packs.

## Build
`build.sh <python> <work dir> <project>` does it all: the rig, the sheets, the packing. A new fx point needs a second run (the trails read the rig in the project).
Every sheet in `assets/sprites/vfx/enemy_eclipsed_knight/` is opened when a fight starts: leave no unused one. Shots: `tools/rig/knight_*_shot.gd`; with sound `tools/rig/enemy_sound.gd`.

## Moves (share of his attack)
1. **Vanguard Cuts** 0.5 + 0.7, parry or dodge: leaps in, cuts down; drags the point back through the stones and tears it up with a wall of fire. (The owner wanted a leap instead of the run.)
2. **Lightswallow Claw** 0.6 dodge only + 0.7: the claw swallows the light and comes straight down, then the sword goes through.
3. **Eclipse Fall** 0.4 + 0.4 + 1.0 (the last dodge only): the sky darkens (`darkSky`, with `"skySun": false` so that Veyrath's sun stays away), he throws two blades of the swollen sun from his place, pours it into the sword,
   leaps and brings it down; his sun grows back when he is home. Only the last hit marches, so it has no `early`.

## What the owner asked for
A tenth smaller; true kneeling legs (the back knee on the stone); no hole in the claw's elbow; a quicker death; sounds unlike every other enemy's (`tools/audio/synth_eclipsed.py` uses none of the shared `edge`, `blade`, `haunt`, `weight`).

## Where he fights
He leads chapter 5 (the first normal fight of each stage) and is one of six in the modes' NORMAL pools; not in chapters 1 to 3 (the owner, 2026-12-24).
