# The Sunpiercer (Kẻ Bắn Mặt Trời), rank B archer

`enemy_sunpiercer`, 250 / 38 / 10 / Break 100, medium. A drop of the dead sun that ash gathered round: never a man, a servant made after the Black Eclipse to shoot down every dawn. Approved part by part on 2026-12-24 (PLAN Task 20.73).

## Source
Two pictures of the owner (`source/` keeps them at their grid, made by `pixelize.py`), sent as 64 x 64 but really on a 128 grid (the owner chose to keep 128): standing with the bow down, and the full draw. `cut_parts.py` cuts both into two sets of parts on one rig (`s_`, `d_`);
the shoulder, the armpit, the drawing arm and what lay behind the bow are painted in. G = 4 rig px an art pixel, display 0.70: about 8% taller than the Samurai (the owner took it down from 0.745, then up from 0.655).

## Files
- `rig/tools/archer_pose.py`: the pose solver (`clip`). `set` s / d swaps the pictures (never half way: `at()` keeps A until the swap). `pull` 0 to 1 draws the string; the forearm lies along the arrow while drawing and
  the elbow slides level behind the shoulder. `aim` turns bow, arrow and arm together. `grab` puts the free hand on the ring in his chest.
- `archer_anims.py` (idle: legs and pelvis dead still), `archer_states.py` (hurt, stagger, stunned, recover, defeated 3 s), `archer_attacks.py` (the attacks and the points their effects use), `build_archer.py`.
- `rig/tools/matte.py`: takes the shine off every part at the end of `cut_parts.cut`. `LEVEL` 2 is the approved one; `MATTE=0..3` in the environment shows another (0 = as painted).
- `fx/`: `fires.py` (his own fires), `states.py`, `death.py`, `shot.py` (arrow and wound), `thread.py` (the burning thread; it holds the display scale, change both), `sun.py` (the sky arrows, the black sun). `pack.py` packs them.
- `tools_port/`: `attacks.py` (his attack data), `wire.py` (writes his block of `enemies.json`), `port.py` (how he was put into the game, line by line at anchors).
- `build.sh` rebuilds rig and sheets. Sounds: `tools/audio/synth_sunpiercer.py`, `sunpiercer_cues.json`. Shots: `tools/rig/archer_*_shot.gd`. The portrait needs `archive_portraits.gd` with DISPLAY 0.70, or its cells are not 4 px.

## Moves (he never walks up to the hero)
| Move | Hits | Answer |
|---|---|---|
| Emberstring Shot (Tên Dây Lửa) | 1.0 at 1200 ms | parry or dodge |
| Homing Shaft (Mũi Tên Tìm Về) | 0.5 at 1200, 0.7 at 2150 | the first both, the return from behind only dodged |
| Shoot Down the Sun (Bắn Rơi Mặt Trời) | 0.3 at 1700, 2150, 2750, then 1.0 at 3900 | the three falling arrows both, the black sun only dodged |

An arrow says how it ended through an effect `event` (`arrow_burst`, `arrow_stone`, `sun_burst`), which only plays its sound.

## What the owner asked for
- Legs still while he stands; a slim upper arm, only the armpit patched.
- Real joints: "chỉnh lại các khớp tay, gối cho thật hơn", then the arm while drawing (no V folded in front of the chest). The knee plates turn with the knee.
- Arrows out of the sky fall straight down.
- "Bớt độ bóng" (Task 20.171): dry ash, no light of polished metal; only what burns is bright.
- Sounds: a bow that creaks and a string that cracks, a short dead stab, only then fire. No human voice: a furnace drawing breath, charcoal splitting.

## His entrance (Task 20.145, approved 2026-12-25)
Clip `enter`, 1.3 s, `rig/tools/archer_enter.py`: nothing of the rig is seen before `THERE` (0.90 s), until then he is the sheet `enter_ash` (`fx/gather.py <vfx dir> <source dir> <rig dir>`, run by `build.sh`), made from the clip's pose at `THERE`.
The whirl is `ribbons()`: a turning skin with a front and a back. Drawn as dots it was dust, as lines it was twigs. Its colour is `SOOT`, as dark as his armour (the owner).
