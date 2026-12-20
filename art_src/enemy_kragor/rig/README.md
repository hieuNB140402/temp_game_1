# Kragor – Huyết Trảo Gỉ Sét: rig work

Owner assets: `~/Downloads/Game/Kragor – Huyết Trảo Gỉ Sét/` (`mẫu.png` = the full pose, `layer.png` = the parts sheet, both 2048, faces left).
Read them only with `python -I` from a venv that has numpy, scipy and Pillow.

- `tools/survey.py <full> <parts> <work>`: grid and alpha survey; components of the parts sheet (`work/components.json`, numbered overlay).
- `tools/cut_and_fit.py <full> <parts> <work> [names]`: cuts each named part and fits it onto the full pose (one sheet scale, found to be 1.3;
  rotation; translation) -> `work/fit.json`.
- `tools/assemble.py <work> <full> <out.png>`: assembled | full | overlay | difference, with silhouette IoU (0.91 with 39 pieces).
- `tools/snap.py <img> <block> <grid.png> <blowup.png>`: majority snap to a block grid (the full pose is drawn on 8 px blocks, phase x 0 y 1).
- `tools/to_grid.py <img 2048> <out> <generate2dsprite scripts dir> [palette.json] [--no-eyes] [--shift-up 3] [--sharpen 1.5,0.35]`: the full
  pose onto Malvok's 16 px grid (128 x 128): 8 px snap, 2:1 majority keeping bright and red features, 28 learnt + 3 forced colours, the eyes
  placed by hand, a 1 px dark outline; feet on row 119 like Malvok.
- `tools/kragor_size_shot.gd`: the real chapter 1-1 ELITE battle; shot with Malvok, then his rig hidden and a 128 grid image in his place
  (same feet line, same art pixel size). `godot --path <proj> --resolution 1080x1920 --fixed-fps 30 -s <this> -- <out dir> <grid128.png> <feet column>`.

`work/grid/`: `full_soft_128.png` (no sharpening), `full_sharp_128.png` (sharpened), `parts_sharp_128.png` (the fitted parts sheet on the same
grid and palette), `palette.json`.

## Clean pass (approved direction 2026-12-19: keep detail, no mud)

Order, each step writing an index map (palette index per pixel, -1 transparent):
1. `snap.py <full> 8 native_8.png ...` (8 px blocks, auto phase) -> `work/grid/native_8.png`.
2. `clean_grid.py native_8.png <out> <scripts dir> 14`: 14 colours (k-means, OKLab, chroma weighted) + 2 eye reds; shading crumbs merged at
   native size; 2:1 with dark lines kept continuous, thin bright features kept, blood kept. -> `idx128.npy`, `palette.json`.
3. `paint.py idx128.npy palette.json work/hand/face.json native_posterised.png <out>`: the hand-drawn face (eyes, teeth with gaps, fang,
   mouth, tongue, lower teeth, jaw).
4. `declutter.py <idx> palette.json <out idx> 2 work/hand/face.json`: 1-2 px clusters melt unless dark line, glint, silhouette edge feature,
   eye or hand pixel.
5. `wraps.py <idx> palette_clean_contrast.json native_posterised.png <out idx> work/hand/wraps_arms.json`: cloth
   wraps redrawn as bands (1 dark line every 3 px across the limb). Forearms only: the owner wants the thighs as the plain pass draws them.
6. `finish.py <idx> palette_clean_contrast.json full_clean_128.png`: 1 px outline where the edge is not dark, 3 row lift (feet on row 119).
`palette_clean_contrast.json` is `palette_clean.json` with an S curve on OKLab L (x1.18 around 0.30): neighbour contrast 21.5 (Malvok 21.8).

## Rig (pilot, 2026-12-19)

1. `owners.py` composes the fitted sheet pieces on the 128 grid (IoU 0.869 with the clean image); `owner_map.py` gives each pixel a rig part
   (the top part by z whose sheet pieces cover it, then the nearest, then the polygons in `work/parts/fixes.json`). Joints, parents, z and
   the sheet pieces per part: `skeleton.py`.
2. `cut_parts.py` cuts the parts from the approved image: visible pixels are the owner's; hidden ones come from the sheet shape under the
   parts above, limb capsules joint to joint and the EXTRA polygons (the inside of the mouth), snapped to the part's own colours with a dark
   rim, plus backing behind movable groups. `work/parts/cut/` (128 crops, `parts.json`, `rest.png` == the clean image).
3. `build_kragor.py work/parts/cut <out rig dir>`: parts x4, rig.json (720 px viewport, authored at 640 and moved 80 right / 40 down so the
   claws reaching for the hero and the raised arms stay inside), weapon, eyes, fx points, smears, bursts, glow, portrait; clips from
   `kragor_anims.py` (pose keys solved by FK + 2-bone IK; it prints any reach, ground or viewport overflow).
4. `render_clip.py <rig dir> <anim> <out prefix> <t0,t1..|fps:N> [scale] [keyed]`: a quick preview without Godot (sheet + GIF).

Clips: idle, hurt (= parry_dodge), telegraph, strike, stagger -> stunned (loop) -> recover, defeated, atk_tam_1/2/3 (Tam Trảo: hits at
0.55 / 0.30 / 0.75 s, the clips butt-joined at impacts 1450 / 2000 / 3050 ms).

## Flipbook skills from the owner's GIFs (Hàm Xé Rung Trời approved 2026-12-19)

1. `tools/clean_gif.py <gif frames> <out>`: the character alone (white keyed; the GIF's own dust, puff, crescent and blood removed; blur
   ghosts cut, the claws' steel kept; per-frame boxes and claw zones in the script).
2. `tools/flip_from_gif.py <clean frames> work/grid/full_clean_128.png work/grid/palette_clean_contrast.json work/flip/<skill>
   --claws work/flip/<skill>_claws.json`: onto the 128 grid with the clean pass's rules; lost blades redrawn from the spec.
3. `tools/pack_flip.py <rig dir> work/flip/<skill> work/flip_<skill>.json`: sheet + clips ("flip", "hit", "stay", "fx", "points", "marks").
   The game draws the effects (EnemyFlipFx, the clip's "marks": gather, roar, crescent, rake).
