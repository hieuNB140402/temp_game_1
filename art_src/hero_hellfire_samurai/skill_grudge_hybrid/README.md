# skill_grudge - Grudge Slash windup (2D bodies + 3D crimson blade, aura and trail)

Story: the samurai takes the hit, kneels, and pours his grudge into the blade (dark steel -> crimson, rage embers around his body),
then rises with a surge and swings. Bodies come from atlas cells 0, 10, 11, 12, 13, 14, 7, 3, 5, 4; the blade, flames, sparks, aura and arc
are rendered by `tools/pixel3d/WeaponRig.gd` with the `blood` colour ramp.

Run (from the project root):
1. `python3 art_src/hero_hellfire_samurai/skill_grudge_hybrid/build_grudge.py plan`
2. `godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs>/plan.json <abs>/weapon`
3. `python3 .../build_grudge.py compose` then copy `out/sheet.png` to `assets/sprites/units/hero_hellfire_samurai/skill_grudge-atlas.png`.

Game side: `skills.json` `sk_hellfire_grudge` has `windupAnim: "skill_grudge"`, `windupMs: 1067` (64 ticks at 60 Hz); the `skill_grudge` animation
is in `hero_hellfire_samurai.tres`; `SkillVfx.windup_fx` adds crimson pulses at the kneel and the rise.
Known limit: after the windup the shared `telegraph`/`strike` clips still show the baked orange blade (colour pop crimson -> orange).
