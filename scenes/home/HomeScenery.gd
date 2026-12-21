class_name HomeScenery
extends Control
## The Home hub's scenery, drawn in code over the background art (the owner's mock-up, 2026-12-21): a two-tier stone dais with
## a glowing rune ring, pixel fires around the ring, two wall torches that light the pillars beside them, and rising embers.
## Two instances: the back one (behind the hero) draws the dais, the ring, the far fires and the torches; `front` draws the near
## fires and the embers over the hero's feet. It redraws at FPS steps, like hand-animated pixel fire.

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


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rng.seed = 7


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_t += delta
	if front:
		_step_embers(delta)
	var f: int = floori(_t * FPS)
	if f != _frame:
		_frame = f
		queue_redraw()


func place(feet: Vector2, hero_scale: float, torch_points: Array[Vector2]) -> void:
	centre = feet
	k = hero_scale / 1.5
	torches = torch_points
	queue_redraw()


func _draw() -> void:
	var tq: float = float(_frame) / FPS
	if not front:
		if moon_r > 1.0:
			_moon()
		for i: int in torches.size():
			_torch(torches[i], i == 0, tq)
		_dais(tq)
	for i: int in range(FIRES):
		var a: float = TAU * (float(i) + 0.5) / float(FIRES) + 0.31
		var near: bool = sin(a) > 0.2
		if near == front:
			_fire(_ring_point(a, 0.86), (0.95 + 0.45 * (sin(a) * 0.5 + 0.5)) * k, tq, float(i) * 1.7)
	if front:
		for e: Dictionary in _embers:
			var age: float = float(e["age"]) / float(e["life"])
			var col: Color = FIRE[3].lerp(FIRE[1], clampf(age * 2.0, 0.0, 1.0)).lerp(FIRE[0], clampf(age * 2.0 - 1.0, 0.0, 1.0))
			var s: float = P * k * (1.0 if age < 0.6 else 0.6)
			draw_rect(Rect2(((e["pos"] as Vector2) - Vector2(s, s) * 0.5).snappedf(2.0), Vector2(s, s)), Color(col, 1.0 - age * age))


## A pale pixel moon behind the ruin's clouds: a halo, the disc in rows of art pixels, a few dark seas, and cloud bands
## of the sky's own colour drifting over its lower half.
func _moon() -> void:
	for i: int in range(6):
		draw_circle(moon, moon_r * (2.6 - float(i) * 0.26), Color(0.62, 0.72, 0.9, 0.035))
	var px: float = maxf(3.0, roundf(moon_r / 13.0))
	var rows: int = roundi(moon_r / px)
	for j: int in range(-rows, rows):
		var half: float = roundf(sqrt(maxf(0.0, float(rows * rows) - (float(j) + 0.5) * (float(j) + 0.5))))
		draw_rect(Rect2(moon.x - half * px, moon.y + float(j) * px, half * 2.0 * px, px), Color("c3cbd8"))
		var lit: float = roundf(half * 0.72)
		draw_rect(Rect2(moon.x - half * px, moon.y + float(j) * px, (half + lit) * px * 0.9, px), Color("dde3ec"))
	for sea: Array in [[-0.35, -0.3, 0.26], [0.25, 0.1, 0.34], [-0.2, 0.42, 0.2], [0.45, -0.45, 0.14]]:
		draw_circle(moon + Vector2(float(sea[0]), float(sea[1])) * moon_r, float(sea[2]) * moon_r, Color(0.56, 0.61, 0.7, 0.55))
	for band: Array in [[0.45, 1.5, 0.2, 0.0], [0.78, 1.9, 0.26, 1.7], [0.1, 1.1, 0.12, 3.1]]:
		var drift: float = sin(float(_frame) / FPS * 0.12 + float(band[3])) * moon_r * 0.25
		draw_colored_polygon(_ellipse(moon + Vector2(drift, float(band[0]) * moon_r), float(band[1]) * moon_r, float(band[2]) * moon_r), Color(0.2, 0.23, 0.3, 0.6))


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
func _tier(c: Vector2, rx: float, ry: float, wall: float) -> void:
	var low: PackedVector2Array = _ellipse(c + Vector2(0.0, wall), rx, ry, 0.0, PI)
	var rim: PackedVector2Array = _ellipse(c, rx, ry, PI, 0.0)   # the same arc, walked back
	low.append_array(rim)
	draw_colored_polygon(low, STONE_SIDE)
	draw_polyline(_ellipse(c + Vector2(0.0, wall * 0.5), rx, ry, 0.12, PI - 0.12), STONE_DEEP, 3.0)
	for i: int in range(1, 16):   # the joints between blocks, staggered between the two courses
		for course: int in range(2):
			var a: float = PI * (float(i) + 0.5 * float(course)) / 16.0
			var top: Vector2 = c + Vector2(cos(a) * rx, sin(a) * ry + wall * 0.5 * float(course))
			draw_rect(Rect2(top.snappedf(3.0), Vector2(3.0, wall * 0.5)), STONE_DEEP)
	draw_polyline(_ellipse(c + Vector2(0.0, wall), rx, ry, 0.0, PI), Color(0, 0, 0, 0.7), 4.0)
	draw_colored_polygon(_ellipse(c, rx, ry), STONE_TOP)
	draw_polyline(_ellipse(c, rx, ry), STONE_LIT, 3.0)


func _dais(tq: float) -> void:
	var pulse: float = 0.6 + 0.4 * sin(tq * 2.2)
	draw_colored_polygon(_ellipse(centre + Vector2(0.0, 70.0 * k), 400.0 * k, 104.0 * k), Color(0, 0, 0, 0.5))
	_tier(centre + Vector2(0.0, 32.0 * k), 350.0 * k, 94.0 * k, 30.0 * k)
	_tier(centre, 286.0 * k, 76.0 * k, 32.0 * k)
	for f: float in [0.34, 0.62]:   # paving rings and the joints of the slabs between them
		draw_polyline(_ellipse(centre, 286.0 * k * f, 76.0 * k * f), STONE_SIDE, 3.0)
	for i: int in range(12):
		var a: float = TAU * float(i) / 12.0 + 0.2
		draw_line(_ring_point(a, 0.34).snappedf(3.0), _ring_point(a, 0.62).snappedf(3.0), STONE_SIDE, 3.0)
	draw_colored_polygon(_ellipse(centre, 286.0 * k * 0.33, 76.0 * k * 0.33), STONE_LIT.darkened(0.25))
	draw_colored_polygon(_ellipse(centre, 286.0 * k * 0.98, 76.0 * k * 0.98), Color(1.0, 0.5, 0.15, 0.07 + 0.05 * pulse))   # the fires' light on the stone
	for f: float in [0.72, 0.96]:   # the rune ring: two lines of light with glyphs between them
		draw_polyline(_ellipse(centre, 286.0 * k * f, 76.0 * k * f), Color(1.0, 0.45, 0.1, 0.2 * pulse), 14.0 * k)
		draw_polyline(_ellipse(centre, 286.0 * k * f, 76.0 * k * f), Color(1.0, 0.66, 0.22, 0.6 + 0.4 * pulse), 4.0)
	for i: int in range(18):
		var a: float = TAU * (float(i) + 0.5) / 18.0 + tq * 0.05
		var at: Vector2 = _ring_point(a, 0.84)
		var u: float = 6.0 * k
		for s: Array in GLYPHS[i % GLYPHS.size()]:
			draw_rect(Rect2((at + Vector2(float(s[0]) - 1.5, (float(s[1]) - 1.5) * 0.55) * u).snappedf(1.0), Vector2(float(s[2]) * u, float(s[3]) * u * 0.55)),
				Color(1.0, 0.78, 0.32, 0.5 + 0.45 * pulse))


## A pixel flame standing on `base`: three nested bodies (red, orange, yellow) and a white-hot heart, swaying with height.
func _fire(base: Vector2, s: float, tq: float, phase: float) -> void:
	var px: float = maxf(2.0, roundf(P * s))
	var tall: int = 12 + roundi(1.6 * sin(tq * 9.0 + phase) + 1.2 * sin(tq * 13.0 + phase * 2.3))
	for i: int in range(5):   # its light: soft, brightest at the fire
		draw_circle(base + Vector2(0.0, -px * 4.0), px * (15.0 - float(i) * 2.5), Color(1.0, 0.45, 0.1, 0.028))
	draw_rect(Rect2(base.x - 3.0 * px, base.y - px * 0.5, 6.0 * px, px), FIRE[0].darkened(0.35))   # the coals it stands on
	for layer: int in range(4):
		var rows: int = tall - layer * 3
		for i: int in range(maxi(0, rows)):
			var half: float = float(PROFILE[mini(PROFILE.size() - 1, roundi(float(i) * float(PROFILE.size()) / float(maxi(1, rows))))]) - float(layer) * 0.75
			if half < 0.4:
				continue
			var sway: float = roundf(sin(tq * 6.0 + phase + float(i) * 0.5) * float(i) * 0.17)
			draw_rect(Rect2(base.x + (sway - half) * px, base.y - float(i + 1 + layer) * px, half * 2.0 * px, px + 0.5), FIRE[layer])


## A wall torch: an iron arm and cup on the pillar (`left`: the pillar is on its left), its fire, and the light it throws.
func _torch(cup: Vector2, left: bool, tq: float) -> void:
	var u: float = 7.0 * k
	var d: float = -1.0 if left else 1.0   # towards the wall
	var flick: float = 0.85 + 0.15 * sin(tq * 8.0 + cup.x)
	for i: int in range(9):   # the light on the pillar: soft, brightest at the fire
		draw_circle(cup + Vector2(0.0, -6.0 * u), (300.0 - float(i) * 30.0) * k, Color(1.0, 0.5, 0.15, 0.024 * flick))
	var iron := Color("2a2830")
	var edge := Color("6a6470")
	draw_rect(Rect2(cup.x + d * 5.0 * u - u, cup.y - 3.0 * u, 2.0 * u, 13.0 * u), iron)          # the plate on the wall
	draw_rect(Rect2(cup.x + d * 5.0 * u - u, cup.y - 3.0 * u, 2.0 * u, u * 0.5), edge)
	draw_rect(Rect2(minf(cup.x, cup.x + d * 5.0 * u), cup.y + 4.0 * u, 5.0 * u, 1.5 * u), iron)   # the arm
	draw_rect(Rect2(cup.x - 0.75 * u, cup.y + 1.5 * u, 1.5 * u, 4.0 * u), iron)                   # the stem
	draw_colored_polygon(PackedVector2Array([cup + Vector2(-3.0 * u, -u), cup + Vector2(3.0 * u, -u), cup + Vector2(2.0 * u, 2.0 * u), cup + Vector2(-2.0 * u, 2.0 * u)]), iron)
	draw_rect(Rect2(cup.x - 3.0 * u, cup.y - u, 6.0 * u, u * 0.6), edge)
	_fire(cup + Vector2(0.0, -u * 0.6), 1.25 * k, tq, cup.x)


func _step_embers(delta: float) -> void:
	if _embers.size() < 16 and _rng.randf() < delta * 7.0:
		var a: float = _rng.randf() * TAU
		_embers.append({"pos": _ring_point(a, 0.86) + Vector2(0.0, -30.0 * k), "age": 0.0, "life": _rng.randf_range(1.6, 3.2),
			"vx": _rng.randf_range(-14.0, 14.0), "vy": _rng.randf_range(-70.0, -34.0), "ph": _rng.randf() * TAU})
	for e: Dictionary in _embers:
		e["age"] = float(e["age"]) + delta
		e["pos"] = (e["pos"] as Vector2) + Vector2(float(e["vx"]) + sin(float(e["age"]) * 3.0 + float(e["ph"])) * 18.0, float(e["vy"])) * delta * k
	_embers = _embers.filter(func(e: Dictionary) -> bool: return float(e["age"]) < float(e["life"]))
