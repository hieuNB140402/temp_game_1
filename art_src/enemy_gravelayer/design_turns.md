# The Gravelayer (Kẻ Đắp Mộ), rank B stone golem

`enemy_gravelayer`, 250 / 36 / 12 / Break 90: the easiest of the normal enemies, and a beginner's first fight. The masons under the cathedral carved it to lay the dead in their graves gently, and cut each name into its body so
that nobody was forgotten. Since the ash fell the dead keep standing up, so it lays them down again; it takes the hero for one of them. Approved step by step on 2026-12-26 (PLAN Task 20.157).

## Source
One picture of the owner (`source/owner.png`), 3/4 view, already facing the hero; its real grid is about 87 x 87, the figure 71 cells high. `rig/tools/native.py` brings it to one pixel a cell, `cut_parts.py` cuts 17 parts.
One cell is the hero's pixel (G = 6, display 0.8271). A few blue-black cells at the heels and back are stone now: on the game's ground they looked like holes.

## Files
- `rig/tools/gl_pose.py`: the pose solver (its header explains a spec); `gl_anims.py`: idle, states, `enter`; `gl_attacks.py`: the attacks, their ways across and times; `build_gravelayer.py` writes the rig (`"snap": true`).
  The names cut into it come as drawn, awake, in full light and dark: a clip's `hot`.
- `fx/`: `stone.py` (tones, slabs, dust), `states_fx.py`, `headstone.py` (the stone itself), and since Task 20.183 `earth.py` with one script an attack (`lay.py`, `ram.py`, `tomb.py`, below), `cairn.py` (the entrance), `pose.py` (any pose of the rig as clean pixels), `rigpath.py` (where a part is),
  `wire.py` (its attacks as data), `pack.py`.
- `build.sh <python> <work dir> <project>` rebuilds rig and sheets (the same bytes). `tools_port/`: `story.py`, `pools.py`, `port.py` (its lines in the shared files).
- Sounds: `tools/audio/synth_gravelayer.py`, `gravelayer_cues.json`; every recording was in the project already (`hero_aldric/sound`, `hero_althea/sound`, `enemy_sounds`, `enemy_bloodmail/sound`).
- Shots: `tools/rig/gl_*_shot.gd`; with sound `enemy_sound.gd`.

## Moves
Every hit can be parried or dodged; no first blow falls before 1.4 s.

| Move | Hits | How |
|---|---|---|
| Lay to Rest (Đặt Nằm Xuống) | 1.2 at 1620 ms | leaps to a spot in front of the hero, raises both fists, waits a beat, slams: the paving stands up like the rim of a grave |
| Tamp the Earth (Nén Đất) | 0.55 at 1440, 0.7 at 2200 | one fist, then the other with a short stomp: a sunk patch grows into the shape of a grave |
| Headstone (Ném Bia Mộ) | 1.1 at 1770 | stays in its place, tears a headstone out of the floor and throws it: the beginner's first ranged attack |

- The stone's flight has `"arc"` (`EnemyMoveDirector`: the way bends up so many points in its middle). It breaks on the hero, is cut in two by a parry, or flies past a dodge and breaks behind him: `stone_burst`, `stone_cut`,
  `stone_past`, with the events `stone_break`, `stone_split`, `stone_past_by` (`EnemySfx.PASSIVE_EVENTS`: an event that is not in that table stays silent).
- Defeated (1.8 s): the names leave it, the stones fall into a cairn. Entrance (1.3 s): the same cairn lies there (`enter.still`) and gets up, the head falls on last. `enter` has `blend` 0, or it flashes upright.

## Numbers
From `combat_sim.gd` (`measure`) beside the six others: as long to beat as they are (Aldric 2.9 actions at 1-2, 6.0 at 3-3), 10.4 undefended moves to kill a newcomer at 1-2 (the others 6.6 to 9.3), and it staggers most.
It opens 1-1 alone, then shares the 41 other normal nodes of chapters 1 to 3 and the modes' NORMAL pools.

## What the owner asked for
- "Easy++" meant a notch harder than the first proposal (wind-up 1.4 s, a quarter lighter).
- No walking up to the hero: a leap that lands in front of him, not on him, and only then the attack.
- A normal enemy's death is short (3.5, then 2.5, then 1.8 s).
- Natural legs: knees always bent, feet planted and near each other, no straight leg spread out in front.
- The headstone breaks heavily: a second mass under the crack, the force held longer, two large pieces that come down.

## The effects and sounds of its attacks (Task 20.183, approved 2026-12-27)
The owner had found the wake of its fists like sword blades, the hits white stars and the headstone breaking into spikes. He chose grave earth and heavy stone.
- `fx/earth.py`: `Solid` is a real block (a convex body cut by planes, seen a little from above) that turns and falls; `Fall` a handful of them, `Grains` thrown earth that lies where it fell, `puffs` dust, `pit` a grave let into the floor, `heap` earth lying.
- `fx/lay.py`: slabs tip up round the hero, hang a beat and fall flat (0.6 s after the blow, with a second shake), earth covers his feet. `fx/ram.py`: half a grave driven in, then all of it, and the paving hops. `fx/tomb.py`: the stone cracks, holds, parts, and two halves come down.
- Nothing shines but the names cut into it, faintly. `tools_port/wire_fx.py <project> rest tamp stone` writes the rows (after `fx/wire.py`, whose rows are the first ones).
- Sounds: `tools/audio/synth_gravelayer_skills.py` (`glv_*`): stone dragged on stone, masses, slabs that clap down, running earth. The breath of the dead is gone from its attacks. New events `grave_laid`, `grave_tamped`.
