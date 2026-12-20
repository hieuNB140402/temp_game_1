class_name VeyrathGaleFx
extends RefCounted
## The world effects of Vũ Dực Hắc Phong (VeyrathGaleHud plays them from the hits' "fx" entries and the enemy_passive events).
## Pixel art only: flat colours, hard edges (Line2D without antialiasing, square particles), stepped fades.
##   gust     wind torn off the wing beat: streaks across the arena (out: from him to the hero and past; in: from behind the hero back
##            to him, the vortex sucking the air home), dust and bone ash carried along the floor, a puff of ash where it hits the hero
##   swirl    bone ash and dust spun up around the hero's feet while the vortex turns, drifting back toward Veyrath
##   blind    dark ash thrown over the hero's eyes (Mù Mờ lands)
##   torn     the hero's buff shattered off him: shards in the buff's colour, a cross glint

const K = preload("res://scenes/battle/EnemyFxKit.gd")
const WIND: Array[Color] = [Color("e4d8f6"), Color("b9a6d6"), Color("7d62a8"), Color("43305e")]   # streak core to tail
const ASH: Array[Color] = [Color("e2cfa6"), Color("a99f90"), Color("6b6478"), Color("3a2c3f")]    # bone ash, light to dark
const SOOT: Array[Color] = [Color("5a1f6e"), Color("2a1038"), Color("140a1c")]
const PX: float = 6.0   # one art pixel of the hero's rig, the size of every square bit here
const Z: int = 36


## Streaks from x0 to x1 (either way) at heights over the floor line gy, arriving in `sec`; `n` of them, staggered.
static func gust(host: Node, x0: float, x1: float, gy: float, sec: float, n: int = 9) -> void:
	var dir: float = signf(x1 - x0)
	for i: int in range(n):
		var h: float = lerpf(24.0, 380.0, (float(i) + randf_range(0.0, 0.8)) / float(n))
		var y: float = snappedf(gy - h, PX)
		var length: float = randf_range(150.0, 300.0) * (1.0 if i % 3 else 1.5)
		var delay: float = randf_range(0.0, sec * 0.35) + (h / 380.0) * sec * 0.15
		_streak(host, Vector2(x0, y), Vector2(x1 + dir * randf_range(60.0, 220.0), y + randf_range(-2.0, 2.0) * PX), length, sec * randf_range(0.85, 1.15), delay, i % 2 == 0)
	var dust: CPUParticles2D = _bits(host, 46, 0.65, Vector2(-dir * 40.0, -60.0), Vector2(dir, -0.12), 10.0, 900.0, 1500.0, ASH)
	dust.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	dust.emission_rect_extents = Vector2(40.0, 60.0)
	dust.damping_min = 500.0
	dust.damping_max = 900.0
	K.fire(dust, Vector2(x0, gy - 60.0))
	VfxKit.expire(host, dust, 1.2)


static func _streak(host: Node, from: Vector2, to: Vector2, length: float, sec: float, delay: float, thick: bool) -> void:
	var dir: float = signf(to.x - from.x)
	var body: Line2D = K.line(host, PX * (2.0 if thick else 1.0), WIND[2], Z)
	var core: Line2D = K.line(host, PX, WIND[0] if thick else WIND[1], Z + 1)
	var tail: Line2D = K.line(host, PX, WIND[3], Z - 1)
	for l: Line2D in [body, core, tail]:
		l.visible = false
	var tw: Tween = body.create_tween()
	tw.tween_interval(delay)
	tw.tween_callback(func() -> void:
		for l: Line2D in [body, core, tail]: l.visible = true)
	tw.tween_method(func(u: float) -> void:
		var head: Vector2 = from.lerp(to, u)
		var len_now: float = length * minf(1.0, u * 3.0)
		body.points = PackedVector2Array([head, head - Vector2(dir * len_now * 0.7, 0.0)])
		core.points = PackedVector2Array([head, head - Vector2(dir * len_now * 0.35, 0.0)])
		tail.points = PackedVector2Array([head - Vector2(dir * len_now * 0.6, 0.0), head - Vector2(dir * len_now, 0.0)]), 0.0, 1.0, sec)
	tw.tween_callback(func() -> void:   # stepped fade: two steps, then gone
		for l: Line2D in [body, core, tail]: l.modulate.a = 0.5)
	tw.tween_interval(0.05)
	tw.tween_callback(func() -> void:
		for l: Line2D in [body, core, tail]: l.queue_free())


## A puff of ash where the wind hits (thrown on along `dir`).
static func puff(host: Node, at: Vector2, dir: float) -> void:
	var p: CPUParticles2D = _bits(host, 30, 0.55, Vector2(0.0, 120.0), Vector2(dir, -0.35), 70.0, 220.0, 620.0, ASH)
	p.damping_min = 300.0
	p.damping_max = 500.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(30.0, 110.0)
	K.fire(p, at)
	VfxKit.expire(host, p, 1.0)


## Bone ash spun up around the hero's feet for `life` s, drifting toward x_home (the vortex pulls it back to him).
static func swirl(host: Node, feet: Vector2, x_home: float, life: float) -> void:
	var dir: float = signf(x_home - feet.x)
	var s: CPUParticles2D = _bits(host, 54, 0.8, Vector2(dir * 520.0, -380.0), Vector2.UP, 40.0, 160.0, 360.0, ASH)
	s.one_shot = false
	s.explosiveness = 0.0
	s.local_coords = true
	s.orbit_velocity_min = 0.6
	s.orbit_velocity_max = 1.1
	s.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	s.emission_rect_extents = Vector2(110.0, 12.0)
	s.position = feet - Vector2(0.0, 18.0)
	s.emitting = true
	var wr: WeakRef = weakref(s)   # a WeakRef, not the emitter itself (see VfxKit.free_later)
	VfxKit.later(host, life, func() -> void:
		var e: CPUParticles2D = wr.get_ref() as CPUParticles2D
		if e != null: e.emitting = false)
	VfxKit.expire(host, s, life + 1.0)


## Mù Mờ lands: dark ash thrown over the hero's eyes.
static func blind(host: Node, head: Vector2) -> void:
	var p: CPUParticles2D = _bits(host, 34, 0.7, Vector2(0.0, -40.0), Vector2(-1.0, -0.2), 180.0, 120.0, 340.0, SOOT + [Color(SOOT[2], 0.0)])
	p.damping_min = 380.0
	p.damping_max = 560.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(46.0, 26.0)
	K.fire(p, head)
	VfxKit.expire(host, p, 1.2)


## The hero's buff shattered off him: shards in its colour and a violet cross glint.
static func torn(host: Node, chest: Vector2, col: Color) -> void:
	var p: CPUParticles2D = _bits(host, 36, 0.7, Vector2(0.0, 900.0), Vector2.UP, 180.0, 380.0, 760.0, [col.lightened(0.4), col, col.darkened(0.45)], true)
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(40.0, 80.0)
	K.fire(p, chest)
	VfxKit.expire(host, p, 1.2)
	VfxKit.flare(host, chest, Color("d46bff"), 170.0, 0.45, 0.5)


static func _bits(host: Node, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float, cols: Array, initial: bool = false) -> CPUParticles2D:
	var ramp: Array[Color] = []
	for c: Variant in cols: ramp.append(c as Color)
	var e: CPUParticles2D = K.emitter(host, K.pixel(), amount, life, grav, dir, spread, vmin, vmax, PX, PX * 1.5, K.steps(ramp), initial)
	e.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	e.z_as_relative = false
	e.z_index = Z
	return e
