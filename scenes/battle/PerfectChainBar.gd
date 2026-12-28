class_name PerfectChainBar
extends Control
## The Perfect Chain counter: "PERFECT", its number and a thread of nine cut stones on a dark band that fades out at both ends. A stone lights with each
## Perfect; the ones that pay out (3, 6, 9) are bigger and gold. The newest one flashes. Beside it, what the next one that pays gives; a tap on the bar
## (its "?") tells it all (RunSheet.open_perfect). Drawn in one batch, and only when it changes.

signal tapped

const PX: float = 3.0
const H: float = 48.0
const TAP_H: float = 92.0
const W: float = 940.0
const SIGNS_END: float = 1020.0     # where the last sign ends: under the pause button's right edge
const SIGN: Vector2 = Vector2(68.0, 62.0)   # the "?" and the RulesButton's face
const SIGN_Y: float = (H - 62.0) * 0.5
const SIGN_GAP: float = 12.0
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
var _help: Label
var _word: Label
var _num: Label
var _next: RichTextLabel       # "At 3: next hit +20%"
var _told: String = ""


func _init() -> void:
	custom_minimum_size = Vector2(W, H)
	size = custom_minimum_size
	pivot_offset = Vector2(110.0, H * 0.5)
	mouse_filter = Control.MOUSE_FILTER_STOP   # a tap anywhere on it
	_word = _label("caption", UiTokens.ICE_LIGHT)
	_word.text = "PERFECT"
	_num = _label("number", UiTokens.TEXT)
	_num.add_theme_font_size_override("font_size", 46)
	_help = Label.new()   # a sign, not a button: the whole bar takes the tap
	_help.name = "PerfectHelp"
	_help.text = "?"
	_help.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _help.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_help.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_help.add_theme_stylebox_override("normal", ButtonKit.box("secondary"))
	_help.add_theme_font_size_override("font_size", 32)
	add_child(_help)
	_help.size = SIGN
	make_room(false)


## The "?" is the last sign on the bar, or stands before the RulesButton.
func make_room(rules: bool) -> void:
	var x: float = SIGNS_END - SIGN.x - ((SIGN.x + SIGN_GAP) if rules else 0.0)
	if is_equal_approx(_help.position.x, x): return
	_help.position = Vector2(x, SIGN_Y)
	if _next != null: _told = ""; _tell(count, false)   # its line has another width now


## A finger needs more than the band's 48 px: it takes taps up to TAP_H above its lower edge.
func _has_point(at: Vector2) -> bool: return Rect2(-44.0, H - TAP_H, _help.position.x + SIGN.x + 44.0, TAP_H).has_point(at)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		accept_event(); tapped.emit()


## The next reward in words; as one is paid, what it just gave.
func _tell(n: int, paid: bool) -> void:
	var at: int = n
	if not paid:
		at = milestones[0] if not milestones.is_empty() else 0
		for m: int in milestones:
			if m > n: at = m; break
	var txt: String = CombatMech.milestone_text(at) if paid else Loc.t("At %d: %s") % [at, CombatMech.milestone_text(at)]
	if txt == _told: return
	_told = txt
	if _next != null: _next.queue_free()
	_next = SkillText.label(txt, 26)
	_next.fit_content = false; _next.autowrap_mode = TextServer.AUTOWRAP_OFF   # one line: wrapped before it has its width, it broke after every letter ("At")
	_next.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_next)
	_next.position = Vector2(FIRST + STEP * float(pips - 1) + 34.0, 6.0); _next.size = Vector2(minf(W, _help.position.x) - 8.0 - _next.position.x, H - 8.0)
	var wide: float = maxf(1.0, _next.get_content_width())
	for fs: int in range(clampi(ceili(26.0 * _next.size.x / wide) + 1, 18, 26), 17, -1):   # a longer text gets a smaller face, never a cut
		_next.add_theme_font_size_override("normal_font_size", fs); _next.add_theme_font_size_override("bold_font_size", fs + 1)
		if _next.get_content_width() <= _next.size.x: break


func _label(role: String, col: Color) -> Label:
	var l := Label.new()
	UiTokens.style(l, role, col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l


## The word begins on the bar's edge, over the energy's number; the count stands half way between it and the first stone. Both have their letters, not their
## boxes, on the stones' middle: the box of the large number is taller than the bar, so left to itself it hung 7 px too low.
func _line_up() -> void:
	for l: Label in [_word, _num]: l.reset_size()
	var stone: float = FIRST - 4.5 * PX
	_word.position = Vector2(0.0, _ink_y(_word, _word.text))
	_num.position = Vector2(roundf((_word.size.x + stone - _num.size.x) * 0.5), _ink_y(_num, "0"))


## Where a label stands for the letters of `like` to have their middle on the bar's.
static func _ink_y(l: Label, like: String) -> float:
	var t := TextLine.new()
	t.add_string(l.atr(like), l.get_theme_font("font"), l.get_theme_font_size("font_size"))
	var ts: TextServer = TextServerManager.get_primary_interface()
	var top: float = INF; var low: float = -INF
	for g: Dictionary in ts.shaped_text_get_glyphs(t.get_rid()):
		if not (g["font_rid"] as RID).is_valid(): continue
		var fs := Vector2i(int(g["font_size"]), 0)
		var y: float = ts.font_get_glyph_offset(g["font_rid"], fs, int(g["index"])).y + (g["offset"] as Vector2).y
		top = minf(top, y); low = maxf(low, y + ts.font_get_glyph_size(g["font_rid"], fs, int(g["index"])).y)
	if top > low: return roundf((H - l.size.y) * 0.5)
	return roundf(H * 0.5 - (l.size.y - t.get_line_ascent() - t.get_line_descent()) * 0.5 - t.get_line_ascent() - (top + low) * 0.5)   # a label keeps room for the taller spare fonts, half of it above


func show_count(n: int, paid: bool) -> void:
	var grew: bool = n > count
	count = n
	_num.text = "x%d" % n; _line_up()
	_tell(n, paid)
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
