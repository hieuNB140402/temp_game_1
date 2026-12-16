# skill_ward - Burning Ward clip (defensive self-buff, 2D bodies + 3D flame cage)

Story: the samurai plants his feet, brings the katana upright in guard, and a cage of hellfire rises around him; it peaks and settles into the
buff. Bodies come from atlas cells 0, 2, 10, 11, 8, 9. The katana is rendered by `tools/pixel3d/WeaponRig.gd` (fire ramp, hot from frame 0 so the
clip starts exactly like `idle`); the cage by **`tools/pixel3d/WardRig.gd`**: 56 voxel flame columns on a ground ellipse (tongues taper and lean inwards),
the near half kept low (`ward_front`, 0.45) so it does not bury the legs, plus embers orbiting at chest height.

Two-pass layering: when a plan frame has a `ward` key, `render_weapon.gd` writes `b%02d.png` (back half of the ring, hides the katana) and
`w%02d.png` (katana + front half). `build_ward.py compose` stacks: back layer -> 2D body -> front layer.

Run (from the project root):
1. `python3 art_src/hero_hellfire_samurai/skill_ward_hybrid/build_ward.py plan`
2. `godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs>/plan.json <abs>/weapon`
3. `python3 .../build_ward.py compose`, then copy `out/sheet.png` to `assets/sprites/units/hero_hellfire_samurai/skill_ward-atlas.png`.

Game side: `sk_hellfire_ward` has `windupAnim: "skill_ward"`, `windupMs: 1167` (self-only: the FSM adds `windupMs - 600` to the action timeline).
`SkillVfx.windup_fx` pulses (orange at the ignition, amber when the cage closes); the old procedural dome is toned down (no orbiting triangles) and
lingers after the clip as the "ward is up" cue.
Known limits: the flame columns read as hanging streaks near the front legs; after the clip the shared `idle` has no cage, so the buff is signalled only by the faint dome.
