# King Auremont, The Sleepless King (phase 3 of 5-5)

The owner's 124 x 124 picture (`source/auremont.png`) on the common 128 grid, G 4, at 85% of Syzareth (display 0.7031; every boss is drawn 1.16 larger). Everything approved on demos, 2026-12-26 (PLAN Task 20.160).

`./build.sh <venv python> <work dir> [project]` rebuilds rig, sheets and his entry in `data/enemies.json`. Sounds: `tools/audio/synth_auremont_skills.py` (the six attacks), `tools/audio/synth_auremont.py` (states and scenes; usage in the headers), recordings in `sound/`.

## What draws what
- `rig/tools/build_king.py`: the rig ("parts 49 anims 40"); `hands.py` small gauntlets (12 px, wrist within 28 degrees), `cape.py` one sheet of cloth with a back panel, `footwork.py` a planted foot never slides, `body.py` hip first, then trunk, arm, wrist.
- `king_states.py`, `king_unveil.py` (the reveal), `king_decree.py`, `king_grasp.py`, `king_tribute.py`, `king_throne.py`, `king_nights.py`, `king_noon.py`.
- `fx/reveal.py` the scene in which he comes out, `fx/dawn.py` and `fx/oldman.py` his death, one script a move, `fx/fluid.py` the fire of the scenes (a small fluid simulation), `fx/aurum.py` the liquid gold of the moves over `fx/pour.py` (particles), `fx/wire.py` his attacks.
- In the game: `SecondLife` (a node's `becomes`), `KingReveal`, `KingDawn`, `FalseDawn` (the daylight of his last move).

## The moves (B parry or dodge, D dodge only)
| Move | Blows | Idea |
|---|---|---|
| Royal Decree | BBD | his sun is a body of liquid gold: it pours twice, comes down, and sets as a crown round the hero |
| The Hand That Holds the Sun | BBBD | palm, back of the hand, fist, each leaves gold on him; every drop flies back into the fist, which he holds 1.6 s, then through him, out of his back in spines |
| Tribute | BBDB | a giant gauntlet cast in gold; a blow that lands heals him: gold runs from the hero into the king's chest |
| The Ash Throne | BBBDB | he sits and taps; the fourth tap waits; the throne breaks over the hero, its blocks tearing gold out with them |
| Two Nights | BDBDDB | a globe of gold and a globe of silver; landed, they set round him half and half and break |
| The Sun That Never Sets | BBBDBDBDD | under half his life only; nine blows, each dark lash sooner; the gold sun sets black, bursts and goes home |

A blow not answered costs HP 0.1 s after the touch (`lateMs`), only for him.

## The owner's taste, learnt from what he refused
- He commands and judges, he never fences: a sword move was thrown out for the throne. One hand gives the order, the other stays behind his back.
- Hands to the measure of the body, elbows low and bent one way, the cape one piece, legs like columns, the knees outward when he sits.
- A sun with its edge cut off, a stiff ray, an arm with a wrong bend: refused at once. Fire must flow. Things round him are rich in detail.
- His sounds must not be like the other enemies' blows: every move has a material of its own (horn and iron, quenched iron, gate and coins, slab and organ, horn against ice, volcano and dry lightning).

## Molten gold (2026-12-27, PLAN Task 20.187; all six approved at the first review)
- One material for everything: heavy, slow, seven flat tones, hot parts without darks, cold parts cracked black. `metal()` shades any mask by a mirror look-up, `Gold` is the particles, `flow()` draws them and thins them out before the side of the sheet.
- `blob(..., n)` is particles a cell: 3 to 5 is full; more bursts under its own pressure and floods the screen.
- What shuts the hero in (`nights_shell`) plays on a HIT only, or a Perfect Parry looks lost.
- Tried and dropped: round loops on the sun's rim (a flower), a few long horns (a helmet). Seventeen short licks that all lean one way read as a sun.
- `tests/test_auremont.gd` holds three rules: the black sun leaves the sky, every gold event has a sound, the shell is for a HIT. `auremont_cues.json` still lists the old attack sounds: do not wire it again.
