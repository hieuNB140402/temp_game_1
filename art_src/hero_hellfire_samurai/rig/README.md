# Hellfire Samurai cut-out rig (60 fps, runtime-animated)

Dead Cells smooths motion by animating a rig and rendering every frame; here the rig is 2D. The stance cell (atlas cell 0) is cut into 16 parts: `torso`, `head`, `blade`, and per limb a chain (thigh `leg_*` -> `shin_*` -> `foot_*`, upper arm `arm_*` -> forearm `fore_*`; the front arm adds `hand_front`, which carries the katana), plus two shoulder plates (`pauldron_*`) that ride on the torso and animated by keyframes evaluated every rendered frame, so motion is as
smooth as the display (60 Hz on a phone) and no frames are baked.

- `build_rig.py overlay` draws the cut polygons and pivots over the cell (`overlay.png`); `build_rig.py build [res]` writes the part PNGs and `rig.json`
  into `assets/sprites/units/hero_hellfire_samurai/rig/`. `res` is the rig viewport size (512 default = full detail; 256 halves the texture size but frays rotated edges).
- `rig_anims.py` holds the base animations (`idle`, `telegraph`, `strike`, `parry_dodge`, `hurt`, authored in 256-space px) and `rig_skills.py` the skill clips and the death (`skill_brand`, `skill_grudge`, `skill_oath`, `skill_ward`, `skill_eruption`, `defeated`, authored in canvas px): keyframes `[t, dx, dy, rot, sx, sy, ease]` and sine `wave` tracks; see `scenes/battle/CutoutRig.gd`. `build_rig.py` scales translations to the rig resolution.
- Skill clips also carry `ramp` (`fire` | `blood`) and `fx` tracks (`heat`, `flame`, `sparks`, `aura`, `drip`, `seal`, `ward`, `trail`) driving `scenes/battle/RigFx.gd` (`trail` also scales the trail width and values above 1 make flames and sparks bigger; `defeated` runs `heat` 1 -> 0 so the blade cools from the tip back): a heat shader on the katana (`assets/shaders/rig_blade.gdshader`: dark steel behind-to-ahead of a heat front that runs hilt -> tip), flame / spark emitters on the blade, rage aura, blood drip, a dotted ground seal, a two-emitter flame cage (behind and in front of the body) and a tapering tip trail. All inside the rig viewport.
- `play(anim, blend)` blends from the pose the rig is in (0.1 s), so skill clip -> telegraph -> strike -> idle never pops. Every skill clip ends on the rest pose.
- Preview a clip with particles simulated in real time: `godot --path . --resolution 512x512 -s tools/rig/preview_play.gd -- <abs rig.json> <anim> <out_prefix> <t0,t1,...>`.
- Preview poses: `godot --path . --resolution 512x512 -s tools/rig/preview_rig.gd -- <abs rig.json> <anim> <out_prefix> <t0,t1,...>`.
- Runtime: `CutoutRig` (joints + keyframes) is drawn into a SubViewport by `RigView` and shown through one Sprite2D, so `UnitActor` keeps a single material for flash / rim
  and a single snapshot texture for afterimages. `UnitActor.set_pose` plays the rig animation when it has one and otherwise falls back to the SpriteFrames
  (now only a fallback for a clip the rig lacks and for a unit without a rig; every Hellfire Samurai clip is on the rig, and the old hybrid 2D/3D atlases stay in the repo unused).
- Memory: 7 part textures plus one 512x512 viewport, instead of hundreds of baked frames at 60 fps. Linear filtering (`FILTER` in build_rig.py) rotates parts smoothly;
  nearest keeps hard pixels but rotated parts show stair-step noise.
- Known limits: the limbs are rigid per segment (no deformation inside a segment); a deep joint rotation still shows the cut as a slightly ragged edge; the pelvis can drop only about 20 px (short legs); the particles are square sprites at sub-pixel positions (not snapped to the pixel grid); the katana keeps the baked orange blade unless a skill clip, a carry or a buff look recolours it.

## Authoring (poses and IK)
`rig_pose.py` solves two-bone IK for the arms and legs, so a pose says where a hand or a foot goes instead of rotating blocks: `fh` / `bh` = hand target (torso frame), `ff` / `bf` = ankle offset (the feet stay planted by default, so the knees bend by themselves when the torso drops or leans), `bw` = blade angle on screen, `fa` / `ba` = explicit (upper, fore) rotations, `torso`, `head`, `root`. `rig_pose.anim()` turns pose keys into keyframe tracks. `rig_skills.py` holds every combat clip and skill clip in this form; `rig_anims.py` only the `idle` sine waves.
The legs are short (about 70 px), so the pelvis can drop only about 20 px before the knees fold too far.

## Buff look and carry
A skill may declare `"buffLook": "blood" | "ward"` in `skills.json`: `BuffLook` (a node in `BattleScene.tscn`) polls the FSM's buffs and tells the hero's rig to keep that look (`RigFx.LOOKS`: crimson blade + embers for Blood Oath, ember ring + fiery blade for Burning Ward) while the buff lasts. A clip may declare `carry` (Grudge Slash: `blood`) so the telegraph and strike that follow keep its blade colour until the next idle.
Note: Node-typed `@export` properties assigned in a `.tscn` need `node_paths=PackedStringArray(...)` in the node header or they stay null (see `docs/ai_specs/04_ai_asset_and_juice.md`).

## The katana is rigid with the hand
`blade` is a child of `hand_front` (fist + hilt), never of the forearm, and both turn about the wrist pivot (308, 343). In `rig_pose` the `bw` / `blade` keys set the hand's rotation relative to the forearm, so the blade can swing 70+ deg from its rest angle and still leave the fist at the same spot. When the blade was parented to the forearm it pivoted alone, the fist kept pointing along the forearm, and a big swing opened a visible gap between hand and blade (seen in the parry). The hand overlaps the forearm by 14 px (the forearm copy stays under it) and the blade reaches 6 px into the hand (the fist draws over it), so a bent wrist and the blade root show no seam. `test_reg` checks that the blade stays rigid with the hand in every clip.

## Effects are never round
`RigFx` draws the `seal` param as a fissure of flame stubs along the ground (not a ring) and `ward` as flame walls (a straight wall behind him, a post at each side), see spec 04 "No circular effects".

## Turning the katana back (`flip`) and the free hand (`z`, `on_blade`)
- `flip=True` in a pose key mirrors the whole `hand_front` (fist, hilt, blade) about the wrist, so with `bw=-180` the katana lies level across the chest with the TIP toward the character's back and the edge up; the hilt always lies along the blade. Toggle it between two keys 0.01 s apart while the blade points straight up (`bw=-90`), so the mirror happens inside the spin. `rig_pose.solve` adds `-(180 + BLADE0)` to the hand rotation while flipped; `anim()` writes the `hand_front` scale track.
- A clip may carry `z={"fore_back": 12}`: draw-order overrides while it plays (the free hand is drawn over the blade, which is at 11); `CutoutRig._apply_z` restores the rig.json order for every other clip.
- `on_blade(torso, fh, bw, frac, off)` (in `rig_skills.py`) gives the IK target of the free hand resting `frac` along the blade held at `fh`. The back arm is only 84 px long: with the tip forward it reaches about 1/3 of the 163 px blade, with the tip turned back toward that hand it covers the middle to the tip.
- Pilot clips of the 12-skill kit: `skill_chain` (three cuts), `skill_rush` (draw-cut through the enemy), `skill_guard` (the stroke, 1.5 s), `skill_step` (crouch, vanish, stab); their lengths must match `skills.json` (`windupMs` + 250 ms for self-only skills).

## Parry clip
`parry` is a hard-cut (blend 0) clip modelled on the Sekiro deflect: the katana scoops up into an upright block in front of the chest (0.085 s = contact, where `ClashFx` freezes the frame; the enemy art's weapons sit at chest height, so a blade held overhead could never touch them), then carries on upward in slow motion and ends over the head (the telegraph pose), where it is held and starts to burn. Sparks use the `spark` ramp (steel blue) and follow the katana.

## Counter clip
`counter` starts on that raised katana: hold (to 0.10 s), coil (0.19 s: spine arched back, blade behind, rear heel up), then one overhead chop (0.19 -> 0.26 s, impact at 0.26 = `BattleFSM.COUNTER_IMPACT_MS`) into a lunge: rear leg straight and extended with the heel raised, front knee bent ~75 deg, hips dropped ~30 px, the rig `root` carrying the body forward. Legs: each foot target must be within the leg's reach (thigh 32 + shin 22 px); `build_rig.py build` prints `WARN leg:` otherwise. After `build_rig.py build` run `tools/rig/sample_sweep.gd` (see its header) to bake `anims.counter.sweep`, the path of the blade used for the on-screen smear.
