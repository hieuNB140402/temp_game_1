# The Half-Given (Kẻ Hiến Dở), rank B, medium

`enemy_half_given`, 250 / 38 / 12 / Break 100. He was tied to the altar like the ones before him; the blade was half way through when he bit the hand that held it, pulled it out of his chest and ran. The great sword is that
knife. The cut never closes: it is a door ajar, what waits behind the Rift was given one half and pulls at the other, and every night it draws him back up the road. Whoever comes along that road was sent to finish it, he thinks.
Approved step by step on 2026-12-26 (PLAN Task 20.161).

**He is the second figure made of this picture.** The first, a smith who branded his village ("the Brandsmith", an upright swordsman with orange fire), was finished and then refused as a whole: the idea of the moves, the stance and
motion, the name and story. Do not go back to it.

## Source
One picture of the owner (`source/owner.png`), native 128 grid, 3/4 view, already facing the hero; `source/native.py` takes it off its ground, every other pixel is kept. One cell is 4 rig px at display 0.775 = 3.1 pt; he crouches,
282 pt to the horns. `"snap": true`.

## Files
- `rig/tools/`: `cut_parts.py` (the parts; `KNEE` holds two painted knee plates over thigh and shin; `hot_blade` the sword with his blood on it; `in_him` the sword turned on himself), `given_pose.py` (the solver; its header explains a
  pose), `given_anims.py` (idle), `given_states.py`, `given_loose.py`, `given_blood.py`, `given_finish.py`, `given_enter.py`, `matte.py` (the shine taken off, Task 20.172; `MATTE=0..3` for a demo, level 2 approved), `build_given.py`. `_l` is the sword arm (screen left), `_r` the claw. `hot` 0 to 3 is how bright horns, eyes
  and cut are, `heat` the sword's drawing (1 to 3 bloody, 4 gone, 5 seen from its end, 6 to 10 so much of it still out of him), `front` 1 draws the sword arm in front of him.
- `fx/`: `kit.py`, `world.py` (the blade's swath, cracks, slabs, dust), one script a move (`states`, `enter`, and since Task 20.183 `maul`, `clot`, `unshut` for the attacks; `loose` only draws his heels pushing off, `finish` the scratch he comes out of), `pose.py` (any pose as pixels, without Godot), `wire.py` (his data).
- `build.sh <python> <work dir> <project>` rebuilds rig and sheets. `tools_port/`: `port.py` (his lines in the shared files), `story.json`, `portrait.py`.
- Sounds: `tools/audio/synth_half_given.py`, `half_given_cues.json`; every recording was in the project already.
- Shots: `tools/rig/given_state_shot.gd`, `given_attack_shot.gd` (`<out> <attack> NONE,PARRY,DODGE [hero]`), `enter_shot.gd`; with sound `enemy_sound.gd`, `enter_sound.gd`.

## Moves
Every hit can be parried or dodged.

| Move | Hits | How |
|---|---|---|
| Broken Loose (Thú Sổng) | 0.8 at 1100 ms, 0.5 at 1800 | crouches, leaps high with the sword over his head, comes down through the hero into the stone, both hands on the grip; wrenches it out, up through him again, and the swing carries him home |
| Blood Stands Up (Máu Đứng Dậy) | 0.35 at 1500, 0.35 at 2140, 0.6 at 3100 | from his place: draws the edge over his own cut and flings the blood round the hero; it lies a beat, then gets up as blades, from before him, from behind him, and from under his feet |
| Finish It (Cắt Cho Xong) | 0.4 at 1100, 0.4 at 1800, 0.7 at 2800 | from his place: drives the sword into his own cut, and the point comes out of a slit behind the hero; again from above; then he tears it out, swings it over, and the whole blade sweeps through a third |

- `given_finish.inside()` turns the sword on the cut in every frame and picks the drawing by how much of it is still outside. A door is a scratch first (the warning), open for the blow, and shuts.
- Hurt: struck on the cut. Stagger: it tears open, takes him by the chest, and he comes down on all fours. Defeated (1.8 s): he stops holding on; the cut opens as a door as tall as he is and takes him and the sword.
- Entrance (1.3 s), his death told backwards: a scratch stands in the air behind his place (`meta.enter.still`, at his own pixel: the fourth value); it tears open, he throws himself out, its threads haul him back by the wound, he cuts them.

## Feet (Task 20.172)
- The near foot of his picture is painted from the front; turned with a leg stretched behind him it stood on a corner of its sole, toes backwards. `cut_parts.feet()` gives that leg the picture's other foot, seen from the side, and on both feet the toes are a part of their own (`toe_l`, `toe_r`).
- `given_pose.foot()` bends the ankle by itself: flat while it can close that far (`TIGHT`), past it the heel rises and the toes hold the stone; with `fly` 1 (off the ground) foot and toes point on along the shin. `fl` / `fr` give only a place; their third number is added to the bend.
- A hip held too high draws the feet together: lower the hip; the hands stay, but check that the sword does not move at a hit.

## The owner's taste, learned here
- Matte: no soft round lights on thighs and belly, no near white edge on the sword. A stretched leg stands on its toes with the heel up; in the air the toes point.
- A stance with a character of its own (a wounded animal), not a soldier's. A foot in a crouch: keep the picture's own feet, only bend the ankle more.
- Running on all fours and striking from behind the hero looked unnatural: a leap and a cut straight down instead. In the air one knee is drawn up and the other leg folded back; a great cut is made with **both** hands.
- Effects solid black with a thin bright red rim, the colour of his cut; no orange fire. Blood as masses, not rings. A warning line is thin and trembles, not a bar.
- Sounds: flesh, breath and blood; no iron that rings, no fire. `rend` (a wet tear after a breath sucked in) is his.

## The effects and sounds of his attacks (Task 20.183, approved 2026-12-27)
The owner had found the wake thick with an even rim, every wound the same lozenge, the doors like pasted ovals and the blood smooth spikes. He chose "a living cut that will not heal".
- `fx/gash.py` is the cut, in the hero, the floor and the air alike: `Gash(seed, way, half width, how it opens over time, ...)`. Raw lips that curl outwards, a wall lit on the side that looks at the light, sinews from lip to lip that tremble and snap one by one. It strains to shut, is torn open once more, and only then closes. On the hero it stays 5 to 6 cells wide: a wider one hid him.
- `fx/maul.py` Broken Loose (`rend_*`), `fx/clot.py` Blood Stands Up (`clot_*`), `fx/unshut.py` Finish It (`unshut_*`); `fx/rag.py` the thin wake, `fx/gore.py` the blood (both from Bloodmail). They use the Gravelayer's `earth.py` and the Welltaster's `murk.py`.
- A blade of blood is a solid with a crooked ridge and broken spurs, nearly black: a plain cone was the old smooth thorn again. The knife that comes through is `sword.png`, his own iron with blood running along it, never the glowing drawings.
- `tools_port/wire_fx.py <project> loose blood finish` writes the rows (after `fx/wire.py`). Events `flesh_cloven`, `flesh_ripped`, `blood_pierced`, `blood_impaled`, `knife_through`, `knife_fallen`, `knife_severed`.
- Sounds: `tools/audio/synth_half_given_skills.py <out> wire <project>` (`hgv_*`). `synth_half_given.py` with its cues rebuilds his whole entry: run the new script again after it.
