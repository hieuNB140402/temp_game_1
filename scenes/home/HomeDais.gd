class_name HomeDais
extends Node2D
## The plinth the hero stands on, out of the ruined church of the background: worn flagstones over a blind arcade, runes that smoulder in
## their groove, and candles (art_src/ui_home/make_dais.py paints the sheet). `front` holds only the candles before the hero.
## Its origin is the middle of the top. HomeScenery steps it.

const SHEET: String = "res://assets/sprites/ui/home_dais.png"
const CELL: Vector2 = Vector2(164.0, 59.0)    # the plinth, then its glow under it, then a row of candles and flames
const MIDDLE: Vector2 = Vector2(82.0, 20.0)
const U: float = 4.3                          # points a pixel at scale 1
const TOP: Vector2 = Vector2(286.0, 76.0) / U # the half axes of the top, in pixels
const CANDLES: Array = [[-2.70, 0.84, 0], [-2.16, 0.90, 1], [-0.88, 0.90, 2], [0.30, 0.84, 1], [1.04, 0.92, 2], [2.20, 0.90, 0], [2.92, 0.82, 2]]   # angle, way out, kind
const WICKS: Array = [[[4, 10], [7, 7], [10, 11]], [[5, 8], [9, 11], [12, 10]], [[4, 12], [7, 9], [10, 7]]]
const FLAME_FPS: float = 9.0

var _glow: Sprite2D
var _flames: Array[Sprite2D] = []
var _t: float = 0.0
var _frame: int = -1


func _init(front: bool) -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if not front:
		_part(Rect2(Vector2.ZERO, CELL), -MIDDLE)
		_glow = _part(Rect2(Vector2(0.0, CELL.y), CELL), -MIDDLE)
	var row: float = CELL.y * 2.0
	for c: Array in CANDLES:
		var a: float = float(c[0])
		if (sin(a) > 0.2) != front:
			continue
		var kind: int = int(c[2])
		var at: Vector2 = (ring_point(a, float(c[1])) - Vector2(7.0, 15.0)).round()
		_part(Rect2(float(kind) * 16.0, row, 15.0, 16.0), at)
		for w: Array in WICKS[kind]:
			_flames.append(_part(Rect2(48.0, row, 5.0, 5.0), at + Vector2(float(w[0]) - 2.0, float(w[1]) - 4.0)))


func _part(region: Rect2, at: Vector2) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(SHEET) as Texture2D
	s.region_enabled = true
	s.region_rect = region
	s.centered = false
	s.position = at
	add_child(s)
	return s


## A point on the top at angle `a` (0 = right, PI/2 = towards the viewer), `f` of the way out to its rim, in this node's pixels.
static func ring_point(a: float, f: float) -> Vector2:
	return Vector2(cos(a), sin(a)) * TOP * f


func place(feet: Vector2, k: float) -> void:
	position = feet.round()
	scale = Vector2.ONE * maxf(2.0, roundf(U * k))
	step(0.0)


func step(delta: float) -> void:
	_t += delta
	var f: int = floori(_t * FLAME_FPS)
	if f == _frame:
		return
	_frame = f
	for i: int in _flames.size():
		_flames[i].region_rect.position.x = 48.0 + 6.0 * float((f + i * 5 + i / 3) % 6)
	if _glow != null:   # it breathes like embers
		_glow.modulate.a = 0.72 + 0.2 * sin(float(f) * 0.16) + 0.08 * sin(float(f) * 0.41)
