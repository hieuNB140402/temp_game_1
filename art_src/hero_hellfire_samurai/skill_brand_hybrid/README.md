# skill_brand - 2D/3D hybrid (current game clip)

Bodies stay 2D (atlas cells); the **katana, flames, sparks, heat glow and the swing trail are rendered in 3D** and composited on top.
The off-hand arm and fist are still code-drawn (`../skill_brand/build_frames.py`). The previous fully code-drawn clip is kept in
`../skill_brand/out/sheet.png`.

Pipeline (re-run after changing `WIPE`, angles or heat in `build_hybrid.py`):
1. `python3 build_hybrid.py plan` - detects/erases the baked blades in cells 0, 7, 3, 5, 4 (largest fire blob -> axis -> end points) and
   writes `plan.json` (hilt position in 512-canvas px, angle, length scale, heat front/level, flame, sparks, trail) + `bodies/`.
2. `godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs plan.json> <abs weapon dir>` (needs a GPU window):
   orthographic camera, 128x128, no anti-aliasing; 1 logical px = 4 canvas px so plan coordinates map 1:1.
3. `python3 build_hybrid.py compose` - palette snap, outline on the solid parts, round stepped glow, composite, arms/fist, `out/sheet.png`
   and `out/compare_old_vs_hybrid.png` (left old, right hybrid). Copy `out/sheet.png` to
   `assets/sprites/units/hero_hellfire_samurai/skill_brand-atlas.png`.

New skills reuse steps 2-3: only the plan (hilt, angle, heat, flame, trail) changes. `WeaponRig.gd` is generic (blade, voxel flames,
sparks, arc trail) and can be pointed at other weapons.
