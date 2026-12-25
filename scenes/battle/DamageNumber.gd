class_name DamageNumber
extends Node2D
## One number of a fight in the game's own digits (art_src/ui_numbers/make_digits.py), drawn in pixels of the fighters' own size: it grows and shrinks by whole points a pixel, so
## its squares stay square. It bursts out, too large for a moment, settles, then goes in its own time; the next blow's bursts out over it and sends it into the dark (cover).
## A critical one tears a dark star open behind it (make_crit.py), starts white-hot and stays longer.

enum Tone { BLOW, CRIT, TAKEN, HEAL }
const SHEET: Texture2D = preload("res://assets/sprites/ui/numbers/digits.png")
const PX: float = 5.0   # points a drawn pixel, as on the fighters
const CELL: Vector2 = Vector2(19, 26)
const BASE: Array[float] = [18.0, 23.0, 18.0, 18.0]   # a row's foot, from the top of the cell: the node stands there, so a burst grows upwards
const SMALL: Array[int] = [10, 7, 9, 9, 10, 10, 10, 9, 10, 9, 9]   # the ink of 0 to 9 and +, from 1 px in
const LARGE: Array[int] = [13, 10, 13, 13, 13, 13, 12, 12, 13, 13, 12]   # a critical blow has larger letters
const HOLD_SEC: Array[float] = [0.22, 0.5, 0.3, 0.45]   # how long it stands at full size, by tone
const GO_SEC: float = 0.3
const STAR: Texture2D = preload("res://assets/sprites/ui/numbers/crit.png")
const STAR_CELL: Vector2 = Vector2(90, 64)
const STAR_FPS: float = 24.0
const HOT_SEC: float = 0.07   # a critical number is white as it comes out

var value: int = 0
var tone: Tone = Tone.BLOW
var covered: bool = false
var hero: bool = false   # over the hero (HitNumbers)
var off: Vector2 = Vector2.ZERO   # its step to the side of the common place (HitNumbers)
var big: float = 0.2:   # 1 = its own size
	set(v):
		var turn: bool = roundf(v * PX) != roundf(big * PX)
		big = v
		if turn: queue_redraw()
var _tw: Tween
var _age: float = 0.0:   # of the star and the white heat, in real seconds
	set(v):
		var turn: bool = int(v * STAR_FPS) != int(_age * STAR_FPS) or (v < HOT_SEC) != (_age < HOT_SEC)
		_age = v
		if turn: queue_redraw()


func burst(n: int, kind: Tone) -> void:
	value = n; tone = kind
	process_mode = Node.PROCESS_MODE_ALWAYS   # it comes out while a critical blow holds the fight still (HitNumbers.hold)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	queue_redraw()
	_tw = create_tween().set_ignore_time_scale(true)
	_tw.tween_property(self, "big", 1.6 if kind == Tone.CRIT else 1.4, 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tw.tween_property(self, "big", 1.0, 0.11).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_tw.tween_interval(HOLD_SEC[kind])
	_tw.tween_callback(_go.bind(GO_SEC))
	if kind == Tone.CRIT: create_tween().set_ignore_time_scale(true).tween_property(self, "_age", 1.0, 1.0)


func _go(secs: float) -> void:
	if _tw != null: _tw.kill()
	_tw = create_tween().set_ignore_time_scale(true)
	_tw.tween_property(self, "big", 0.5, secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN if secs > 0.25 else Tween.EASE_OUT)
	_tw.parallel().tween_property(self, "modulate:a", 0.0, secs * 0.6).set_delay(secs * 0.4)
	_tw.tween_callback(queue_free)


## The next number has come out over this one: it darkens and sinks away behind it, so the two never read as one.
func cover() -> void:
	if covered: return
	covered = true
	modulate = Color(0.36, 0.3, 0.34, modulate.a)
	_go(0.24)


## More damage in the very same frame: the one number says both.
func add(n: int, kind: Tone) -> void:
	value += n
	if kind == Tone.CRIT: tone = kind
	queue_redraw()


## The cells of its characters in the sheet.
static func _cells(n: int, kind: Tone) -> Array[int]:
	var out: Array[int] = []
	if kind == Tone.HEAL: out.append(10)
	for c: String in str(n): out.append(int(c))
	return out


## In points, at its own size.
static func width_of(n: int, kind: Tone) -> float:
	var w: int = 1
	for d: int in _cells(n, kind): w += (LARGE if kind == Tone.CRIT else SMALL)[d] + 1
	return float(w) * PX


func _draw() -> void:
	var px: float = maxf(1.0, roundf(big * PX))
	var f: int = int(_age * STAR_FPS)
	if tone == Tone.CRIT and f < int(STAR.get_width() / STAR_CELL.x):
		draw_texture_rect_region(STAR, Rect2(Vector2(-STAR_CELL.x * 0.5, -12.0 - STAR_CELL.y * 0.5) * px, STAR_CELL * px), Rect2(Vector2(float(f) * STAR_CELL.x, 0), STAR_CELL))
	var ink: Color = Color(2.6, 2.6, 2.6) if tone == Tone.CRIT and _age < HOT_SEC else Color.WHITE
	var x: float = -floorf(width_of(value, tone) / PX * 0.5)
	for d: int in _cells(value, tone):
		draw_texture_rect_region(SHEET, Rect2(Vector2(x, -BASE[tone]) * px, CELL * px), Rect2(Vector2(d, tone) * CELL, CELL), ink)
		x += float((LARGE if tone == Tone.CRIT else SMALL)[d] + 1)
