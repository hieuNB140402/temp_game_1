class_name HomeScenery
extends Control
## The Home hub's scenery, drawn in code over the background art (the owner's mock-up, 2026-12-21): a two-tier stone dais with
## a glowing rune ring, pixel fires around the ring, two wall torches that light the pillars beside them, and rising embers.
## Two instances: the back one (behind the hero) draws the dais, the ring, the far fires and the torches; `front` draws the near
## fires and the embers over the hero's feet. It redraws at FPS steps, like hand-animated pixel fire. To keep a step cheap, what stands
## still (the moon, the dais, the ring) is drawn once on layers of its own, the ring's pulse is those layers' alpha, and the soft lights
## are one small texture.

const FPS: float = 14.0
const P: float = 5.0                          # one fire pixel at scale 1 (the hero's art pixel)
const STONE_TOP: Color = Color("4b4954")
const STONE_LIT: Color = Color("6d6a78")
const STONE_SIDE: Color = Color("2f2d38")
const STONE_DEEP: Color = Color("16151c")
const FIRE: Array[Color] = [Color("b3261a"), Color("f0661e"), Color("ffb62e"), Color("fff0a6")]
const PROFILE: Array[int] = [2, 3, 3, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1]   # half-width of a flame, row by row from its base
const FIRES: int = 10
const GLYPHS: Array = [[[0, 0, 1, 3], [1, 1, 1, 1]], [[0, 0, 3, 1], [1, 1, 1, 2]], [[0, 0, 1, 3], [2, 0, 1, 3], [1, 1, 1, 1]], [[1, 0, 1, 3], [0, 2, 3, 1]],
	[[0, 0, 3, 1], [0, 2, 3, 1], [1, 1, 1, 1]], [[0, 0, 1, 2], [2, 1, 1, 2], [1, 1, 1, 1]]]

var front: bool = false
var centre: Vector2 = Vector2(540.0, 800.0)   # the middle of the dais top (the hero's feet)
var k: float = 1.0                            # the hero's scale / 1.5
var torches: Array[Vector2] = []              # the torch cups, in this control's coordinates
var moon: Vector2 = Vector2.ZERO              # the moon's middle in this control's coordinates (the back layer draws it)
var moon_r: float = 0.0

var _t: float = 0.0
var _frame: int = -1
var _embers: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()
var _still: Array[Node2D] = []                # the layers drawn once
var _moving: Array[Node2D] = []               # the layers drawn again every step
var _light: Node2D                            # the fires' light on the stone, and the two rings of light: only their alpha changes
var _glow: Node2D
var _line: Node2D
static var _soft: Dictionary = {}             # number of nested discs -> their texture


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rng.seed = 7


## The layers, back to front: the moon, the torches (walls), the dais, its light, the ring, then the fires and glyphs on top.
func _ready() -> void:
	if front:
		_layer(_draw_fires, false)
		return
	_layer(_draw_moon, true)
	_layer(_draw_walls, false)
	_layer(_draw_dais, true)
	_light = _layer(_draw_light, true)
	_glow = _layer(_draw_ring.bind(14.0, Color(1.0, 0.45, 0.1)), true)
	_line = _layer(_draw_ring.bind(4.0, Color(1.0, 0.66, 0.22)), true)
	_layer(_draw_fires, false)


func _layer(paint: Callable, still: bool) -> Node2D:
	var n := Node2D.new()
	n.draw.connect(func() -> void: paint.call(n))
	add_child(n)
	if still: _still.append(n)
	else: _moving.append(n)
	return n


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_t += delta
	if front:
		_step_embers(delta)
	var f: int = floori(_t * FPS)
	if f != _frame:
		_frame = f
		for n: Node2D in _moving: n.queue_redraw()
		if _light != null:
			var pulse: float = 0.6 + 0.4 * sin(float(_frame) / FPS * 2.2)
			_light.modulate.a = 0.07 + 0.05 * pulse
			_glow.modulate.a = 0.2 * pulse
			_line.modulate.a = 0.6 + 0.4 * pulse


func place(feet: Vector2, hero_scale: float, torch_points: Array[Vector2]) -> void:
	centre = feet
	k = hero_scale / 1.5
	torches = torch_points
	for n: Node2D in _still + _moving: n.queue_redraw()


func _draw_fires(n: Node2D) -> void:
	var tq: float = float(_frame) / FPS
	if not front:
		_glyphs(n, tq)
	var at: Array = []
	for i: int in range(FIRES):
		var a: float = TAU * (float(i) + 0.5) / float(FIRES) + 0.31
		if (sin(a) > 0.2) == front:
			at.append([_ring_point(a, 0.86), (0.95 + 0.45 * (sin(a) * 0.5 + 0.5)) * k, float(i) * 1.7])
	for f: Array in at:
		_fire_light(n, f[0] as Vector2, float(f[1]))
	for f: Array in at:
		_fire(n, f[0] as Vector2, float(f[1]), tq, float(f[2]))
	for e: Dictionary in _embers:
		var age: float = float(e["age"]) / float(e["life"])
		var col: Color = FIRE[3].lerp(FIRE[1], clampf(age * 2.0, 0.0, 1.0)).lerp(FIRE[0], clampf(age * 2.0 - 1.0, 0.0, 1.0))
		var s: float = P * k * (1.0 if age < 0.6 else 0.6)
		n.draw_rect(Rect2(((e["pos"] as Vector2) - Vector2(s, s) * 0.5).snappedf(2.0), Vector2(s, s)), Color(col, 1.0 - age * age))


func _draw_walls(n: Node2D) -> void:
	var tq: float = float(_frame) / FPS
	if moon_r > 1.0:
		_clouds(n)
	for c: Vector2 in torches:   # the light on the pillars, then the iron and the flames
		var u: float = 7.0 * k
		_soft_disc(n, c + Vector2(0.0, -6.0 * u), 300.0 * k, 9, 0.1, 0.024, Color(1.0, 0.5, 0.15, 0.85 + 0.15 * sin(tq * 8.0 + c.x)))
		_fire_light(n, c + Vector2(0.0, -u * 0.6), 1.25 * k)
	for i: int in torches.size():
		_torch(n, torches[i], i == 0, tq)


## `steps` nested discs, the biggest of radius `r`, each `step` of it smaller than the last and `alpha` strong: a soft light, as one texture.
func _soft_disc(n: Node2D, at: Vector2, r: float, steps: int, step: float, alpha: float, tint: Color) -> void:
	var key: String = "%d/%.3f/%.3f" % [steps, step, alpha]
	if not _soft.has(key):
		var size: int = 128
		var img: Image = Image.create(size, size, false, Image.FORMAT_RGBA8)
		for y: int in size:
			for x: int in size:
				var d: float = Vector2(float(x) - 63.5, float(y) - 63.5).length() / 63.0
				var under: float = 1.0
				for i: int in steps:
					under *= 1.0 - alpha * clampf((1.0 - step * float(i) - d) * 63.0 + 0.5, 0.0, 1.0)
				img.set_pixel(x, y, Color(1.0, 1.0, 1.0, 1.0 - under))
		_soft[key] = ImageTexture.create_from_image(img)
	n.draw_texture_rect(_soft[key] as Texture2D, Rect2(at - Vector2(r, r) * 64.0 / 63.0, Vector2(r, r) * 128.0 / 63.0), false, tint)


## A pale pixel moon behind the ruin's clouds: a halo, the disc in rows of art pixels and a few dark seas.
func _draw_moon(n: Node2D) -> void:
	if moon_r <= 1.0:
		return
	_soft_disc(n, moon, moon_r * 2.6, 6, 0.1, 0.035, Color(0.62, 0.72, 0.9))
	var px: float = maxf(3.0, roundf(moon_r / 13.0))
	var rows: int = roundi(moon_r / px)
	for j: int in range(-rows, rows):
		var half: float = roundf(sqrt(maxf(0.0, float(rows * rows) - (float(j) + 0.5) * (float(j) + 0.5))))
		n.draw_rect(Rect2(moon.x - half * px, moon.y + float(j) * px, half * 2.0 * px, px), Color("c3cbd8"))
		var lit: float = roundf(half * 0.72)
		n.draw_rect(Rect2(moon.x - half * px, moon.y + float(j) * px, (half + lit) * px * 0.9, px), Color("dde3ec"))
	var tb := TriBatch.new()
	for sea: Array in [[-0.35, -0.3, 0.26], [0.25, 0.1, 0.34], [-0.2, 0.42, 0.2], [0.45, -0.45, 0.14]]:
		tb.poly(_round(moon + Vector2(float(sea[0]), float(sea[1])) * moon_r, float(sea[2]) * moon_r), PackedColorArray([Color(0.56, 0.61, 0.7, 0.55)]))
	tb.flush(n.get_canvas_item())


## Cloud bands of the sky's own colour drifting over the moon's lower half.
func _clouds(n: Node2D) -> void:
	var tb := TriBatch.new()
	for band: Array in [[0.45, 1.5, 0.2, 0.0], [0.78, 1.9, 0.26, 1.7], [0.1, 1.1, 0.12, 3.1]]:
		var drift: float = sin(float(_frame) / FPS * 0.12 + float(band[3])) * moon_r * 0.25
		tb.poly(_ellipse(moon + Vector2(drift, float(band[0]) * moon_r), float(band[1]) * moon_r, float(band[2]) * moon_r), PackedColorArray([Color(0.2, 0.23, 0.3, 0.6)]))
	tb.flush(n.get_canvas_item())


func _round(c: Vector2, r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i: int in 40: pts.append(c + Vector2.from_angle(TAU * float(i) / 40.0) * r)
	return pts


## A point on the dais top at angle `a` (0 = right, PI/2 = towards the viewer), `f` of the way out to its rim.
func _ring_point(a: float, f: float) -> Vector2:
	return centre + Vector2(cos(a) * 286.0 * f, sin(a) * 76.0 * f) * k


func _ellipse(c: Vector2, rx: float, ry: float, from: float = 0.0, to: float = TAU) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var n: int = 56
	for i: int in range(n + 1):
		var a: float = lerpf(from, to, float(i) / float(n))
		pts.append((c + Vector2(cos(a) * rx, sin(a) * ry)).snappedf(3.0))
	return pts


## One tier: its lit top, and a wall of stone blocks below the near half of its rim.
func _tier(tb: TriBatch, c: Vector2, rx: float, ry: float, wall: float) -> void:
	var low: PackedVector2Array = _ellipse(c + Vector2(0.0, wall), rx, ry, 0.0, PI)
	var rim: PackedVector2Array = _ellipse(c, rx, ry, 0.0, PI)
	for i: int in range(low.size() - 1):   # the wall in slices: as one shape it is not convex
		tb.poly(PackedVector2Array([rim[i], rim[i + 1], low[i + 1], low[i]]), PackedColorArray([STONE_SIDE]))
	tb.polyline(_ellipse(c + Vector2(0.0, wall * 0.5), rx, ry, 0.12, PI - 0.12), STONE_DEEP, 3.0, 0.0)
	for i: int in range(1, 16):   # the joints between blocks, staggered between the two courses
		for course: int in range(2):
			var a: float = PI * (float(i) + 0.5 * float(course)) / 16.0
			var top: Vector2 = c + Vector2(cos(a) * rx, sin(a) * ry + wall * 0.5 * float(course))
			tb.rect(Rect2(top.snappedf(3.0), Vector2(3.0, wall * 0.5)), STONE_DEEP)
	tb.polyline(low, Color(0, 0, 0, 0.7), 4.0, 0.0)
	tb.poly(_ellipse(c, rx, ry), PackedColorArray([STONE_TOP]))
	tb.polyline(_ellipse(c, rx, ry), STONE_LIT, 3.0, 0.0)


func _draw_dais(n: Node2D) -> void:
	var tb := TriBatch.new()
	tb.poly(_ellipse(centre + Vector2(0.0, 70.0 * k), 400.0 * k, 104.0 * k), PackedColorArray([Color(0, 0, 0, 0.5)]))
	_tier(tb, centre + Vector2(0.0, 32.0 * k), 350.0 * k, 94.0 * k, 30.0 * k)
	_tier(tb, centre, 286.0 * k, 76.0 * k, 32.0 * k)
	for f: float in [0.34, 0.62]:   # paving rings and the joints of the slabs between them
		tb.polyline(_ellipse(centre, 286.0 * k * f, 76.0 * k * f), STONE_SIDE, 3.0, 0.0)
	for i: int in range(12):
		var a: float = TAU * float(i) / 12.0 + 0.2
		tb.polyline(PackedVector2Array([_ring_point(a, 0.34).snappedf(3.0), _ring_point(a, 0.62).snappedf(3.0)]), STONE_SIDE, 3.0, 0.0)
	tb.poly(_ellipse(centre, 286.0 * k * 0.33, 76.0 * k * 0.33), PackedColorArray([STONE_LIT.darkened(0.25)]))
	tb.flush(n.get_canvas_item())


func _draw_light(n: Node2D) -> void:   # the fires' light on the stone
	var tb := TriBatch.new()
	tb.poly(_ellipse(centre, 286.0 * k * 0.98, 76.0 * k * 0.98), PackedColorArray([Color(1.0, 0.5, 0.15)]))
	tb.flush(n.get_canvas_item())


func _draw_ring(n: Node2D, width: float, col: Color) -> void:   # the rune ring: two lines of light with glyphs between them
	var tb := TriBatch.new()
	for f: float in [0.72, 0.96]:
		tb.polyline(_ellipse(centre, 286.0 * k * f, 76.0 * k * f), col, width * k if width > 4.0 else width, 0.0)
	tb.flush(n.get_canvas_item())


func _glyphs(n: Node2D, tq: float) -> void:
	var pulse: float = 0.6 + 0.4 * sin(tq * 2.2)
	for i: int in range(18):
		var a: float = TAU * (float(i) + 0.5) / 18.0 + tq * 0.05
		var at: Vector2 = _ring_point(a, 0.84)
		var u: float = 6.0 * k
		for s: Array in GLYPHS[i % GLYPHS.size()]:
			n.draw_rect(Rect2((at + Vector2(float(s[0]) - 1.5, (float(s[1]) - 1.5) * 0.55) * u).snappedf(1.0), Vector2(float(s[2]) * u, float(s[3]) * u * 0.55)),
				Color(1.0, 0.78, 0.32, 0.5 + 0.45 * pulse))


func _fire_light(n: Node2D, base: Vector2, s: float) -> void:   # soft, brightest at the fire
	var px: float = maxf(2.0, roundf(P * s))
	_soft_disc(n, base + Vector2(0.0, -px * 4.0), px * 15.0, 5, 2.5 / 15.0, 0.028, Color(1.0, 0.45, 0.1))


## A pixel flame standing on `base`: three nested bodies (red, orange, yellow) and a white-hot heart, swaying with height.
func _fire(n: Node2D, base: Vector2, s: float, tq: float, phase: float) -> void:
	var px: float = maxf(2.0, roundf(P * s))
	var tall: int = 12 + roundi(1.6 * sin(tq * 9.0 + phase) + 1.2 * sin(tq * 13.0 + phase * 2.3))
	n.draw_rect(Rect2(base.x - 3.0 * px, base.y - px * 0.5, 6.0 * px, px), FIRE[0].darkened(0.35))   # the coals it stands on
	for layer: int in range(4):
		var rows: int = tall - layer * 3
		for i: int in range(maxi(0, rows)):
			var half: float = float(PROFILE[mini(PROFILE.size() - 1, roundi(float(i) * float(PROFILE.size()) / float(maxi(1, rows))))]) - float(layer) * 0.75
			if half < 0.4:
				continue
			var sway: float = roundf(sin(tq * 6.0 + phase + float(i) * 0.5) * float(i) * 0.17)
			n.draw_rect(Rect2(base.x + (sway - half) * px, base.y - float(i + 1 + layer) * px, half * 2.0 * px, px + 0.5), FIRE[layer])


## A wall torch: an iron arm and cup on the pillar (`left`: the pillar is on its left), its fire, and the light it throws.
func _torch(n: Node2D, cup: Vector2, left: bool, tq: float) -> void:
	var u: float = 7.0 * k
	var d: float = -1.0 if left else 1.0   # towards the wall
	var iron := Color("2a2830")
	var edge := Color("6a6470")
	n.draw_rect(Rect2(cup.x + d * 5.0 * u - u, cup.y - 3.0 * u, 2.0 * u, 13.0 * u), iron)          # the plate on the wall
	n.draw_rect(Rect2(cup.x + d * 5.0 * u - u, cup.y - 3.0 * u, 2.0 * u, u * 0.5), edge)
	n.draw_rect(Rect2(minf(cup.x, cup.x + d * 5.0 * u), cup.y + 4.0 * u, 5.0 * u, 1.5 * u), iron)   # the arm
	n.draw_rect(Rect2(cup.x - 0.75 * u, cup.y + 1.5 * u, 1.5 * u, 4.0 * u), iron)                   # the stem
	var tb := TriBatch.new()
	tb.poly(PackedVector2Array([cup + Vector2(-3.0 * u, -u), cup + Vector2(3.0 * u, -u), cup + Vector2(2.0 * u, 2.0 * u), cup + Vector2(-2.0 * u, 2.0 * u)]), PackedColorArray([iron]))
	tb.flush(n.get_canvas_item())
	n.draw_rect(Rect2(cup.x - 3.0 * u, cup.y - u, 6.0 * u, u * 0.6), edge)
	_fire(n, cup + Vector2(0.0, -u * 0.6), 1.25 * k, tq, cup.x)


func _step_embers(delta: float) -> void:
	if _embers.size() < 16 and _rng.randf() < delta * 7.0:
		var a: float = _rng.randf() * TAU
		_embers.append({"pos": _ring_point(a, 0.86) + Vector2(0.0, -30.0 * k), "age": 0.0, "life": _rng.randf_range(1.6, 3.2),
			"vx": _rng.randf_range(-14.0, 14.0), "vy": _rng.randf_range(-70.0, -34.0), "ph": _rng.randf() * TAU})
	for e: Dictionary in _embers:
		e["age"] = float(e["age"]) + delta
		e["pos"] = (e["pos"] as Vector2) + Vector2(float(e["vx"]) + sin(float(e["age"]) * 3.0 + float(e["ph"])) * 18.0, float(e["vy"])) * delta * k
	_embers = _embers.filter(func(e: Dictionary) -> bool: return float(e["age"]) < float(e["life"]))
