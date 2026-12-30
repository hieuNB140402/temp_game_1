# The icon of the game and the store pictures (Task 20.238)

- `logos/logo_3b.png` is the icon the owner chose (3A, the bronze T without the steel, was there for a few hours): Aldric in the dead sun, its rays the swords of his fallen. `du_phong_1`, `du_phong_2` (`logo14.py`) are the spares: a skull made of a battlefield, and a knight that turns into a demon upside down. Older ones: `logo13.py` (crow, iron hand), `logo12.py` (skull that eats the sun, hourglass).
- Run in this folder with the art venv: `python logo11.py <out> b` (3B; `a` is 3A), `logo14.py`, `logo13.py`, `logo12.py <out> 1|2` (the spares), `icon.py <out>` (needs `<out>/logo_3b.png`; writes the 512 and 192 icons and the Android layers), `mono.py <out> <unpacked apk>` (the one-colour layer). Copy the `app_icon*.png` to `assets/sprites/`.
- `solid.py`, `px.py`, `dark.py`, `logos*.py` build on each other; `feature6.py` and `shots5.py` draw the feature and the screenshots and read real screens from `build/store/src/frames/` (not in git).
- `du_phong_3_aldric_hai_mat_troi.png`: Aldric between the two suns, the first frame of the demonstration GIF (`crop_aldric.py`), a third spare the owner asked for.
- `logo15.py <out> 1..6`: six close pictures with the real fighters at five points a cell (2026-12-29), candidates for more spares.
- `logo16.py <out> 7..12`: six more, each in colours of its own (candidates).
- `logo17.py <out> 13..18`: six abstract marks, no figure at all (the owner: abstract instead of showing everything).
- `logo18.py <out> 19..24`: six more abstract marks ("gần đi đúng hướng rồi", the owner on 13 to 18).
- `logo19.py <out> a..f`: mark 23 (a blade drawn by a finger, the dead sun in its steel) in six manners, asked for by the owner.
- `logo20.py <out> 1|2`: mark 23E with the whole sword in the picture (the owner: smaller, so that it reads as a sword).
- `logo21.py <out> 1|2`: mark 23E as a katana with a long grip (the owner).
- `logo22.py <out> 1|2`: the katana drawn naturally: simulated fire, lacquered sheath, crossed cords (the owner).
- `feature_sub.py <feature> <out>`: adds "Parry RPG" under the name on feature A (Pillow only; the full name, Task 20.241).
