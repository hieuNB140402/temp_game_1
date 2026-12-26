# Bloodmail (Huyết Giáp Vô Chủ), rank B glaive armour

`enemy_bloodmail`, 230 / 38 / 12 / Break 90, medium. A suit of armour nobody ever wore: the gutter of the Order's altar dripped into it for years, and on the night of the Black Eclipse it was full to the collar and got down from its stand.
It looks for a body that fits. Approved part by part on 2026-12-24; its first three moves (glaive cuts, a thrust, a field of spears) were replaced the same day (PLAN Task 20.76).

## Source
One sheet of the owner (`source/sheet.png`): six views on the 64 grid, the hero's own pixel (G = 6, display 0.8271). The view that looks at the hero is cut into 19 parts (`cut_parts.py`); what the glaive hid comes from the front view. Every part with cracks has three more pictures
(`_h1` awake, `_h2` burning, `_h3` run dry), swapped by a clip's `hot`.

## Files
- `rig/tools/bm_pose.py`: the pose solver (its header explains a spec). Hands and feet stay where they are put; elbows bend backwards, knees forwards. `gone(part, a, b)`: a part is not drawn from a to b s, because a sheet shows it somewhere else.
- `bm_anims.py` (idle), `bm_states.py` (hurt, stagger, stunned, recover, defeated: it falls apart), `bm_attacks.py`, `build_bloodmail.py`.
- `rig.json` `"snap": true`: the whole figure is shown on one pixel grid of `size / grid` cells (`RigView`, `telegraph_glow.gdshader` `cells`), so turned parts keep clean pixels. Only this rig uses it.
- `fx/`: `iron.py` (blood as thick as hot iron, and `Armour`: the rig's own parts drawn anywhere), `flesh.py` (what stood inside it, sculpted), `loose.py`, `fitting.py`, `filled.py` (one per move; since Task 20.183 on `gore.py` and `rag.py`, below), `states_fx.py`. `pack.py` packs the sheets.
- `sound/`: 16 CC0 recordings (README there); `tools/audio/synth_bloodmail.py`, `bloodmail_cues.json`. Shots: `tools/rig/bm_*_shot.gd`.
- `tools_port/`: `attacks.py` (its attack data), `wire.py`, `port.py`. `build.sh <python> <work dir> <project>` rebuilds rig and sheets.

## Moves
| Move | Hits | Answer |
|---|---|---|
| The Loose Arm (Cánh Tay Lìa) | 0.5 at 1150 ms, 0.7 at 1920 | both |
| A Fitting (Ướm Thử) | 1.1 at 1300 ms | only dodged |
| Night of the Filling (Đêm Rót Đầy) | 0.4 at 1250, 0.4 at 1750, 1.0 at 3600 | the two cuts both, the chop only dodged |

1. It throws its arm, glaive and all, on a cord of blood; the arm hangs behind the hero, then is torn home through them and shuts into the shoulder.
2. The armour leaves it piece by piece and shuts round the hero; what stood inside stays behind on the legs. It does not fit.
3. It pours itself out and hangs on its glaive. The knight that rises is the armour's own rig, 1.5 times as large and dyed (`filled.py` `KEYS`, `dyed`), tied to the empty suit by three sinews.

In 2 and 3 it never leaves its place (`approach` "none"): give such a hit no `"early"`, or the director starts an empty tween.

## What the owner asked for
- The elbow of the glaive arm bends backwards. Little blood when it is struck. Clean pixels ("lỗi pixel hết cả": hence the snap).
- Legs dead still in every wind-up and hold ("chân bỏ rung").
- What stands inside: joined to the hips, no larger than the armour, in layers.
- The giant: first sculpted ("cảm giác ống"), then plated, then inked; what was right in the end was the armour's own model dyed red. For a larger double of a figure, use its own rig.
- Sounds: whole recordings, cut and slowed and little else. The first mix, ground and driven through resonances, was refused.

## It comes in (approved 2026-12-25, Task 20.148)
1.3 s. Blood runs in along the joints of the floor and stands up as a man; the plates slide in over the stones and close on it from the feet up, the helmet rolls in, the glaive flies into the hand last; the cracks burn twice and dim.
`rig/tools/bm_enter.py` (`assemble()` carries every part on its own), `fx/enter.py` (`enter_blood`). Its own recordings. Demo `build/demo/entrance/huyet_giap/`.

## The effects and sounds of its attacks (Task 20.183, approved 2026-12-27)
The owner had found the glaive's wake thick and flat, every hit a cluster of red thorns, and the cords like threads. He chose old altar blood: dark, thick as oil, with weight.
- `fx/gore.py`: `Ink` melts strokes into one wet body lit from the upper left (no glowing outline); `Fling` throws strands that stretch, neck and break into drops; `Rope` is a hanging rope that sags, whips and drips; `Rubble` is stone and dust; `flash` the white line of a cut.
- `fx/rag.py`: the glaive's thin torn wake (the Eclipsed Knight's `Rag`, in blood).
- **Little of it.** Three times he said "bớt máu": three or four thin strands a hit, a few drops, a floor almost clean, one thin rope in A Fitting. Strands must leave the body and break, or they look like branches; thick straight ones look like tubes.
- The giant is unchanged. Its chop splits the floor and throws stones instead of growing red spikes.
- `tools_port/wire_fx.py <project> loose fitting filled` writes the effect rows. What bleeds waits for the hit (`"on": "HIT"`); a parry leaves a little on the shield (`arm_spat`).
- Sounds: `tools/audio/synth_bloodmail_skills.py` (`bmv_*`): empty plates, a glide and a clean cut, wet blood, a heavy tread. New events `blood_torn`, `blood_great`, `blood_chop`, `blood_spat`.
