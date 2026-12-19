# Hellfire Samurai in Blender (trial, on hold)

A trial (2026-12-19) of rebuilding the samurai as a runtime 3D model drawn as pixel art. The owner stopped it after v4: the look did not fit the game,
and the samurai is being rebuilt as a 2D cut-out rig like Malvok instead (`../rig2d/request/asset_request.md`). Nothing here is used by the game
(`art_src` has a `.gdignore`). Run every script with Blender 5.3 in the background: `blender -b [file.blend] -P <script> -- <args>` (Cycles on the CPU).

- **v2 pilot** (hard-surface model built by script, skeleton, 7 clips, glTF): `build_model.py`, `rig.py`, `clips.py`, `anim_lib.py`, `sam_lib.py`, `fx.py`,
  `export_glb.py`, `make_rig_json.py`, `render_clips.py`, `render_review.py`, `review_sheet.py`, `clip_sheet.py`, `compare_ingame.py`, `fit_check.py`.
- **v3** (body carved from the owner's turnaround sheet `ref/turnaround_v3.png`, colours projected from it; silhouette match 91-94%): `ref_masks.py`,
  `ref_lib.py`, `carve_v3.py`, `build_v3.py`, `metric_v3.py`, `v3_review.py`, `v3_gamelook.py`, `pixelize_v3.py`.
- **v4** (flat-banded pixel render in the old sprite's palette): `build_v4.py` -> `rig.py` -> `clips_v4.py` -> `pixel_v4.py`; `view_v4.py` writes
  `out/samurai_v4_view.blend` to open in Blender (the plain 3D model with the battle camera). `classify_v4.py` is an abandoned approach.
- `out/` keeps the final `.blend` / `.glb` files; its subfolders (test renders) and Blender's `.blend1` backups are not in git.
