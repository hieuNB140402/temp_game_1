class_name BodyFire
extends Node
## Quỷ Thần Nhập Thể in the world while it lasts (KarmaAura owns it): the fire over his whole body (BodyBlaze), and the burn a parry sets off
## (EventBus.karma_reflect): that fire flares, a lash of fire leaves the blade and goes off in the attacker's face. Data: data/karma_fx.json layers of
## vfx_karma_body with "persistent": true and "role": "reflect" (the lash: from "blade" at frac to the enemy + dx / dy, leaving t s after the parry,
## travel s; the burst: the enemy + dx / dy, t s after the parry, follow = it rides on him as he is thrown back, shake). The t of the reflect layers is
## real time (the parry freezes the game for a moment).

const VFX: String = "vfx_karma_body"

var _on_fire: bool = false
var _blaze: BodyBlaze   # the fire on his whole body


static func layers_of(role: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for l: Variant in FxLayers.layers(VFX):
		var d: Dictionary = l as Dictionary
		if str(d.get("role", "")) == role and FxFlip.available(str(d.get("fx", ""))):
			out.append(d)
	return out


## True when the lasting pixel fire has been rendered (else KarmaAura keeps its particle embers).
static func available() -> bool:
	return not layers_of("reflect").is_empty()


func _aura() -> KarmaAura:
	return get_parent() as KarmaAura


func burning() -> bool:
	return _on_fire


func set_burning(on: bool) -> void:
	if on == _on_fire and (not on or is_instance_valid(_blaze)): return
	_on_fire = on
	if is_instance_valid(_blaze): _blaze.die()
	_blaze = null
	var hero: UnitActor = _aura().hero
	if on and hero != null and hero.is_inside_tree(): _blaze = BodyBlaze.light(hero)


## A sheet riding on a unit (a child of the actor, so it moves with every dash and shove): over its body, or just behind it.
func _on(unit: UnitActor, id: String, at: Vector2, over: bool, opts: Dictionary) -> AnimatedSprite2D:
	var o: Dictionary = opts.duplicate()
	o["z"] = int(o.get("z", 0))
	var spr: AnimatedSprite2D = FxFlip.play(unit.get_parent(), id, at, o)
	if spr == null:
		return null
	spr.reparent(unit)
	if not over:
		unit.move_child(spr, 0)   # before the VisualRoot: behind him
	return spr


## A parry burned the attacker: the fire on him flares, a lash of fire leaves the blade and goes off in his face.
func reflect() -> void:
	var aura: KarmaAura = _aura()
	var hero: UnitActor = aura.hero
	var enemy: UnitActor = aura.enemy
	if hero == null or enemy == null or not hero.is_inside_tree():
		return
	if is_instance_valid(_blaze): _blaze.flare()
	for d: Dictionary in layers_of("reflect"):
		var off := Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))
		var opts: Dictionary = {"px": d.get("px", 4.963), "z": d.get("z", 35), "delay": d.get("t", 0.0)}
		if str(d.get("from", "")) == "blade":   # the lash: flies from the blade to his face in real time, so the parry's slow motion does not hold it
			var from: Vector2 = aura.blade_world(float(d.get("frac", 0.6)))
			if from == Vector2.ZERO:
				from = hero.global_position + Vector2(90.0, -150.0)
			opts["rot"] = rad_to_deg((enemy.global_position + off - from).angle())
			var spr: AnimatedSprite2D = FxFlip.play(hero.get_parent(), str(d["fx"]), from, opts)
			if spr != null:
				var ws: WeakRef = weakref(spr)   # weak holds: the lash or the enemy may be gone when the call comes
				var we: WeakRef = weakref(enemy)
				var travel: float = float(d.get("travel", 0.07))
				VfxKit.later(self, float(d.get("t", 0.0)), func() -> void:
					var s2: AnimatedSprite2D = ws.get_ref() as AnimatedSprite2D
					var e2: Node2D = we.get_ref() as Node2D
					if s2 != null and e2 != null:
						s2.create_tween().set_ignore_time_scale(true).tween_property(s2, "global_position", e2.global_position + off, travel))
		elif bool(d.get("follow", false)):
			_on(enemy, str(d["fx"]), enemy.global_position + off, true, opts)
		else:
			FxFlip.play(hero.get_parent(), str(d["fx"]), enemy.global_position + off, opts)
		if d.has("shake"):
			VfxKit.later(self, float(d.get("t", 0.0)), VfxKit.shake.bind(self, float(d["shake"]), 0.14))
