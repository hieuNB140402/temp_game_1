# The Pyre Eater (Kẻ Nuốt Giàn Thiêu), rank B, medium

`enemy_pyre_eater`, 250 / 36 / 12 / Break 120. The man who burned the dead of the marsh. When the ash fell the dead no longer died all the way and called to him out of nine pyres; he swallowed the embers to put them out. His skin
split, horns grew, and he keeps his jaws shut, because whenever they open the fire comes out and the nine with it. Approved step by step on 2026-12-26 (PLAN Task 20.158).

## Source
One picture of the owner (`source/owner.png`), native 128 grid, 3/4 view, already facing the hero. `source/native.py` takes it off its ground, `source/matte.py` makes the skin burnt stone (seven flat tones, grit, no
gloss: the owner found the picture shiny); the lava, eyes and teeth are untouched. One of his cells is 4 rig px at display 0.775 = 3.1 pt; he is some 330 pt to the top of the head. `"snap": true`.

## Files
- `rig/tools/`: `cut_parts.py`, `pyre_pose.py` (the solver; its header explains a pose), `pyre_anims.py` (idle), `pyre_states.py`, `pyre_leap.py`, `pyre_breath.py`, `pyre_rake.py`, `pyre_enter.py`, `build_pyre.py`. The far arm
  `_l` is drawn in front of the head; the near arm raised or across the chest cannot be read. `hot` 0 to 3 is how bright the cracks are (3 = out).
- `fx/`: `kit.py` (fire, frames, tones), one script a move (`states`, `leap`, `breath`, `rake`, `enter`), `pose.py` (any pose of the rig as pixels, without Godot; the breath follows his mouth with it), `wire.py` (his data).
- `build.sh <python> <work dir> <project>` rebuilds rig and sheets (the same bytes). `tools_port/`: `port.py` (his lines in the shared files), `story.json`, `portrait.py` (the ARCHIVE picture; the shared portrait tool would blur him).
- Sounds: `tools/audio/synth_pyre_eater.py`, `pyre_eater_cues.json`; every recording was in the project already.
- Shots: `tools/rig/pyre_state_shot.gd`, `pyre_attack_shot.gd` (`<out> <attack> NONE,PARRY,DODGE [hero]`), `enter_shot.gd`; with sound `enemy_sound.gd`, `enter_sound.gd`.

## Moves
Every hit can be parried or dodged.

| Move | Hits | How |
|---|---|---|
| Falling Pyre (Giàn Sập) | 1.0 at 1400 ms, 0.8 at 2500 | leaps out of sight, a shadow grows under the hero, he comes straight down with both fists; the fire runs along the cracks and pyres stand up round the hero |
| Open Mouth (Há Miệng) | 0.6 at 1080, 0.6 at 1830, 1.0 at 3190 | stands in his place: a stream along the floor, lifted to the face; he claps a hand over his mouth, then lets go, and the dead rush out in the fire |
| Rake the Coals (Bới Than) | 0.8 at 900, 1.0 at 1620 | a claw stuck in the stone ploughs a furrow of coals to the hero and tears up through him; the same claw comes down as the coals fall |

- A breath is two layers: `stream_n` behind the hero, `root_n` over his own face, starting between the jaws.
- Hurt: the jaw is knocked open. Stagger: on one knee, a hand over his own mouth; he swallows the fire to get up. Defeated (3.0 s): he lets them go.
- Entrance (1.3 s): out of the sky in a ball of fire, both fists break the floor (`crash_*` of the leap), then he drinks what still burns round the hole.

## Numbers
From `combat_sim.gd` (`measure`, sigma 130, 120 fights at 2-2 and 3-3) beside the six others: the hero keeps 77% / 71% of his HP (Aldric), 75% / 71% (the Samurai): the Skullbeak's level, the hardest of the present normals.
He shares the 22 normal nodes of chapters 2 and 3 (eight enemies there, seven in chapter 1) and the modes' NORMAL pools (eleven).

## What the owner asked for
- The skin less shiny.
- Whoever breathes fire stands in his place; the fire begins in the mouth and lies over it, not behind the head; the arms braced and bent, not stretched out behind.
- The entrance: first a burning pyre he climbed out of and trod to pieces; the owner wanted him to come down from the sky.

## A solid square over the hero (fixed 2026-12-27, Task 20.183)
`Frame.line` in `fx/kit.py` filled the whole frame when a stroke had no length: one frame each of `gash` (two pictures of a cream square over the hero at every claw), `drink` and `swallow`. A stroke under 0.01 is not drawn now; only those three frames changed. The owner kept his effects and sounds as they are.
