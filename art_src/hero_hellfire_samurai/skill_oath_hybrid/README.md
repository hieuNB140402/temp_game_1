# skill_oath - Blood Oath clip (self-buff, 2D bodies + 3D blade, drip, seal and aura)

Story: the samurai raises the katana upright, blood runs from his gripping hand onto the blade, a blood seal opens at his feet,
the blade blazes crimson and the oath's aura wraps his body; he settles with the blade still glowing.
Bodies come from atlas cells 0, 8, 9, 3, 5, 4. Everything red is rendered by `tools/pixel3d/WeaponRig.gd` (`blood` ramp):
blade heat, flames, sparks, rage aura, **drip** (stretched cubes falling from the hand) and **ring** (two dotted ellipses that reveal progressively).

Run (from the project root):
1. `python3 art_src/hero_hellfire_samurai/skill_oath_hybrid/build_oath.py plan`
2. `godot --path . --resolution 256x256 -s tools/pixel3d/render_weapon.gd -- <abs>/plan.json <abs>/weapon`
3. `python3 .../build_oath.py compose`, then copy `out/sheet.png` to `assets/sprites/units/hero_hellfire_samurai/skill_oath-atlas.png`.

Game side: `skills.json` `sk_hellfire_oath` has `windupAnim: "skill_oath"`, `windupMs: 1183`. Oath is `selfOnly`, so there is no dash:
`SkillEffects.timeline_extra_ms` adds `windupMs - 600` to the default action timeline (the clip replaces most of it) and
`BattleThemeHelper.play_self_cast` plays the clip. The HP cost fires the "hurt" tween first, so `play_self_cast` calls `return_to_home(0.0)` to cancel it
(otherwise its end callback resets the pose to idle after ~0.2 s).
Known limit: when the clip ends the shared `idle` clip shows the baked orange blade again (colour pop, same as Grudge Slash).
