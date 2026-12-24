class_name TrapFx
extends RefCounted
## Treasure Hunt's two traps and the burning floor on screen, pixel sheets on the hero's own pixel (drawn by art_src/traps/traps.py).
##   blade  a slot opens in the floor, a hanging blade comes into sight, is drawn up and falls at the impact, bites into the slot and is pulled up again
##   fire   an iron grate opens and glows, its little flames draw in, and at the impact a pillar of fire bursts out, behind and before the hero
##   ground Burning Floor (Infernal Ground, HazardFx; art_src/traps/ground.py): the floor splits, lava glows in the cracks, black spikes and three fires burst out
## All stand a step before the hero's own place, so the blow touches him where he stands and a dodge clears it.

const DIR: String = "res://assets/sprites/vfx/traps/"
const SHEETS: Array[String] = ["blade_warn", "blade_hit", "fire_warn", "fire_back", "fire_front"]
const GROUND: Array[String] = ["ground_warn", "ground_back", "ground_front"]
const PX: float = 4.96
const CUE_SECS: Dictionary = {"blade": 0.714, "fire": 0.714, "ground": 0.969}   # a warning at 60 fps, played faster or slower to the trap's own lead
const AHEAD: float = 74.0


static func warm(sheets: Array[String] = SHEETS) -> void:
	var ids: Array[String] = []
	for s: String in sheets: ids.append(DIR + s)
	FxFlip.warm(ids)


## Where the trap is, the same for its cue and its blow: from the hero's place, not from where a dodge took him.
static func _at(hud: BattleHUD) -> Vector2:
	var hero: UnitActor = hud.hero_actor
	return (hero.get_parent() as Node2D).to_global(hero._home_pos) + Vector2(AHEAD, 4.0)


static func _play(hud: BattleHUD, sheet: String, opts: Dictionary = {}) -> AnimatedSprite2D:
	opts["px"] = PX
	return FxFlip.play(hud.hero_actor.get_parent(), DIR + sheet, _at(hud), opts)


static func warn(hud: BattleHUD, kind: String, secs: float) -> void:
	var opts: Dictionary = {"speed": float(CUE_SECS[kind]) / maxf(0.1, secs)}
	if kind != "blade": opts["behind"] = hud.hero_actor   # he stands on the grate, on the cracks
	var spr: AnimatedSprite2D = _play(hud, kind + "_warn", opts)
	if spr != null: hud.set_meta("trap_cue", spr)


static func strike(hud: BattleHUD, kind: String) -> void:
	if is_instance_valid(hud.get_meta("trap_cue", null)): (hud.get_meta("trap_cue") as Node).queue_free()
	var host: Node = HazardFx._host(hud)
	if kind == "blade":
		_play(hud, "blade_hit")
		VfxKit.shake(host, 12.0, 0.2)
		return
	_play(hud, kind + "_back", {"behind": hud.hero_actor})
	_play(hud, kind + "_front")
	VfxKit.flash(host, Color(1.0, 0.45, 0.15, 0.1), 0.12)
	VfxKit.shake(host, 12.0, 0.26)
