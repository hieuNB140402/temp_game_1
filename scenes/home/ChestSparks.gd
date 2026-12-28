class_name ChestSparks
extends Node2D
## What flies out of a chest as it opens (ChestShow): blocks that burn from white to the colour of the rank, one triangle batch a frame.

const BIG: float = 10.0

var hot: Color = Color.WHITE
var mid: Color = Color.WHITE
var deep: Color = Color.BLACK

var ground: Rect2               # the top of the plinth, where the coins come to lie; beside it they fall on

var _all: Array[Dictionary] = []
var _coins: Array[Dictionary] = []
var _stars: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()
var _batch := TriBatch.new()


func _init() -> void: _rng.seed = 11


## `n` blocks thrown up and apart from `at`.
func burst(at: Vector2, n: int, force: float) -> void:
	for i: int in n:
		var a: float = _rng.randfn(0.0, 0.42)
		var v: float = force * _rng.randf_range(0.35, 1.0)
		_all.append({"p": at + Vector2(_rng.randf_range(-70.0, 70.0), _rng.randf_range(-10.0, 10.0)), "v": Vector2(sin(a), -cos(a)) * v, "g": 900.0,
			"t": 0.0, "for": _rng.randf_range(0.5, 1.25), "s": BIG if _rng.randf() < 0.3 else BIG * 0.6})


## Gold thrown out of the chest: it turns in the air, falls on the plinth, jumps once or twice and goes out. Every fifth is a cut stone in the colour of the rank.
func pour(at: Vector2, n: int, force: float) -> void:
	for i: int in n:
		var a: float = _rng.randfn(0.0, 0.5)
		_coins.append({"p": at + Vector2(_rng.randf_range(-80.0, 80.0), 0.0), "v": Vector2(sin(a) * 0.62, -cos(a)) * force * _rng.randf_range(0.5, 1.0), "t": -_rng.randf_range(0.0, 0.35), "for": _rng.randf_range(1.5, 2.6),
			"spin": _rng.randf_range(9.0, 17.0), "gem": i % 5 == 4, "y": _rng.randf_range(-0.7, 0.9), "s": 6.0 if _rng.randf() < 0.6 else 5.0})


## A star that opens and shuts: four points of light.
func star(at: Vector2) -> void: _stars.append({"p": at, "t": 0.0, "for": _rng.randf_range(0.35, 0.7), "s": _rng.randf_range(16.0, 40.0)})


func star_round(at: Vector2, near: float, far: float) -> void:
	var a: float = _rng.randf() * TAU
	star(at + Vector2(cos(a), sin(a)) * _rng.randf_range(near, far))


## One that hangs behind a thing in flight.
func trail(at: Vector2) -> void:
	_all.append({"p": at + Vector2(_rng.randf_range(-14.0, 14.0), _rng.randf_range(-14.0, 14.0)), "v": Vector2(_rng.randf_range(-30.0, 30.0), 40.0), "g": 60.0, "t": 0.0, "for": _rng.randf_range(0.25, 0.5), "s": BIG})


## Light drawn into the mouth in the dark beat before the lid goes.
func drawn_in(at: Vector2) -> void:
	var a: float = _rng.randf() * TAU
	var from: Vector2 = at + Vector2(cos(a), sin(a) * 0.8) * _rng.randf_range(230.0, 380.0)
	_all.append({"p": from, "v": (at - from) / 0.3, "g": 0.0, "t": 0.0, "for": 0.3, "s": BIG * 0.6})


## An ember that rises slowly out of the open chest.
func ember(at: Vector2) -> void:
	_all.append({"p": at + Vector2(_rng.randf_range(-190.0, 190.0), _rng.randf_range(-60.0, 40.0)), "v": Vector2(_rng.randf_range(-26.0, 26.0), _rng.randf_range(-130.0, -60.0)), "g": 0.0, "t": 0.0, "for": _rng.randf_range(1.2, 2.4), "s": BIG * 0.6})


func clear() -> void: _all.clear(); _coins.clear(); _stars.clear()


func _process(delta: float) -> void:
	if _all.is_empty() and not visible: return
	for s: Dictionary in _all:
		s["t"] = float(s["t"]) + delta
		s["v"] = (s["v"] as Vector2) * pow(0.35, delta) + Vector2(0.0, float(s["g"]) * delta)
		s["p"] = (s["p"] as Vector2) + (s["v"] as Vector2) * delta
	_all = _all.filter(func(s: Dictionary) -> bool: return float(s["t"]) < float(s["for"]))
	for c: Dictionary in _coins:
		c["t"] = float(c["t"]) + delta
		if float(c["t"]) < 0.0: continue
		var v: Vector2 = (c["v"] as Vector2) + Vector2(0.0, 1900.0 * delta)
		var p: Vector2 = (c["p"] as Vector2) + v * delta
		var out: float = absf(p.x - ground.get_center().x) / (ground.size.x * 0.5)
		var rest: float = ground.get_center().y + float(c["y"]) * ground.size.y * 0.5 * sqrt(maxf(0.0, 1.0 - out * out))
		if out < 1.0 and p.y > rest and v.y > 0.0:
			p.y = rest; v = Vector2(v.x * 0.55, -v.y * 0.34 if v.y > 260.0 else 0.0)
		c["p"] = p; c["v"] = v
	_coins = _coins.filter(func(c: Dictionary) -> bool: return float(c["t"]) < float(c["for"]))
	for s: Dictionary in _stars: s["t"] = float(s["t"]) + delta
	_stars = _stars.filter(func(s: Dictionary) -> bool: return float(s["t"]) < float(s["for"]))
	queue_redraw()


func _draw() -> void:
	for s: Dictionary in _all:
		var k: float = float(s["t"]) / float(s["for"])
		var side: float = float(s["s"]) if k < 0.7 else float(s["s"]) * 0.6
		var col: Color = Color(1.0, 0.98, 0.92) if k < 0.22 else (hot if k < 0.5 else (mid if k < 0.8 else mid.lerp(deep, 0.6)))
		_batch.rect(Rect2(((s["p"] as Vector2) - Vector2(side, side) * 0.5).snapped(Vector2(2.0, 2.0)), Vector2(side, side)), col)
	for c: Dictionary in _coins:
		if float(c["t"]) >= 0.0: _coin(c)
	for s: Dictionary in _stars:
		var k: float = sin(float(s["t"]) / float(s["for"]) * PI)
		var at: Vector2 = (s["p"] as Vector2).snapped(Vector2(2.0, 2.0))
		var reach: float = roundf(float(s["s"]) * k / 4.0) * 4.0
		for d: Vector2 in [Vector2(reach, 2.0), Vector2(2.0, reach)]: _batch.rect(Rect2(at - d, d * 2.0), hot)
		for d: Vector2 in [Vector2(reach * 0.45, 4.0), Vector2(4.0, reach * 0.45)]: _batch.rect(Rect2(at - d, d * 2.0), Color(1.0, 0.99, 0.94))
	_batch.flush(get_canvas_item())


## A coin of four rows, wide, narrow or on its edge as it turns; a stone is a small lozenge.
func _coin(c: Dictionary) -> void:
	var p: Vector2 = (c["p"] as Vector2).snapped(Vector2(2.0, 2.0))
	var u: float = float(c["s"])
	var turn: float = absf(cos(float(c["t"]) * float(c["spin"]))) if (c["v"] as Vector2).length() > 60.0 else 1.0
	var fade: bool = float(c["for"]) - float(c["t"]) < 0.25 and int(float(c["t"]) * 30.0) % 2 == 0   # it flickers out
	if fade: return
	if bool(c["gem"]):
		for r: Array in [[0.0, -1.5, 1.0, mid], [0.0, -0.5, 2.0, hot if turn > 0.5 else mid], [0.0, 0.5, 2.0, mid], [0.0, 1.5, 1.0, deep.lerp(mid, 0.5)]]:
			_batch.rect(Rect2(p + Vector2(-float(r[2]) * 0.5, float(r[1]) - 0.5) * u, Vector2(float(r[2]), 1.0) * u), r[3])
		return
	var w: float = 4.0 if turn > 0.66 else (2.0 if turn > 0.25 else 1.0)
	for r: Array in [[-1.5, maxf(1.0, w - 2.0), "ffe9a0"], [-0.5, w, "f2b63c"], [0.5, w, "d98a26"], [1.5, maxf(1.0, w - 2.0), "8e4a18"]]:
		_batch.rect(Rect2(p + Vector2(-float(r[1]) * 0.5, float(r[0]) - 0.5) * u, Vector2(float(r[1]), 1.0) * u), Color(str(r[2])))
	if w >= 4.0: _batch.rect(Rect2(p + Vector2(-1.0, -0.5) * u, Vector2(1.0, 1.0) * u), Color("fff6cf"))
