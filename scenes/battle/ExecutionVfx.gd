class_name ExecutionVfx
extends RefCounted
## Diêm La Trảm (EXECUTE on a staggered enemy), timed from the start of the action like the rig clip (`skill_execute`: crouch, leap, hang, falling chop, impact at 0.34 s).
## Never circles or rings: a crimson gather at his feet, a glint on the raised blade at the top of the leap, then one near-vertical cut through the enemy with a cross flare,
## the screen going dark for a beat, a long hit-stop, cracks running along the floor and blood-red embers. A kill by Execution adds `kill()` (ash leaving the body, the
## "EXECUTED" card is CombatMechHud's).

const IMPACT: float = 0.34
const RAMP: Array[Color] = [Color(1.0, 0.95, 0.88), Color(1.0, 0.55, 0.40), Color(0.92, 0.12, 0.16), Color(0.40, 0.02, 0.06), Color(0.15, 0.0, 0.02, 0.0)]
const ASH: Array[Color] = [Color(0.95, 0.9, 0.86), Color(0.55, 0.5, 0.52), Color(0.2, 0.16, 0.18, 0.0)]


static func _host(actor: Node) -> Node:
	return actor.get_parent().get_node_or_null("BattleJuiceController") if actor != null and actor.get_parent() != null else null


static func start(actor: UnitActor, enemy: UnitActor) -> void:
	var host: Node = _host(actor)
	if host == null:
		return
	var h: Vector2 = actor.global_position
	var e: Vector2 = enemy.global_position
	var fx: Node2D = VfxKit.root(host, h, 0.9, 31)
	KarmaVfx.burst(fx, Vector2(0, -8), 26, Vector2(60.0, 170.0), 0.5, Vector2(3.0, 6.0), RAMP, Vector2.UP, 40.0, Vector2(0.0, -60.0), Vector2(46.0, 4.0), 0.85)   # the crimson gather as he crouches
	VfxKit.later(host, 0.19, _glint.bind(host))
	VfxKit.later(host, IMPACT, _cut.bind(host, e))


## The top of the leap: a hard white glint on the katana, raised far behind his head.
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
