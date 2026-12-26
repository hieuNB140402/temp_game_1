class_name StandLine
## Where a fighter's feet stand. Every fighter's home is on one line, but the pictures differ: in a 3/4 stance the front foot (the one towards the opponent) is
## drawn higher than the back one. DROP says by how many points at normal size it stood above the line in the idle pose; the whole figure is let down by that,
## so the two front feet are level. Measure a new fighter with tools/rig/feet_shot.gd.

const DROP: Dictionary = {
	"hero_aldric_veyr": 5.0, "hero_hellfire_samurai": 2.0, "hero_althea_cineris": 4.0, "hero_valeria_veyr": 5.0,
	"enemy_auremont": 6.0, "enemy_azkarn": 7.0, "enemy_bloodmail": 5.0, "enemy_eclipse_cantor": 0.0, "enemy_eclipsed_knight": -3.0, "enemy_gargoyle": 5.0,
	"enemy_gravelayer": 0.0, "enemy_half_given": 3.0, "enemy_kobold_mage": 5.0, "enemy_lantern_warlock": 0.0, "enemy_malvok": 7.0, "enemy_pyre_eater": -3.0,
	"enemy_skullbeak": 3.0, "enemy_spearman": 5.0, "enemy_sunpiercer": -3.0, "enemy_syzareth": 2.0, "enemy_vaelor": 7.0, "enemy_veyrath": 13.0,
	"enemy_welltaster": 7.0}


## How far a figure at this scale is let down, for what stands in its place (a statue, a sleeping king).
static func drop(id: String, scale: float = 1.0) -> Vector2: return Vector2(0.0, float(DROP.get(id, 0.0)) * scale)


## In the units of the actor's visual root, so a boss's larger figure is let down by as much more.
static func place(rv: RigView, id: String) -> void:
	rv.position.y = float(DROP.get(id, 0.0)) / float(rv.rig.meta.get("display", 1.0))
