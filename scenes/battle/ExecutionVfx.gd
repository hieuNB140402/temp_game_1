class_name ExecutionVfx
extends RefCounted
## Diêm La Trảm (EXECUTE on a staggered enemy), timed from the start of the action like the rig clip (`skill_execute`); he stays home.
## Pixel (data/karma_fx.json "vfx_execute" plays the sheets of art_src/hero_samurai64/fx/make_execute_fx.py; the numbers here are data/skills.json
## "executeFx", the geometry in pt, from make_execute_fx.py): deep in his stance he bows his head and the power gathers (the gather layer)
## while the world dims a little to red-black in steps; the head comes up with 2/10 of the steel out: a small glint at the mouth and the eyes
## burn (EyeFire, on the eye pixels only); the draw is one level sweep round him (the draw layer: its trace, the owner's crescent) and one huge
## crescent of hellfire in that shape leaves it (`qi`): it flies through the enemy belly first, reaching it on the blow (impactMs), and on off the screen;
## on the blow a short flash (white-gold to crimson; the dim goes), a hit-stop, a shake and shards; then `landed()`: the cut burns across the
## enemy along the crescent's curve (`cut`: a circle near enough that curve), a kill splits it into an upper and a lower half there, the
## upper one lifted off it and thrown on the crescent's way, and burns it to ash (ExecutionAsh), else a burning scar stays on the curve.
## The crescent is the owner's half-moon: no other round shape.
## Without the sheets: the old effect (a crimson gather, a glint, the cut drawn whole, flares, a dark beat, cracks, embers; ash on a kill).

const IMPACT: float = 0.34
const RAMP: Array[Color] = [Color(1.0, 0.95, 0.88), Color(1.0, 0.55, 0.40), Color(0.92, 0.12, 0.16), Color(0.40, 0.02, 0.06), Color(0.15, 0.0, 0.02, 0.0)]
const ASH: Array[Color] = [Color(0.95, 0.9, 0.86), Color(0.55, 0.5, 0.52), Color(0.2, 0.16, 0.18, 0.0)]


static func _host(actor: Node) -> Node:
	return actor.get_parent().get_node_or_null("BattleJuiceController") if actor != null and actor.get_parent() != null else null


static func start(actor: UnitActor, enemy: UnitActor, skill: Dictionary = {}) -> void:
	var host: Node = _host(actor)
	if host == null:
		return
	if FxLayers.dropped("vfx_execute", "cut"):
		_pixel(host, actor, enemy, skill)
		return
	var h: Vector2 = actor.global_position
	var e: Vector2 = enemy.global_position
	var fx: Node2D = VfxKit.root(host, h, 0.9, 31)
	KarmaVfx.burst(fx, Vector2(0, -8), 26, Vector2(60.0, 170.0), 0.5, Vector2(3.0, 6.0), RAMP, Vector2.UP, 40.0, Vector2(0.0, -60.0), Vector2(46.0, 4.0), 0.85)   # the crimson gather as he crouches
	VfxKit.later(host, 0.19, _glint.bind(host))
	VfxKit.later(host, IMPACT, _cut.bind(host, e))


# ---------------------------------------------------------------- pixel

static func _pixel(host: Node, actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	var fx: Dictionary = skill.get("executeFx", {}) as Dictionary
	var hit_t: float = float(skill.get("impactMs", 340)) / 1000.0
	_shade(host, actor, fx.get("dim", []) as Array, _col(fx.get("shade", [0.24, 0.02, 0.05])), 1)
	VfxKit.later(host, float(fx.get("glintT", 1.5)), _glint_px.bind(host, actor, fx))
	var eyes: Dictionary = fx.get("eyes", {}) as Dictionary
	if not eyes.is_empty():
		VfxKit.later(host, float(eyes.get("t", 1.5)), func() -> void: if is_instance_valid(actor): EyeFire.light(actor, eyes))
	var qi: Dictionary = fx.get("qi", {}) as Dictionary
	VfxKit.later(host, float(qi.get("launchT", 1.93)), _qi.bind(host, actor, enemy, fx, hit_t - float(qi.get("launchT", 1.93))))
	var hit: Array = fx.get("hitStop", [0.14, 0.02]) as Array
	var shake: Array = fx.get("shake", [14.0, 0.25]) as Array
	VfxKit.later(host, hit_t, func() -> void:
		VfxKit.hit_stop(host, float(hit[0]), float(hit[1]))
		VfxKit.shake(host, float(shake[0]), float(shake[1]))
		_shade(host, actor, fx.get("flash", []) as Array, Color(1.0, 0.92, 0.66), int(fx.get("flashZ", 34)))
		if is_instance_valid(enemy):
			FxFlip.play(host, "execute64_shards", _cut_at(enemy, fx), {"px": fx.get("px", 4.963), "z": 35}))


## A flat colour over the arena, set at each [t, alpha] or [t, alpha, [r, g, b]] of `steps` (s from now, real time; without a colour the last
## one stays, `col` at first), freed after the last. z 1: the dim, just after BattleAtmosphere (under the units and the effects); else over
## the arena at that z (the flash: under the crescent and the shards).
static func _shade(host: Node, actor: UnitActor, steps: Array, col: Color, z: int) -> void:
	var arena: Node = actor.get_parent()
	if arena == null or steps.is_empty():
		return
	var shade := Polygon2D.new()
	shade.polygon = PackedVector2Array([Vector2(-800, -800), Vector2(1900, -800), Vector2(1900, 2800), Vector2(-800, 2800)])
	shade.color = Color(col.r, col.g, col.b, 0.0)
	arena.add_child(shade)
	if z <= 1:
		var after: Node = arena.get_node_or_null("BattleAtmosphere")
		arena.move_child(shade, after.get_index() + 1 if after != null else actor.get_index())
	else:
		shade.z_index = z
	var c: Color = col
	var ws: WeakRef = weakref(shade)   # the lambdas hold it weakly: a shade freed first (the battle left) must not be a freed capture
	for s: Variant in steps:
		var e: Array = s as Array
		if e.size() > 2:
			c = _col(e[2])
		var to: Color = Color(c.r, c.g, c.b, float(e[1]))
		VfxKit.later(host, float(e[0]), func() -> void: _tint(ws, to))
	VfxKit.later(host, float((steps.back() as Array)[0]) + 0.02, func() -> void: _drop(ws))


## The koiguchi: a small hard glint on the 2/10 of steel out of the mouth, where it is now.
static func _glint_px(host: Node, actor: UnitActor, fx: Dictionary) -> void:
	if not is_instance_valid(host) or not is_instance_valid(actor):
		return
	var rv: RigView = actor.rig_view()
	var tip: Vector2 = rv.blade_world(float(fx.get("glintAt", 0.9))) if rv != null else KarmaVfx.blade_point(host, float(fx.get("glintAt", 0.9)))
	if tip != Vector2.ZERO:
		FxFlip.play(host, "execute64_glint", tip, {"px": fx.get("px", 4.963), "z": 37})


## Where the crescent's belly meets the enemy on the blow (P, world): the cut on the enemy is the circle round P + cut.center.
static func _cut_at(enemy: UnitActor, fx: Dictionary) -> Vector2:
	var c: Dictionary = fx.get("cut", {}) as Dictionary
	return enemy.global_position + Vector2(float(c.get("dx", -25.0)), float(c.get("dy", -141.4)))


## The crescent leaves the draw (its pivot, the belly, at qi.from from the hero's feet), flies belly first and reaches the enemy in `secs`
## (the belly at P + qi.to),
## stays there qi.hold s (the blow's hit-stop starts on the next frame and holds it there), then keeps that speed off the screen for qi.after s.
## It lies flat (the cut's level plane seen a little from above): its far half (execute64_qi_far) is drawn behind the hero and the enemy,
## its near half in front, so it goes round them. In game time.
static func _qi(host: Node, actor: UnitActor, enemy: UnitActor, fx: Dictionary, secs: float) -> void:
	if not is_instance_valid(host) or not is_instance_valid(actor) or not is_instance_valid(enemy):
		return
	var qi: Dictionary = fx.get("qi", {}) as Dictionary
	var c: Dictionary = fx.get("cut", {}) as Dictionary
	var fr: Array = qi.get("from", [227.3, -173.6]) as Array
	var a: Vector2 = actor.global_position + Vector2(float(fr[0]), float(fr[1]))
	var cc: Array = qi.get("to", c.get("center", [39.7, 0.0])) as Array
	var b: Vector2 = _cut_at(enemy, fx) + Vector2(float(cc[0]), float(cc[1]))
	var spr: AnimatedSprite2D = FxFlip.play(host, "execute64_qi", a, {"px": fx.get("px", 4.963), "z": int(qi.get("z", 36))})
	if spr == null:
		return
	var sprs: Array[AnimatedSprite2D] = [spr]
	var arena: Node = actor.get_parent()
	if FxFlip.available("execute64_qi_far") and enemy.get_parent() == arena:   # z 0 in the arena, before both of them in the tree
		var first: Node = actor if actor.get_index() < enemy.get_index() else enemy
		var far: AnimatedSprite2D = FxFlip.play(arena, "execute64_qi_far", a, {"px": fx.get("px", 4.963), "z": 0, "behind": first})
		if far != null:
			sprs.append(far)
			var fl: Array = fx.get("flash", []) as Array
			if not fl.is_empty():   # over the flash with its near half while the flash is up (under it, it would wash out), then behind again
				var wf: WeakRef = weakref(far)   # held weakly: the far half frees itself when its sheet ends, maybe before the second call
				VfxKit.later(host, secs, func() -> void: _z(wf, int(qi.get("z", 36))))
				VfxKit.later(host, secs + float((fl.back() as Array)[0]), func() -> void: _z(wf, 0))
	secs = maxf(0.01, secs)
	var after: float = float(qi.get("after", 0.25))
	for s: AnimatedSprite2D in sprs:
		var tw: Tween = s.create_tween()
		tw.tween_property(s, "global_position", b, secs)
		tw.tween_interval(float(qi.get("hold", 0.05)))
		tw.tween_property(s, "global_position", b + (b - a) / secs * after, after)


## The blow has landed (CombatMechHud, on execution_landed): the cut burns across the enemy along the crescent's curve; a kill splits it into
## an upper and a lower half along that curve, the upper one lifted off and thrown on the crescent's way (`cut.slide`), and burns it away
## to ash and embers (ExecutionAsh, the ash sheet); when it stands, a burning scar stays on the curve.
## `skill` = the execution skill.
static func landed(host: Node, enemy: UnitActor, killed: bool, skill: Dictionary = {}) -> void:
	if host == null or not host.is_inside_tree() or enemy == null or str(skill.get("landedFx", "")) == "none":   # "none": the skill's own layers end it (Althea)
		return
	if not FxLayers.dropped("vfx_execute", "ash"):
		if killed:
			kill(host, enemy.global_position)
		return
	var fx: Dictionary = skill.get("executeFx", {}) as Dictionary
	var at: Vector2 = _cut_at(enemy, fx)
	var px: float = float(fx.get("px", 4.963))
	FxFlip.play(enemy, "execute64_slash", at, {"px": px, "z": 2})
	if killed:
		var c: Dictionary = fx.get("cut", {}) as Dictionary
		var cc: Array = c.get("center", [-47.8, -425.8]) as Array
		var tg: Array = c.get("slide", [0.8, -0.6]) as Array
		var ash: Dictionary = fx.get("ash", {}) as Dictionary
		ExecutionAsh.burn(enemy, at, at + Vector2(float(cc[0]), float(cc[1])), float(c.get("radius", 428.5)), Vector2(float(tg[0]), float(tg[1])), ash)
		FxFlip.play(host, "execute64_ash", at, {"px": px, "z": 35, "delay": float(ash.get("flakesT", 0.6))})
	else:
		FxFlip.play(enemy, "execute64_scar", at, {"px": px, "z": 2, "delay": float(fx.get("scarT", 0.3))})


static func _col(a: Variant) -> Color:
	var v: Array = a as Array
	return Color(float(v[0]), float(v[1]), float(v[2]), float(v[3]) if v.size() > 3 else 1.0)


# ---------------------------------------------------------------- the old effect (no sheets)

## The old glint: a hard white glint on the katana.
static func _glint(host: Node) -> void:
	if not is_instance_valid(host):
		return
	var tip: Vector2 = KarmaVfx.blade_point(host, 0.92)
	if tip == Vector2.ZERO:
		return
	VfxKit.flare(host, tip, Color(1.0, 0.9, 0.85), 70.0, 0.22, PI * 0.25)


static func _cut(host: Node, e: Vector2) -> void:
	if not is_instance_valid(host):
		return
	var chest: Vector2 = e + Vector2(-20.0, -150.0)
	var fx: Node2D = VfxKit.root(host, chest, 1.6, 34)
	var a: Vector2 = Vector2(36.0, -250.0)   # the cut: from above his head, slightly slanted, to the floor in front of him
	var b: Vector2 = Vector2(-26.0, 150.0)
	_blade_cut(fx, a, b, Color(0.95, 0.12, 0.16, 0.9), 64.0, 0.7)   # whole at once: the freeze frame shows the finished cut
	_blade_cut(fx, a, b, Color(1.0, 0.96, 0.9), 16.0, 0.5)
	VfxKit.flare(fx, Vector2.ZERO, Color(1.0, 0.92, 0.88), 300.0, 0.4)
	VfxKit.flare(fx, Vector2(0, 0), Color(0.95, 0.15, 0.18), 180.0, 0.6, PI * 0.25)
	VfxKit.flash(host, Color(0.0, 0.0, 0.0, 0.5), 0.3)   # the world goes dark for a beat around the cut
	VfxKit.hit_stop(host, 0.18, 0.02)
	VfxKit.shake(host, 16.0, 0.24)
	KarmaVfx.burst(fx, Vector2(0, -20), 30, Vector2(120.0, 360.0), 0.6, Vector2(3.0, 7.0), RAMP, Vector2.LEFT, 50.0, Vector2(0.0, 260.0), Vector2(8.0, 90.0), 0.95)
	KarmaVfx.burst(fx, Vector2(0, -20), 22, Vector2(100.0, 300.0), 0.6, Vector2(3.0, 6.0), RAMP, Vector2.RIGHT, 50.0, Vector2(0.0, 260.0), Vector2(8.0, 90.0), 0.95)
	_floor_cracks(host, e + Vector2(-26.0, 0.0))


## A cut drawn whole (a long thin blade shape, widest a little past its middle) that fades in real time, so it holds through the hit-stop.
static func _blade_cut(parent: Node2D, a: Vector2, b: Vector2, col: Color, width: float, secs: float) -> void:
	var n: Vector2 = (b - a).normalized().rotated(PI * 0.5) * width * 0.5
	var mid: Vector2 = a.lerp(b, 0.58)
	var cut := Polygon2D.new()
	cut.polygon = PackedVector2Array([a, mid + n, b, mid - n])
	cut.color = col
	cut.material = VfxKit.additive()
	parent.add_child(cut)
	var tw: Tween = cut.create_tween().set_ignore_time_scale(true)
	tw.tween_interval(secs * 0.35)
	tw.tween_property(cut, "modulate:a", 0.0, secs * 0.65)


## Two jagged cracks running away along the floor from where the blade hit (side view: along the ground, never a ring round it).
static func _floor_cracks(host: Node, at: Vector2) -> void:
	var fx: Node2D = VfxKit.root(host, at, 1.0, 12)
	for side: float in [-1.0, 1.0]:
		var pts := PackedVector2Array([Vector2.ZERO])
		var p: Vector2 = Vector2.ZERO
		for k: int in range(6):
			p += Vector2(side * randf_range(22.0, 34.0), randf_range(-5.0, 5.0))
			pts.append(p)
		for w: Array in [[7.0, Color(0.92, 0.12, 0.16, 0.8)], [2.0, Color(1.0, 0.85, 0.7)]]:
			var line := Line2D.new()
			line.points = pts
			line.width = float(w[0])
			line.default_color = w[1] as Color
			line.material = VfxKit.additive()
			fx.add_child(line)
			var tw: Tween = line.create_tween().set_ignore_time_scale(true)
			tw.tween_interval(0.3)
			tw.tween_property(line, "modulate:a", 0.0, 0.6)
		KarmaVfx.burst(fx, Vector2(side * 60.0, 0.0), 10, Vector2(40.0, 120.0), 0.7, Vector2(3.0, 5.0), RAMP, Vector2.UP, 30.0, Vector2(0.0, 80.0), Vector2(60.0, 2.0), 0.7)


## The enemy dies to the Execution: its body comes apart into ash that drifts up and away.
static func kill(host: Node, e: Vector2) -> void:
	if host == null or not host.is_inside_tree():
		return
	var fx: Node2D = VfxKit.root(host, e + Vector2(-20.0, -120.0), 2.0, 33)
	KarmaVfx.burst(fx, Vector2.ZERO, 46, Vector2(30.0, 110.0), 1.4, Vector2(3.0, 6.0), ASH, Vector2.UP, 35.0, Vector2(30.0, -50.0), Vector2(50.0, 110.0), 0.4)
	KarmaVfx.burst(fx, Vector2.ZERO, 20, Vector2(40.0, 140.0), 1.0, Vector2(3.0, 5.0), RAMP, Vector2.UP, 40.0, Vector2(20.0, -40.0), Vector2(40.0, 100.0), 0.5)


static func _tint(wr: WeakRef, to: Color) -> void:
	var n: Polygon2D = wr.get_ref() as Polygon2D
	if n != null: n.color = to


static func _drop(wr: WeakRef) -> void:
	var n: Node = wr.get_ref() as Node
	if n != null: n.queue_free()


static func _z(wr: WeakRef, z: int) -> void:
	var n: CanvasItem = wr.get_ref() as CanvasItem
	if n != null: n.z_index = z
