# Pilot: 3D -> pixel (Dead Cells style) for the Hellfire Samurai, clip "Cinder Brand"

Goal: test the method from the video (3D rig, key poses interpolated by the computer, rendered at low resolution without smoothing)
against the hand-coded 2D clip in `../skill_brand/`.

- `tools/pixel3d/SamuraiRig.gd`: blocky 3D samurai (joint hierarchy, 2-bone IK arms/legs, heat-shaded katana, voxel flames).
- `tools/pixel3d/pixel_toon.gdshader`, `blade_heat.gdshader`: 3-tone cel shading, blade heat along its length.
- `tools/pixel3d/render_brand.gd`: 6 key poses -> 12 frames (128x128, no AA). Run with a GPU window:
  `godot --path . -s tools/pixel3d/render_brand.gd -- <abs out dir>`.
- `post_process.py`: palette snap + 1 px outline + x4 -> 512 cells, sheet and `out/compare_2d_vs_3d.png` (left 2D, right 3D).

Result: the pipeline works (in-betweens, sword arc, flames follow the blade automatically) but the procedural block model is far
below the hand-made pixel art. A real 3D model would be the real investment. Not integrated into the game.
