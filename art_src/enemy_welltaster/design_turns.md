# The Welltaster (Kẻ Thử Nước), rank B, medium

`enemy_welltaster`, 250 / 36 / 12 / Break 120. The man who drank the first mouthful of the village well every dawn; if he still stood at noon, the bell rang and the village drank. After the ash he did not die, because nobody could any
more, and he rang the bell. The water burns green in his chest now; he holds out his hand to everyone, hoping for one who drinks and dies, for then the well would be clean. Approved step by step on 2026-12-26 (PLAN Task 20.159).

## Source
One picture of the owner (`source/owner.png`), taken off its ground onto its native 128 grid (`source/native.png`), 3/4 view, already facing the hero. `rig/tools/matte.py` makes the hide matte and then lifts it evenly
(the owner: less shiny; then: too dark). One of his cells is 4 rig px at display 0.8271 = 3.31 pt, `"snap": true`; the numbers stand over his wings (378 pt).

## Files
- `rig/tools/`: `cut_parts.py`, `wt_pose.py` (the solver; its header explains a pose), `wt_anims.py` (idle and the states), `wt_attacks.py`, `wt_enter.py`, `build_welltaster.py`. `hot` 0 / 1 / 2: the green in his veins as drawn, flared, out.
- `fx/`: `fel.py` (burning water: `Spray` is a small simulation of many drops, `Sheet`, tones), `states_fx.py`, `murk.py` (well water), `gulp.py`, `lash.py`, `deep.py` (his three attacks since Task 20.183), `rope.py` (his own tail, longer: the picture's tail laid straight and bent along a line, tapered, with thorns and a hook of
  the bone of his claws), `well.py` (only the curb `enter.py` draws), `enter.py`, `pose.py` (any pose as pixels, without Godot), `wire.py` (his data).
- `build.sh <python> <work dir> <project>` rebuilds rig and sheets (the same bytes). `tools_port/`: `port.py` (his lines in the shared files), `tests.py` (the other suites' lists), `story.json`, `portrait.py`.
- Sounds: `tools/audio/synth_welltaster.py`, `welltaster_cues.json`; every recording was in the project already. His voice is a deep throat with water standing in it; the only clear water is the last mouthful.
- Shots: `tools/rig/wt_attack_shot.gd` (`<out> <attack> NONE,PARRY,DODGE`), `wt_idle_shot.gd`, `wt_hurt_shot.gd`, `wt_stagger_shot.gd`, `wt_death_shot.gd`, `enter_shot.gd`; with sound `enemy_sound.gd`, `enter_sound.gd`.

## Moves
Every hit can be parried or dodged. He hovers and never walks. The wings beat in time (`BEAT` 0.41 s) and every stroke does something: `wings()` in `wt_attacks.py`.

| Move | Hits | How |
|---|---|---|
| A Sip (Một Ngụm) | 0.7, 0.9 | one stroke carries him straight to the hero, the hand touching the stones; the next stroke scoops up through him, the one after presses the open palm on his breast |
| The Well Rope (Dây Gàu) | 0.7, 0.9 | from his place: the tail runs out along the floor behind the hero's legs, a stroke hauls the hook in; it swings over his shoulder and comes down |
| The Bottom of the Well (Đáy Giếng) | 0.55, 0.55, 1.0 | one stroke takes him up, two throw sheets of burning wind; he turns his hand over, the stones of a well come up round the hero, and the last stroke hauls the water out of it |

- The tail of The Well Rope is a drawn film (`rope_1`, `rope_1_front`, `rope_2`, `"until": "stagger"`); the rig's tail is put away meanwhile (`wp.gone`).
- `well_over` (water before the hero) plays on a HIT only: a hero who dodged must be seen.
- Stagger: he misses a beat and falls on both feet and a hand, the water runs out into a pool; it runs back when he gets up. Defeated (1.8 s): the water in his hand is clear again, he drinks it, and goes.
- Entrance (1.62 s, longer than rank B's 1.3, approved): his well stands there already; hands on the curb, a first pull that fails, a hand slips, a slow haul, one stroke out of it.

## Numbers
From `combat_sim.gd` (`measure`, sigma 130, 120 fights at 2-2 and 3-3): the hero keeps 81% / 75% of his HP (Aldric), 78% / 76% (the Samurai), 79% / 73% (Valeria), 78% / 74% (Althea); against the Skullbeak 79% / 72%, 77% / 72%, 78% / 73%, 81% / 75%.
He shares the 22 normal nodes of chapters 2 and 3 (nine enemies there, seven in chapter 1) and the modes' NORMAL pools (twelve).

## What the owner asked for
- The skin less shiny, then lighter.
- Wings that move in time: "one beat, one flight straight to the player", and a beat for each blow.
- The tail like a whip: thick at the root, thin at the end, waves running along it; a hook and thorns that can be seen; as dark as his body.
- The entrance heavier: he must work to get out.

## The effects and sounds of his attacks (Task 20.183, approved 2026-12-27)
The owner had found the water neon green and flat, the wing gusts like saw blades, the well and its column small, and the tail's lash weak. He chose black well water with green fire on its skin only; the tail stays as it was.
- `fx/murk.py`: water as thick as moss and ink (`Ink`, `Fling`, `stream`), `Burn` the fire on it, `Rubble`. `fx/gulp.py` A Sip, `fx/lash.py` The Well Rope (it needs the Gravelayer's stones), `fx/deep.py` The Bottom of the Well (real blocks of `enemy_gravelayer/fx/earth.py`, spouts pressed together in the shaft).
- The fire dies early and only on thick bodies: more of it and the water looks like leaves. Gusts are rags of water and curls of air, no blade in front. A column is several torn spouts, never one tube.
- `tools_port/wire_fx.py <project> sip rope well` writes the rows (after `fx/wire.py`). Events `well_scooped`, `well_drunk`, `rope_hooked`, `rope_lashed`, `wind_struck`, `well_up`.
- Sounds: `tools/audio/synth_welltaster_skills.py <out> wire <project>` (`wtv_*`). `synth_welltaster.py` with "wire" rebuilds his whole entry: run the new script again after it.
