class_name VeyrathGraveFx
extends RefCounted
## The arena effects of Mưa Khí Mộ Địa (VeyrathGraveHud plays them), all on a 5 px pixel grid with hard edges and ordered dithering:
##   Mist   the grave mist: two banks of the grave_mist shader (behind the fighters, and a thin skin in front of their feet) that roll in
##          from Veyrath's side with a billow on the front, cover the floor through the attack and dither away after it.
##   tell   where the spikes will burst: cracks run out from under the hero, a violet ring glows and pulses, motes rise; it flashes as they burst.
##   burst  the spikes' debris: stone chips, bone flakes and violet sparks thrown up.   pour  mist falling off the blade.   puff  mist
##          billowing round the hero when it engulfs him.   drain  a buff losing a turn: a ring of its colour closing on him, motes falling.

const CELL: float = 5.0
const VIOLET: Color = Color("b442e8")
const PINK: Color = Color("ff4d9b")
const PALE: Color = Color("f4d6ff")
const INK: Color = Color("2a1038")
const MIST: Array[Color] = [Color("8f7aa8"), Color("5c4a74"), Color("3a2c4a")]
const BONE: Color = Color("e2cfa6")
const STONE: Color = Color("59453b")
const SAND: Color = Color("9e825e")
const BAYER: Array[int] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]


static func dither(x: int, y: int) -> float:
	return (float(BAYER[(y & 3) * 4 + (x & 3)]) + 0.5) / 16.0


## The grave mist: a controller (a child of the HUD node) for the two shader banks it adds to the arena.
class Mist extends Node:
	const SHADER: Shader = preload("res://assets/shaders/grave_mist.gdshader")
	const X0: float = -40.0
	const Y0: float = 820.0
	const W: float = 1160.0
	const ROWS: int = 50
	var front_x: float = 9999.0
	var crest: float = 1.0
	var dens: float = 1.0
	var _mats: Array[ShaderMaterial] = []
	var _layers: Array[Node2D] = []

	func setup(world: Node2D, hero: Node2D) -> void:
		var cells := Vector2i(ceili(W / CELL), ROWS)
		for layer: int in range(2):
			var n := Node2D.new()
			n.name = "GraveMist%d" % layer
			n.z_index = 0 if layer == 0 else 6
			var vp := SubViewport.new()
			vp.size = cells
			vp.transparent_bg = true
			vp.disable_3d = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			var rect := ColorRect.new()
			rect.size = Vector2(cells)
			var mat := ShaderMaterial.new()
			mat.shader = SHADER
			mat.set_shader_parameter("cells", Vector2(cells))
			mat.set_shader_parameter("floor_row", (hero.global_position.y - Y0) / CELL)
			mat.set_shader_parameter("layer", float(layer))
			rect.material = mat
			vp.add_child(rect)
			n.add_child(vp)
			var spr := Sprite2D.new()
			spr.texture = vp.get_texture()
			spr.centered = false
			spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			spr.scale = Vector2(CELL, CELL)
			spr.position = Vector2(X0, Y0)
			n.add_child(spr)
			world.add_child(n)
			if layer == 0: world.move_child(n, hero.get_index())   # behind both fighters (the enemy comes after the hero)
			_mats.append(mat)
			_layers.append(n)
		_push()

	## The front rolls from x `from` to `to` in `sec`, and on at that speed off the left of the screen; then the billow settles.
	func roll(from: float, to: float, sec: float) -> void:
		front_x = from
		var speed: float = (from - to) / maxf(0.01, sec)
		var tw: Tween = create_tween()
		tw.tween_property(self, "front_x", X0 - 60.0, (from - X0 + 60.0) / maxf(1.0, speed))
		tw.tween_property(self, "crest", 0.25, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

	func clear(sec: float) -> void:
		var tw: Tween = create_tween()
		tw.tween_property(self, "dens", 0.0, sec)
		tw.tween_callback(free_all)

	func free_all() -> void:
		for n: Node2D in _layers:
			if is_instance_valid(n): n.queue_free()
		_layers.clear()
		queue_free()

	func _process(_delta: float) -> void:
		_push()

	func _push() -> void:
		for m: ShaderMaterial in _mats:
			m.set_shader_parameter("front", (front_x - X0) / CELL)
			m.set_shader_parameter("crest", crest)
			m.set_shader_parameter("dens", dens)


## Cracks and a glowing ring on the floor where the spikes will burst. spots: x offsets (px) of each burst from `pos`.
class _Tell extends Node2D:
	var life: float = 0.5
	var spots: Array[float] = [0.0]
	var rx: float = 130.0
	var _t: float = 0.0
	var _cracks: Array = []   # per spot: [[Vector2i cell, ...] per crack]

	func build(seed_i: int) -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = seed_i
		for s: float in spots:
			var list: Array = []
			for k: int in range(7):
				var ang: float = TAU * float(k) / 7.0 + rng.randf_range(-0.3, 0.3)
				var dir := Vector2(cos(ang), sin(ang) * 0.24)
				var p := Vector2(s, 0.0)
				var cells: Array[Vector2i] = []
				var n: int = int(rx / CELL * rng.randf_range(0.7, 1.0))
				for i: int in range(n):
					p += dir * CELL + Vector2(rng.randf_range(-0.6, 0.6), rng.randf_range(-0.5, 0.5)) * CELL * 0.6
					var c := Vector2i(roundi(p.x / CELL), roundi(p.y / CELL))
					if cells.is_empty() or cells[cells.size() - 1] != c: cells.append(c)
				list.append(cells)
			_cracks.append(list)

	func _process(delta: float) -> void:
		_t += delta
		if _t > life + 0.12:
			queue_free()
			return
		queue_redraw()

	func _draw() -> void:
		var u: float = clampf(_t / life, 0.0, 1.0)
		var flash: bool = _t >= life
		var pulse: float = 0.5 + 0.5 * sin(_t * 26.0)
		for si: int in range(spots.size()):
			var sx: float = spots[si]
			var r: float = rx * (0.45 + 0.55 * u)
			var ry: float = r * 0.3
			var keep: float = (0.2 + 0.5 * u + 0.15 * pulse) * (0.0 if flash else 1.0)
			var gx: int = ceili(r / CELL)
			var gy: int = ceili(ry / CELL)
			for y: int in range(-gy, gy + 1):
				for x: int in range(-gx, gx + 1):
					var e: float = pow(float(x) * CELL / r, 2.0) + pow(float(y) * CELL / maxf(1.0, ry), 2.0)
					if e > 1.0: continue
					var cx: int = x + roundi(sx / CELL)
					var rim: bool = e > 0.6
					if rim and VeyrathGraveFx.dither(cx, y) < 0.35 + 0.65 * u: _cell(cx, y, Color(VIOLET.lerp(PINK, 0.4 + 0.6 * pulse * u), 1.0))
					elif VeyrathGraveFx.dither(cx, y) < keep * (1.0 - e * 0.5): _cell(cx, y, Color(VIOLET, 0.85))
			var shown: float = clampf(u * 1.4, 0.0, 1.0)
			for crack: Variant in _cracks[si]:
				var cells: Array = crack as Array
				var n: int = int(float(cells.size()) * shown)
				for i: int in range(n):
					var c: Vector2i = cells[i]
					var hot: bool = flash or (u > 0.75 and pulse > 0.5)
					_cell(c.x, c.y - 0, PALE if hot else (PINK if i < n - 1 else VIOLET))
					_cell(c.x, c.y + 1, INK)
			for m: int in range(9):   # motes rising off the glow
				var ph: float = fmod(_t * 1.6 + float(m) * 0.37 + float(si) * 0.21, 1.0)
				var mx: int = roundi((sx + (float(m) - 4.0) * r * 0.2) / CELL)
				if u > 0.15: _cell(mx, -roundi(ph * 26.0) - (m % 3), Color(PINK if m % 2 == 0 else PALE, 1.0 - ph * 0.8))

	func _cell(x: int, y: int, col: Color) -> void:
		draw_rect(Rect2(Vector2(float(x), float(y)) * CELL - Vector2(CELL, CELL) * 0.5, Vector2(CELL, CELL)), col)


## A ring of a buff's colour closing on the hero (a turn drained away).
class _Ring extends Node2D:
	var col: Color = Color.WHITE
	var _t: float = 0.0
	const SEC: float = 0.45

	func _process(delta: float) -> void:
		_t += delta
		if _t > SEC: queue_free()
		else: queue_redraw()

	func _draw() -> void:
		var u: float = _t / SEC
		var r: float = lerpf(170.0, 36.0, u * u)
		var n: int = ceili(r * TAU / CELL)
		for i: int in range(n):
			var a: float = TAU * float(i) / float(n)
			var p := Vector2(cos(a) * r, sin(a) * r * 0.9)
			var c := Vector2i(roundi(p.x / CELL), roundi(p.y / CELL))
			if VeyrathGraveFx.dither(c.x, c.y) > 1.0 - u * 0.8: continue
			draw_rect(Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)), col if i % 3 else PALE)


static func tell(world: Node2D, pos: Vector2, spots: Array[float], radius: float, life: float) -> void:
	var t := _Tell.new()
	t.life = life
	t.spots = spots
	t.rx = radius
	t.z_index = 12
	t.build(int(pos.x) + spots.size() * 31)
	world.add_child(t)
	t.global_position = pos


static func burst(world: Node2D, pos: Vector2, spots: Array[float]) -> void:
	for s: float in spots:
		var at: Vector2 = pos + Vector2(s, 0.0)
		var stone := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 16, 0.7, Vector2(0, 1500), Vector2.UP, 40.0, 420.0, 820.0, 5.0, 10.0,
				EnemyFxKit.steps([STONE, SAND, STONE]), true)
		var bone := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 10, 0.8, Vector2(0, 1300), Vector2.UP, 55.0, 380.0, 760.0, 5.0, 8.0,
				EnemyFxKit.steps([BONE, BONE, Color(BONE, 0.0)]))
		var spark := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 14, 0.5, Vector2(0, 400), Vector2.UP, 70.0, 300.0, 700.0, 5.0, 5.0,
				EnemyFxKit.steps([PALE, PINK, VIOLET, Color(VIOLET, 0.0)]))
		for e: CPUParticles2D in [stone, bone, spark]:
			EnemyFxKit.fire(e, at + Vector2(0.0, -10.0))
			VfxKit.expire(world, e, 1.2)


static func pour(world: Node2D, at: Vector2) -> void:
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 36, 0.55, Vector2(0, 1100), Vector2.DOWN, 50.0, 60.0, 260.0, 5.0, 11.0,
			EnemyFxKit.steps([MIST[0], MIST[1], MIST[2], Color(MIST[2], 0.0)]))
	e.explosiveness = 0.35
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(40.0, 30.0)
	EnemyFxKit.fire(e, at)
	VfxKit.expire(world, e, 1.0)


static func puff(world: Node2D, at: Vector2) -> void:
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 30, 0.7, Vector2(0, -120), Vector2.UP, 80.0, 120.0, 330.0, 6.0, 12.0,
			EnemyFxKit.steps([MIST[0], Color("c89be8"), MIST[1], Color(MIST[2], 0.0)]))
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(70.0, 20.0)
	EnemyFxKit.fire(e, at)
	VfxKit.expire(world, e, 1.0)


static func drain(world: Node2D, chest: Vector2, col: Color) -> void:
	var r := _Ring.new()
	r.col = col
	r.z_index = 40
	world.add_child(r)
	r.global_position = chest
	var e := EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 18, 0.8, Vector2(0, 700), Vector2.DOWN, 60.0, 40.0, 180.0, 5.0, 8.0,
			EnemyFxKit.steps([PALE, col, Color(col, 0.0)]))
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(50.0, 70.0)
	VfxKit.later(world, 0.3, func() -> void: EnemyFxKit.fire(e, chest))
	VfxKit.expire(world, e, 1.4)
