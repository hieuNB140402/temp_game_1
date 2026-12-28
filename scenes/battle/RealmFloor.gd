class_name RealmFloor
extends Node
## Khai Mở: A Tu La Giới splits the ground, and the ground seals right after the blow (the owner, 2026-12-28: a crevasse that stayed open for the realm's turns read as a
## fault). The "persistent" layer "close" of vfx_karma_realm in data/karma_fx.json takes over from the skill's own split "after" s after the blow: it flares and is gone.
## That the realm still lasts is told by its icon under the HP bar and the blade's colour. KarmaAura feeds it the realm's turns on every karma change.

const VFX: String = "vfx_karma_realm"
var _turns: int = 0


## The persistent layer of that role, or {} when it is not rendered.
static func layer(role: String) -> Dictionary:
	for l: Variant in FxLayers.layers(VFX):
		var d: Dictionary = l as Dictionary
		if bool(d.get("persistent", false)) and str(d.get("role", "")) == role and FxFlip.available(str(d.get("fx", ""))):
			return d
	return {}


## turns = the realm's turns left. Only the skill splits the floor (`cast`, and more turns than before), never the turns carried in from the last fight.
func set_turns(turns: int, hero: Node2D, enemy: Node2D, cast: bool) -> void:
	var opens: bool = cast and turns > _turns
	_turns = turns
	var d: Dictionary = layer("close")
	if not opens or d.is_empty() or hero == null or enemy == null: return
	var at: Vector2 = enemy.global_position + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))   # now: the enemy may be on its way to attack by then
	VfxKit.later(self, float(d.get("after", 0.0)), func() -> void:
		if is_instance_valid(hero):
			FxFlip.play(hero.get_parent(), str(d["fx"]), at, {"px": d.get("px", 4.963), "loop": false, "z": 0, "behind": hero}))   # on the floor, behind the fighters
