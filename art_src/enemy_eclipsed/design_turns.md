# The Eclipsed Knight (Kỵ Sĩ Nhật Thực), approved 2026-12-24, redone the same day

A normal B enemy: the man who stood on Aldric's left on the night of the Black Eclipse, with a dead sun where his face was. PLAN Tasks 20.58 (made) and 20.70 (sword, motion, effects and sounds redone; design, story and numbers kept).

## Source
Four pictures of the owner in `source/` (128 grid, 16 px blocks on 2048): standing with the sword down, sword raised, back view, and a stride seen from the side (sent later, "chú ý chân": its legs are the second
set). `rig/tools/pixelize.py` brings them to their grid (`grid_*.png`). `cut_parts.py` cuts 30 layers plus the stride's legs; what one picture hides comes from another or is painted in (the claw's elbow, the knees).

## Files
- `rig/tools/knight_pose.py`: the pose solver (`clip`). Fields: pel, tor, sun, `ss` (the sun's size, 1 as drawn), hand, bw (the blade: 0 as drawn, +41 level, +131 up), fa (shoulder, arm, hand of the claw), set a / b
  (two drawn claws; never swap inside a swing), lf / rf, `legs: "w"` (the side view legs; swap only while a foot is in the air). Never hide the pelvis: everything hangs on it.
- `knight_states.py` (hurt, stagger, stunned, recover, defeated 2.4 s), `knight_attacks.py`, `knight_anims.py` (idle), `build_knight.py` (points, loops, reach, display 0.745).
- `fx/`: `flames.py` (his own fires: corona, blade), `state_fx.py`, `swallow.py` (his death: the rig's own pose wound into the sun), `atk_vanguard.py`, `atk_claw.py`, `atk_eclipse.py`; `rigtrail.py` draws a blade's trail out of
  the finished clip and holds `umbra`, the look of everything he does: a hole in the light, black inside, a thin burning rim, light drawn in; `fxkit.py` saves, `pack.py` packs.
- `rig/tools/check_joins.py <rig.json>`: no joint may differ by more than half a turn where one clip hands over to the next, or the game spins it round (his sword did, in the stagger). Must say "spins 0".
- The greatsword is drawn by `forge()` in `cut_parts.py`, longer than the one in the pictures; dark cloth behind the thighs keeps the stones from shining through.

## Build
`build.sh <python> <work dir> <project>` does it all: the rig, the sheets, the packing. A new fx point needs a second run (the trails read the rig in the project).
Every sheet in `assets/sprites/vfx/enemy_eclipsed_knight/` is opened when a fight starts: leave no unused one. Shots: `tools/rig/knight_*_shot.gd`; with sound `tools/rig/enemy_sound.gd`.

## Moves (share of his attack)
1. **Vanguard Cut and Pierce** (Trảm Kích Tiên Phong) 0.5 + 0.7, parry or dodge: leaps in and folds over the cut, the point goes into the floor; hanging on the planted sword he drives the claw through the hero's chest (talons out of his back, only
   on a hit), wrenches it out and leaps home. (The owner wanted a leap instead of a run, and the claw for the second blow.)
2. **Lightswallow Claw** 0.6 dodge only + 0.7: lands on the planted sword, the claw drinks the light above the sun, crushes it and falls; he tears the sword out, springs well back, levels it at the hip and runs it through.
3. **Eclipse Fall** 0.4 + 0.4 + 1.0 (the last dodge only): the sky darkens (`darkSky`, with `"skySun": false` so that Veyrath's sun stays away); propped on the sword he feeds the sun and flings two blades of it, one down, one backhanded; pours it into
   the sword, leaps with both arms up, hangs a moment bent back like a bow, and everything snaps down; a black sun rises behind the hero and falls in on itself. His sun grows back when he is home. Only the last hit marches, so it has no `early`.

## What the owner asked for
A tenth smaller; true kneeling legs (the back knee on the stone); no hole in the claw's elbow; a quicker death; sounds unlike every other enemy's (`tools/audio/synth_eclipsed.py` uses none of the shared `edge`, `blade`, `haunt`, `weight`).
In the redo: a longer, sharper sword; force in every motion; effects of the eclipse, not orange fire; no hole at the thighs; the eclipse swallows him when he dies; the sword arm stays natural (never carried behind the neck, the elbow never bent
backwards; in a thrust shoulder, elbow and blade are one line); no disc on the hilt of the eclipse blade.

## Where he fights
He leads chapter 5 (the first normal fight of each stage) and is one of six in the modes' NORMAL pools; not in chapters 1 to 3 (the owner, 2026-12-24).

## He comes in (approved 2026-12-25, Task 20.148)
1.25 s. He leaps in from the right as in a charge, the sword over his head and down before the rank, its point in the stone; the dead sun flares once, black spikes with a thin burning rim; one step back leaves room beside him for a man and a shield, and he holds it.
`rig/tools/knight_enter.py`, `fx/enter.py` (`enter_cut`, `enter_flare`). His own sounds. Demo `build/demo/entrance/ky_si/`.

## No shine (approved 2026-12-26, Task 20.170)
The owner: "bớt độ bóng". `rig/tools/matte.py` (called at the end of `cut()`) takes the near white spots off plate and sword: greys end at 98 (they went to 229) in seven flat steps; whatever glows and the sun's own picture are left alone. `KNEE, CAP, SPOT, STEPS` set the level:
he was shown 124 (light), 98 (chosen) and 78 (dull). After a change: `build.sh`, or only the rig and `fx/swallow.py` + `pack.py`; then the ARCHIVE portrait (`tools/rig/archive_portraits.gd`, `art_src/ui_archive/make_portraits.py`). `swallow.py` lights the plate from 78 up (it was 92), so that as much of it takes fire as before.

## Effects and sounds, second round (approved 2026-12-27, Task 20.183)
What the owner disliked: thick, even, flat trails; a touch without satisfaction; an eclipse like a sticker. He chose "torn darkness with a thin burning rim" and sounds that are literal and hardly processed. Clips, hit times and numbers are the old ones.
- `fx/torn.py`: `Rag` (a trail that is a slender rag of night: only its front lip burns, it splits into strands and lets go), `Ash` (what it becomes), `edge` (the way of a rig point). `fx/umbral.py <out> <rig dir> [names]` draws `van_*`, `claw_*` and
  `fall_*` with them (it replaces `atk_claw.py` and most of `atk_vanguard.py` and `atk_eclipse.py`); `eclipse()` is the living corona, `gash` / `Tear` a wound (one white line for a frame, then black with torn lips).
- A trail stands at `hero_home` + his reach (240; 205 in the claw), not at `base`: he is still on his way when it begins, and it lay beside the blade. It starts 0.108 s before the blow, so that its lip is on the sword's tip in every frame.
- Wounds are `"on": "HIT"`; the broken floor and the black sun `"stays"`. In Eclipse Fall the freeze comes at 0.085 s, just after the HP goes, so that cut, wound, number and sound fall in one frame; a `dim` keeps the sky dark until the sun's light
  runs to one bead (the diamond ring) and the day is back.
- Sounds `ekv_*` (`tools/audio/synth_eclipsed_skills.py <out> wire <project>`): two files a clip, what leads up to the blow and the blow. `synth_eclipsed.py` keeps his states and his entrance; its `wire` rebuilds his whole entry, so run the other after it.
- Demos `build/demo/foe_fx2/ky_si/`.
