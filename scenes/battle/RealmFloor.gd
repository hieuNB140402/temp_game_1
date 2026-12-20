class_name RealmFloor
extends Node
## Khai Mở: A Tu La Giới while it lasts: the crevasse the skill split across the floor stays open, a dark line between dim crimson lips with a pulse
## running out along it and a few embers rising (the "persistent" layers of vfx_karma_realm in data/karma_fx.json: role "floor" loops on the floor
## behind the fighters, role "close" plays once when the realm ends: it flares and seals). Nothing over the fighters or the HUD. KarmaAura feeds it
## the realm's turns on every karma change.

const VFX: String = "vfx_karma_realm"
var _loop: AnimatedSprite2D
var _open: bool = false
var _token: int = 0
var _at: Vector2 = Vector2.ZERO   # the enemy's feet when the realm opened: the crevasse is laid out from the point he struck in front of them


## The persistent layer of that role, or {} when it is not rendered.
static func layer(role: String) -> Dictionary:
	for l: Variant in FxLayers.layers(VFX):
		var d: Dictionary = l as Dictionary
		if bool(d.get("persistent", false)) and str(d.get("role", "")) == role and FxFlip.available(str(d.get("fx", ""))):
			return d
	return {}


## turns = the realm's turns left; cast = it opens now under the skill (its own split plays first, the loop takes over "after" s later), else it was
## already open (carried in from the last fight) and shows at once.
func set_turns(turns: int, hero: Node2D, enemy: Node2D, cast: bool) -> void:
	if turns > 0 and not _open:
		_open = true
		var d: Dictionary = layer("floor")
		if d.is_empty() or hero == null or enemy == null:
			return
		_token += 1
		var my: int = _token
		_at = enemy.global_position   # now: by the time the loop takes over the enemy may be on its way to attack
		var go: Callable = func() -> void:
			if my == _token and _open and is_instance_valid(hero):
				_loop = _play(d, hero, _at, true)
		if cast:
			VfxKit.later(self, float(d.get("after", 0.0)), go)
		else:
			go.call()
	elif turns <= 0 and _open:
		_open = false
		_token += 1
		if _loop != null and is_instance_valid(_loop):
			_loop.queue_free()
			var c: Dictionary = layer("close")
			if not c.is_empty() and hero != null:
				_play(c, hero, _at, false)
		_loop = null


func _play(d: Dictionary, hero: Node2D, feet: Vector2, loop: bool) -> AnimatedSprite2D:
	var at: Vector2 = feet + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))
	return FxFlip.play(hero.get_parent(), str(d["fx"]), at, {"px": d.get("px", 4.963), "loop": loop, "z": 0, "behind": hero})   # on the floor, behind the fighters
