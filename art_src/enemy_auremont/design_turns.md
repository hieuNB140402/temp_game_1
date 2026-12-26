# King Auremont, The Sleepless King (phase 3 of 5-5)

The owner's 124 x 124 picture (`source/auremont.png`) on the common 128 grid, G 4, at 85% of Syzareth (display 0.7031; every boss is drawn 1.16 larger). Everything approved on demos, 2026-12-26 (PLAN Task 20.160).

`./build.sh <venv python> <work dir> [project]` rebuilds rig, sheets and his entry in `data/enemies.json`. Sounds: `tools/audio/synth_auremont.py` (usage in its header), recordings in `sound/`.

## What draws what
- `rig/tools/build_king.py`: the rig ("parts 49 anims 40"); `hands.py` small gauntlets (12 px, wrist within 28 degrees), `cape.py` one sheet of cloth with a back panel, `footwork.py` a planted foot never slides, `body.py` hip first, then trunk, arm, wrist.
- `king_states.py`, `king_unveil.py` (the reveal), `king_decree.py`, `king_grasp.py`, `king_tribute.py`, `king_throne.py`, `king_nights.py`, `king_noon.py`.
- `fx/reveal.py` the scene in which he comes out, `fx/dawn.py` and `fx/oldman.py` his death, one script a move, `fx/fluid.py` the fire (a small fluid simulation), `fx/wire.py` his attacks.
- In the game: `SecondLife` (a node's `becomes`), `KingReveal`, `KingDawn`, `FalseDawn` (the daylight of his last move).

## The moves (B parry or dodge, D dodge only)
| Move | Blows | Idea |
|---|---|---|
| Royal Decree | BBD | the black sun comes down out of the sky at the height of his hand |
| The Hand That Holds the Sun | BBBD | palm, back of the hand, fist, then he holds the last one 1.6 s |
| Tribute | BBDB | a giant gauntlet; a blow that lands heals him |
| The Ash Throne | BBBDB | he sits and taps; the fourth tap waits; the throne breaks over the hero |
| Two Nights | BDBDDB | gold is the sun, silver the moon |
| The Sun That Never Sets | BBBDBDBDD | under half his life only; nine blows, each dark lash sooner |

A blow not answered costs HP 0.1 s after the touch (`lateMs`), only for him.

## The owner's taste, learnt from what he refused
- He commands and judges, he never fences: a sword move was thrown out for the throne. One hand gives the order, the other stays behind his back.
- Hands to the measure of the body, elbows low and bent one way, the cape one piece, legs like columns, the knees outward when he sits.
- A sun with its edge cut off, a stiff ray, an arm with a wrong bend: refused at once. Fire must flow. Things round him are rich in detail.
- His sounds must not be like the other enemies' blows: every move has a material of its own (horn and iron, quenched iron, gate and coins, slab and organ, horn against ice, volcano and dry lightning).
