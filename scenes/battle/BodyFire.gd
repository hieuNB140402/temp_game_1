class_name BodyFire
extends Node
## Bất Diệt Hỏa Thân in the world while it lasts (KarmaAura owns it): a few small pixel tongues burning on the hero's shoulders and back, children of
## the hero kept on their rig joints every frame, so the fire stays on him through the idle, the parry, the dodge, the counter dash and the hurt
## clips; and the burn a parry sets off (EventBus.karma_reflect): the tongues on him flare, a lash of fire leaves the blade and goes off in the
## attacker's face. Nothing round the body or in front of him: the tongues stand on the armour. Data: data/karma_fx.json layers of
## vfx_karma_body with "persistent": true and "role": "burn" (joint, jx / jy in rig px of that joint, over = drawn over him, else behind him,
## flare = the sheet of its flare) or "reflect" (the lash: from "blade" at frac to the enemy + dx / dy, leaving t s after the parry, travel s;
## the burst: the enemy + dx / dy, t s after the parry, follow = it rides on him as he is thrown back, shake). The t of the reflect layers is real
## time (the parry freezes the game for a moment).

const VFX: String = "vfx_karma_body"
const FLARE_SEC: float = 0.33

var _burn: Array[Dictionary] = []     # {spr, joint, local, d}: the lasting tongues
var _flares: Array[Dictionary] = []   # {spr, joint, local}: one-shot flares, kept on their joints until they end


static func layers_of(role: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for l: Variant in FxLayers.layers(VFX):
		var d: Dictionary = l as Dictionary
		if str(d.get("role", "")) == role and FxFlip.available(str(d.get("fx", ""))):
			out.append(d)
	return out


## True when the lasting pixel fire has been rendered (else KarmaAura keeps its particle embers).
static func available() -> bool:
	return not layers_of("burn").is_empty()


func _aura() -> KarmaAura:
	return get_parent() as KarmaAura


func burning() -> bool:
	return not _burn.is_empty()


func set_burning(on: bool) -> void:
	if on and _burn.is_empty():
		_start()
	elif not on and not _burn.is_empty():
		for b: Dictionary in _burn:
			if is_instance_valid(b["spr"]):
				(b["spr"] as Node).queue_free()
		_burn.clear()


func _start() -> void:
	var hero: UnitActor = _aura().hero
	if hero == null or not hero.is_inside_tree():
		return
	for d: Dictionary in layers_of("burn"):
		var local := Vector2(float(d.get("jx", 0.0)), float(d.get("jy", 0.0)))
		var at: Vector2 = _joint_world(hero, str(d.get("joint", "")), local)
		var spr: AnimatedSprite2D = _on(hero, str(d["fx"]), at, bool(d.get("over", false)), {"px": d.get("px", 4.963), "loop": true})
		if spr != null:
			_burn.append({"spr": spr, "joint": str(d.get("joint", "")), "local": local, "d": d})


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


## A point on a rig joint (local = rig px in the joint's space) in world coordinates; the hero's chest when he has no rig.
func _joint_world(hero: UnitActor, joint: String, local: Vector2) -> Vector2:
	var rv: Variant = hero.get("_rig")
	if rv != null and (rv as RigView).rig.joint(joint) != null:
		var view: Sprite2D = (rv as RigView).view
		return view.to_global((rv as RigView).rig.joint(joint).to_global(local) + view.offset)
	return hero.global_position + Vector2(0.0, -150.0)


func _process(_delta: float) -> void:
	var hero: UnitActor = _aura().hero if get_parent() != null else null
	if hero == null:
		return
	for b: Dictionary in _burn:
		if is_instance_valid(b["spr"]):
			(b["spr"] as Node2D).global_position = _joint_world(hero, str(b["joint"]), b["local"] as Vector2)
			(b["spr"] as Node2D).modulate.a = hero.visual_root.modulate.a   # gone with him when he blinks away
	var i: int = 0
	while i < _flares.size():
		var f: Dictionary = _flares[i]
		if not is_instance_valid(f["spr"]):
			_flares.remove_at(i)
			continue
		(f["spr"] as Node2D).global_position = _joint_world(hero, str(f["joint"]), f["local"] as Vector2)
		i += 1


## A parry burned the attacker: the tongues on him flare, a lash of fire leaves the blade and goes off in his face.
func reflect() -> void:
	var aura: KarmaAura = _aura()
	var hero: UnitActor = aura.hero
	var enemy: UnitActor = aura.enemy
	if hero == null or enemy == null or not hero.is_inside_tree():
		return
	for b: Dictionary in _burn:
		var d: Dictionary = b["d"] as Dictionary
		if not FxFlip.available(str(d.get("flare", ""))):
			continue
		var at: Vector2 = _joint_world(hero, str(b["joint"]), b["local"] as Vector2)
		var fl: AnimatedSprite2D = _on(hero, str(d["flare"]), at, bool(d.get("over", false)), {"px": d.get("px", 4.963)})
		if fl == null:
			continue
		_flares.append({"spr": fl, "joint": b["joint"], "local": b["local"]})
		var loop: AnimatedSprite2D = b["spr"] as AnimatedSprite2D
		if is_instance_valid(loop):   # the flare stands in for the tongue while it lasts
			loop.visible = false
			var wl: WeakRef = weakref(loop)   # a weak hold: the tongue may be freed before the flare ends (a lambda capture of it would error)
			VfxKit.later(self, FLARE_SEC, func() -> void:
				var l: AnimatedSprite2D = wl.get_ref() as AnimatedSprite2D
				if l != null: l.visible = true)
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
