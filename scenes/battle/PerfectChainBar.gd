class_name PerfectChainBar
extends Control
## The Perfect Chain counter: "PERFECT", its number and a thread of nine cut stones on a dark band that fades out at both ends. A stone lights with each
## Perfect; the ones that pay out (3, 6, 9) are bigger and gold. The newest one flashes. Drawn in one batch, and only when it changes.

const PX: float = 3.0
const H: float = 48.0
const W: float = 560.0
const FIRST: float = 214.0     # the centre of the first stone
const STEP: float = 30.0
const BAND: Color = Color(0.03, 0.03, 0.05, 0.72)
const ICE: Array[Color] = [Color("eafaff"), Color("8fdcff"), Color("3b8fd0"), Color("1c4a80")]     # glint, light, mid, dark
const GOLD: Array[Color] = [Color("fffbe0"), Color("ffd95e"), Color("d0912c"), Color("7a4a14")]
const EDGE: Color = Color("08080d")

var milestones: Array[int] = []
var pips: int = 9
var count: int = 0
var _flash: float = 0.0        # 1 as the newest stone lights, back to 0
var _word: Label
var _num: Label


func _init() -> void:
	custom_minimum_size = Vector2(W, H)
	size = custom_minimum_size
	pivot_offset = Vector2(110.0, H * 0.5)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_word = _label("caption", UiTokens.ICE_LIGHT, 12.0)
	_word.text = "PERFECT"
	_num = _label("number", UiTokens.TEXT, 138.0)
	_num.add_theme_font_size_override("font_size", 46)


func _label(role: String, col: Color, x: float) -> Label:
	var l := Label.new()
	UiTokens.style(l, role, col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(l)
	l.position = Vector2(x, 0.0)
	l.size = Vector2(80.0, H)
	return l


func show_count(n: int, paid: bool) -> void:
	var grew: bool = n > count
	count = n
	_num.text = "x%d" % n
	_num.add_theme_color_override("font_color", UiTokens.GOLD_LIGHT if paid else UiTokens.TEXT)
	if grew:
		create_tween().tween_method(_set_flash, 1.0, 0.0, 0.7 if paid else 0.4)
	queue_redraw()


func _set_flash(v: float) -> void:
	_flash = v
	queue_redraw()


func _draw() -> void:
	var tb := TriBatch.new()
	var clear := Color(BAND, 0.0)
	var mid: float = W * 0.78
	tb.rect(Rect2(0.0, 0.0, mid, H), BAND)
	_fade(tb, mid, W, 0.0, H, BAND, clear)
	_fade(tb, -44.0, 0.0, 0.0, H, clear, BAND)
	for y: float in [0.0, H - PX]:
		tb.rect(Rect2(0.0, y, mid, PX), Color(UiTokens.GOLD, 0.55))
		_fade(tb, mid, W, y, PX, Color(UiTokens.GOLD, 0.55), Color(UiTokens.GOLD, 0.0))
		_fade(tb, -44.0, 0.0, y, PX, Color(UiTokens.GOLD, 0.0), Color(UiTokens.GOLD, 0.55))
	var cy: float = H * 0.5
	var last: float = FIRST + STEP * float(pips - 1)
	tb.rect(Rect2(FIRST, cy - PX * 0.5, last - FIRST, PX), Color("2c2f3c"))
	if count > 1: tb.rect(Rect2(FIRST, cy - PX * 0.5, STEP * float(mini(count, pips) - 1), PX), ICE[2])
	for i: int in range(pips):
		_stone(tb, Vector2(FIRST + STEP * float(i), cy), milestones.has(i + 1), i < count, _flash if i == count - 1 else 0.0)
	tb.flush(get_canvas_item())


func _fade(tb: TriBatch, x: float, to: float, y: float, h: float, a: Color, b: Color) -> void:
	tb.poly(PackedVector2Array([Vector2(x, y), Vector2(to, y), Vector2(to, y + h), Vector2(x, y + h)]), PackedColorArray([a, b, b, a]))


## A diamond in whole pixels: a dark edge, light on the upper left, shade on the lower right, a glint; an unlit one is an empty socket.
func _stone(tb: TriBatch, at: Vector2, big: bool, lit: bool, flash: float) -> void:
	var r: int = 5 if big else 4
	var pal: Array[Color] = GOLD if big else ICE
	if flash > 0.0:
		_rows(tb, at, r + 1 + roundi(flash * 2.0), Color(pal[1], 0.45 * flash))
	_rows(tb, at, r, EDGE)
	if not lit:
		_rows(tb, at, r - 1, Color("6b4f22") if big else Color("333a4c"))
		_rows(tb, at, r - 2, Color("14141c"))
		return
	for y: int in range(-(r - 1), r):
		var w: int = r - 1 - absi(y)
		var hot: float = flash * 0.8
		tb.rect(_cells(at, -w, y, w + 1), (pal[1] if y <= 0 else pal[2]).lerp(Color.WHITE, hot))
		if w > 0: tb.rect(_cells(at, 1, y, w), (pal[2] if y <= 0 else pal[3]).lerp(Color.WHITE, hot))
	tb.rect(_cells(at, -1, -1, 1), pal[0])


func _rows(tb: TriBatch, at: Vector2, r: int, col: Color) -> void:
	for y: int in range(-r, r + 1):
		var w: int = r - absi(y)
		tb.rect(_cells(at, -w, y, w * 2 + 1), col)


func _cells(at: Vector2, x: int, y: int, n: int) -> Rect2:
	return Rect2(at + Vector2(float(x) - 0.5, float(y) - 0.5) * PX, Vector2(float(n), 1.0) * PX)
