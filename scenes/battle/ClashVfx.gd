class_name ClashVfx
extends RefCounted
## Procedural VFX for the parry / counter beats (see ClashFx): spark streaks, embers, the smear of the overhead chop, ground dust. No circles or rings (project rule).
## Everything animates in real time (ignore_time_scale) so sparks keep flying through the hit-stop, like in the Sekiro reference.

static func _tw(n: Node) -> Tween:
	return n.create_tween().set_ignore_time_scale(true)


static func _additive(n: CanvasItem) -> void:
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	n.material = mat


## Streak sparks: a bright head with a fading tail, thrown outward fast and shrinking. `aim` (radians) + `cone` limit the directions (cone = TAU for all around).
static func streaks(host: Node, p: Vector2, count: int, len_min: float, len_max: float, dist: float, head: Color, life: float, aim: float = 0.0, cone: float = TAU) -> void:
	for i: int in range(count):
		var a: float = aim + randf_range(-cone * 0.5, cone * 0.5)
		var d := Vector2(cos(a), sin(a))
		var line := Line2D.new()
		line.points = PackedVector2Array([Vector2.ZERO, Vector2(randf_range(len_min, len_max), 0.0)])
		var g := Gradient.new()
		g.set_color(0, Color(head.r, head.g * 0.55, head.b * 0.2, 0.0))
		g.set_color(1, head)
		line.gradient = g
		line.width = randf_range(2.0, 4.5)
		line.rotation = a
		line.position = p + d * randf_range(6.0, 26.0)
		line.z_index = 62
		_additive(line)
		host.add_child(line)
		var tw: Tween = _tw(line).set_parallel(true)
		tw.tween_property(line, "position", line.position + d * dist * randf_range(0.55, 1.0), life).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		tw.tween_property(line, "scale:x", 0.2, life)
		tw.tween_property(line, "modulate:a", 0.0, life * 0.45).set_delay(life * 0.55)
		tw.chain().tween_callback(line.queue_free)


## Embers that arc up and fall (they follow the game's time scale, so they hang in the slow-motion).
static func embers(host: Node, p: Vector2, count: int, col: Color) -> void:
	var c := CPUParticles2D.new()
	c.position = p
	c.z_index = 61
	c.one_shot = true
	c.explosiveness = 0.92
	c.amount = count
	c.lifetime = 0.8
	c.direction = Vector2(0.0, -1.0)
	c.spread = 130.0
	c.gravity = Vector2(0.0, 700.0)
	c.initial_velocity_min = 140.0
	c.initial_velocity_max = 460.0
	c.scale_amount_min = 3.0
	c.scale_amount_max = 6.0
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	g.colors = PackedColorArray([col, Color(1.0, 0.45, 0.1, 0.95), Color(0.45, 0.08, 0.02, 0.0)])
	c.color_ramp = g
	c.emitting = true
	host.add_child(c)
	c.finished.connect(c.queue_free)


## The smear of a katana sweep, drawn between the path of the blade tip and the path of a point nearer the hilt (both baked into rig.json by tools/rig/sample_sweep.gd, in
## rig px, one sample per `dt`). `shift` moves everything in world x (the body's lunge). The head grows along the path in `secs` (= the sampled duration), then it fades.
static func sweep(host: Node, rv: RigView, data: Dictionary, secs: float, shift: float) -> void:
	var tip: Array = _world(rv, data["tip"] as Array, shift)
	var layers: Array = [["mid", Color(1.0, 0.3, 0.05), Color(1.0, 0.62, 0.2)], ["near", Color(1.0, 0.82, 0.4), Color(1.0, 1.0, 0.92)]]
	var polys: Array[Polygon2D] = []
	var inner: Array = []
	for i: int in range(layers.size()):
		var poly := Polygon2D.new()
		poly.z_index = 64 + i
		_additive(poly)
		host.add_child(poly)
		polys.append(poly)
		inner.append(_world(rv, data[str((layers[i] as Array)[0])] as Array, shift))
	var tw: Tween = _tw(polys[0])
	tw.tween_method(func(k: float) -> void:
		var n: int = clampi(int(ceil(k * float(tip.size()))), 2, tip.size())
		for i: int in range(polys.size()):
			_strip(polys[i], tip, inner[i] as Array, n, (layers[i] as Array)[1] as Color, (layers[i] as Array)[2] as Color), 0.0, 1.0, secs)
	for poly: Polygon2D in polys:
		var fade: Tween = _tw(poly)
		fade.tween_interval(secs)
		fade.tween_property(poly, "modulate:a", 0.0, 0.2)
		fade.tween_callback(poly.queue_free)


static func _world(rv: RigView, pts: Array, shift: float) -> Array:
	var out: Array = []
	for p: Variant in pts:
		out.append(rv.rig_world(Vector2(float((p as Array)[0]), float((p as Array)[1]))) + Vector2(shift, 0.0))
	return out


## Fills the band between two paths up to sample `n`; transparent at the tail, opaque at the head.
static func _strip(poly: Polygon2D, outer: Array, inner: Array, n: int, tail: Color, head: Color) -> void:
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	for i: int in range(n):
		var k: float = float(i) / float(maxi(n - 1, 1))
		pts.append(outer[i] as Vector2)
		cols.append(Color(tail.lerp(head, k), pow(k, 1.7)))
	for i: int in range(n - 1, -1, -1):
		var k: float = float(i) / float(maxi(n - 1, 1))
		pts.append(inner[i] as Vector2)
		cols.append(Color(tail.lerp(head, k), pow(k, 1.7) * 0.85))
	poly.polygon = pts
	poly.vertex_colors = cols


## A puff of dust thrown sideways along the ground.
static func dust(host: Node, p: Vector2, count: int) -> void:
	var c := CPUParticles2D.new()
	c.position = p
	c.z_index = 12
	c.one_shot = true
	c.explosiveness = 0.95
	c.amount = count
	c.lifetime = 0.65
	c.direction = Vector2(0.0, -1.0)
	c.spread = 100.0
	c.gravity = Vector2(0.0, 120.0)
	c.initial_velocity_min = 90.0
	c.initial_velocity_max = 330.0
	c.scale_amount_min = 6.0
	c.scale_amount_max = 13.0
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 1.0])
	g.colors = PackedColorArray([Color(0.74, 0.68, 0.62, 0.8), Color(0.4, 0.37, 0.36, 0.0)])
	c.color_ramp = g
	c.emitting = true
	host.add_child(c)
	c.finished.connect(c.queue_free)
