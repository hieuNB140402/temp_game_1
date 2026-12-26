class_name CutsceneSky
extends Node2D
## The sky of a cutscene (CutsceneStage): the sun while it still lives, the dark that slides over it, the crown of the Black Eclipse, the black lightning;
## `air`: the ash that falls before everything. Drawn on the pixel grid of a fight in one batch; the black sun is the one of chapter 5.

const P: float = 4.0            # a pixel of the backgrounds, for what stands in the sky
const R: int = 25               # the sun, in those pixels (the disc of sun.png)
const FLAKES: int = 130
const SUN: Array[Color] = [Color("fff6dc"), Color("f6dfa6"), Color("d8b478")]

var sun_at: Vector2 = Vector2.ZERO: set = _set_sun
var air: Node2D = Node2D.new()
var _crown: Sprite2D
var _batch: TriBatch
var _snow: TriBatch
var _num: Dictionary = {}
var _t: float = 0.0
var _fallen: float = 0.0          # the ash's own clock: it stands still when the ash hangs in the air
var _bolts: Array[Dictionary] = []   # {at, size, secs, left, seed}


func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	air.draw.connect(_draw_ash)


func _set_sun(at: Vector2) -> void:
	sun_at = at
	if _crown != null: _crown.position = at


func _ready() -> void:
	_batch = TriBatch.new(); _snow = TriBatch.new()
	_crown = Sprite2D.new()
	_crown.texture = load("res://assets/sprites/vfx/sky/sun.png") as Texture2D
	_crown.hframes = 8; _crown.scale = Vector2(P, P); _crown.position = sun_at; _crown.modulate.a = 0.0
	add_child(_crown)


func show_as(num: Dictionary) -> void:
	_num = num
	_crown.modulate.a = float(num["crown"])
	queue_redraw(); air.queue_redraw()


func _process(delta: float) -> void:
	_t += delta; _fallen += delta * float(_num.get("fall", 1.0))
	for b: Dictionary in _bolts: b["left"] = float(b["left"]) - delta
	_bolts = _bolts.filter(func(b: Dictionary) -> bool: return float(b["left"]) > 0.0)
	_crown.frame = int(_t * 7.0) % 8


func strike(at: Vector2, size_: float, secs: float) -> void: _bolts.append({"at": at, "size": size_, "secs": secs, "left": secs, "seed": int(at.x)})


func _draw() -> void:
	if _num.is_empty() or sun_at == Vector2.ZERO: return
	var gone: float = float(_num["cover"])
	var lit: float = float(_num["light"])
	if gone < 1.0 or _crown.modulate.a < 1.0:
		var shift: float = (1.0 - gone) * float(R * 2 + 4)     # the dark comes from the upper left
		for y: int in range(-R, R + 1):
			var half: int = int(sqrt(float(R * R - y * y)))
			var run: int = -half
			while run <= half:
				var c: int = _tone(run, y, shift)
				var to: int = run
				while to < half and _tone(to + 1, y, shift) == c: to += 1
				var col: Color = Color("0b070c") if c < 0 else SUN[c]
				_batch.rect(Rect2(sun_at + Vector2(run, y) * P, Vector2(to - run + 1, 1) * P), Color(col.r * lit, col.g * lit, col.b * lit))
				run = to + 1
	for b: Dictionary in _bolts: _lightning(b)
	_batch.flush(get_canvas_item())


func _tone(x: int, y: int, shift: float) -> int:
	if Vector2(float(x) + shift * 0.86, float(y) + shift * 0.5).length() <= float(R) + 0.5: return -1
	var d: float = Vector2(x, y).length() / float(R)
	return 0 if d < 0.72 else (1 if d < 0.9 else 2)


## Black, thick, with a rim that burns violet; its shape jumps every 75 ms, its forks with it.
func _lightning(b: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	var gone: float = float(b["secs"]) - float(b["left"])
	rng.seed = int(b["seed"]) + int(gone / 0.075)
	var big: float = float(b["size"])
	var a: float = clampf(float(b["left"]) / 0.16, 0.0, 1.0)
	var main: Array[Vector2] = _path(rng, sun_at + Vector2(0.0, float(R) * P), b["at"] as Vector2, 9, 88.0)
	var forks: Array = []
	for i: int in range(1, 8 if big > 1.0 else 7):
		if big <= 1.0 and i in [1, 4]: continue
		var from: Vector2 = main[i]
		forks.append(_path(rng, from, from + Vector2(rng.randf_range(90.0, 230.0) * (1.0 if i % 2 == 0 else -1.0), rng.randf_range(90.0, 210.0)) * minf(big, 1.7), 5, 34.0))
	for pass_: int in range(3):
		var col: Color = [Color("4a1f7a"), Color("b67cf0"), Color("09050f")][pass_]
		var w: int = int(float([15, 11, 7][pass_]) * big)
		_trace(main, w, Color(col, a))
		for f: Array in forks: _trace(f, maxi(1, w - int(6.0 * big)), Color(col, a))


func _path(rng: RandomNumberGenerator, from: Vector2, to: Vector2, n: int, wild: float) -> Array[Vector2]:
	var out: Array[Vector2] = [from]
	var side: Vector2 = (to - from).orthogonal().normalized()
	for i: int in range(1, n): out.append(from.lerp(to, float(i) / float(n)) + side * rng.randf_range(-wild, wild) * (1.0 - float(i) / float(n) * 0.6))
	out.append(to)
	return out


## A line of square pixels, `w` of them wide.
func _trace(pts: Array, w: int, col: Color) -> void:
	for i: int in range(pts.size() - 1):
		var a: Vector2 = pts[i] as Vector2
		var b: Vector2 = pts[i + 1] as Vector2
		var y0: int = int(minf(a.y, b.y) / P); var y1: int = int(maxf(a.y, b.y) / P)
		for y: int in range(y0, y1 + 1):
			var u0: float = clampf((float(y) * P - a.y) / (b.y - a.y), 0.0, 1.0) if absf(b.y - a.y) > 1.0 else 0.0
			var u1: float = clampf((float(y + 1) * P - a.y) / (b.y - a.y), 0.0, 1.0) if absf(b.y - a.y) > 1.0 else 1.0
			var x0: float = lerpf(a.x, b.x, minf(u0, u1)); var x1: float = lerpf(a.x, b.x, maxf(u0, u1))
			var l: int = int(minf(x0, x1) / P) - w / 2
			var r: int = int(maxf(x0, x1) / P) + w / 2
			_batch.rect(Rect2(Vector2(l, y) * P, Vector2(r - l + 1, 1) * P), col)


## Large slow flakes near, small ones far; the wind takes them to the right.
func _draw_ash() -> void:
	var much: float = float(_num.get("ash", 0.0))
	if much <= 0.0 or _snow == null: return
	for i: int in range(ceili(float(FLAKES) * much)):
		var h: float = fposmod(sin(float(i) * 12.9898) * 43758.5453, 1.0)
		var k: float = fposmod(sin(float(i) * 78.233) * 24634.6345, 1.0)
		var near: int = 1 + int(k * 2.6)
		var fall: float = 46.0 + 44.0 * float(near) * (0.7 + h * 0.6)
		var y: float = fposmod(h * 1700.0 + _fallen * fall, 1700.0) - 60.0
		var x: float = fposmod(k * 1300.0 + _fallen * 16.0 * float(near) + sin(_t * (0.6 + h) + h * 9.0) * 26.0, 1200.0) - 60.0
		var col: Color = Color("8d8494").lerp(Color("cfc6cc"), k) if i % 5 != 0 else Color("6a4c80")
		_snow.rect(Rect2(snappedf(x, P), snappedf(y, P), P * float(near), P * float(maxi(1, near - i % 2))), Color(col, 0.9 * clampf(float(FLAKES) * much - float(i), 0.0, 1.0)))
	_snow.flush(air.get_canvas_item())
