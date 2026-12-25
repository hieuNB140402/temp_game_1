class_name ArchiveKit
extends RefCounted
## Pieces of the ARCHIVE's reading pages (achievements, records, chronicle, Relics, dictionary): a gothic title, a stone card, a card to tap, the stones
## of an achievement's tiers, a war banner and a sheet of old paper.

const LIT: Color = Color(1.9, 1.35, 0.6)
const INK: Color = Color("241710")
const RED_INK: Color = Color("5a1712")


## A title in the gothic font; `room` shrinks it to that width.
static func title(txt: String, px: int, room: float = 0.0, centred: bool = false, tone: Color = UiTokens.GOLD_LIGHT) -> Label:
	var l: Label = ArchiveArt.text(txt, px, tone, centred)
	UiTokens.style(l, "title", tone)
	l.add_theme_font_size_override("font_size", px)
	if room > 0.0: UiKit.fit_font(l, room, px, 18)
	return l


## Writing on paper: dark, no outline.
static func ink(txt: String, px: int) -> Label:
	var l := Label.new()
	l.text = txt
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_override("font", UiTokens.bold_font())
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", INK)
	l.add_theme_constant_override("outline_size", 0)
	return l


static func card(lit: bool = false) -> Panel:
	var p := Panel.new()
	p.theme_type_variation = "Card"
	p.self_modulate = LIT if lit else Color.WHITE
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


static func put(c: Control, x: float, y: float, w: float, h: float) -> void:
	c.position = Vector2(x, y)
	c.size = Vector2(w, h)


## A wrapped text in a box of its own: anchored, so that it takes the box's width and never pushes it wider or taller.
static func boxed(l: Label) -> Control:
	var o := Control.new()
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	o.add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return o


static func icon(kind: String) -> TextureRect:
	var r: TextureRect = ArchiveArt.icon(kind, 0.0)
	r.custom_minimum_size = Vector2.ZERO
	return r


static func bar(value: float, most: float, top: Color = UiTokens.EMBER_LIGHT, bottom: Color = UiTokens.EMBER) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = maxf(most, 1.0)
	b.value = value
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	StoneBar.dress(b, top, bottom, 2.0)
	return b


## A stone card that is a button: `lit` gilds it.
class Tap extends Button:
	var face: Panel

	func _init(reason: String = "a card of the ARCHIVE") -> void:
		focus_mode = Control.FOCUS_NONE
		ButtonKit.card(self, reason)
		for s: String in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]: add_theme_stylebox_override(s, StyleBoxEmpty.new())
		face = ArchiveKit.card()
		face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(face)
		button_down.connect(func() -> void: modulate = Color(1.25, 1.25, 1.25))
		button_up.connect(func() -> void: modulate = Color.WHITE)

	func set_lit(on: bool) -> void: face.self_modulate = ArchiveKit.LIT if on else Color.WHITE


## The tiers of an achievement: a stone each on an iron chain, burning when reached, all gold at the last.
class Stones extends Control:
	var reached: int = 0
	var of: int = 3
	var px: float = 4.0

	func show_tiers(new_reached: int, new_of: int, new_px: float) -> Stones:
		reached = new_reached; of = new_of; px = new_px
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(float(of) * 10.0 - 1.0, 11.0) * px
		return self

	func _draw() -> void:
		var tb := TriBatch.new()
		tb.rect(Rect2(Vector2(4.0, 4.0) * px, Vector2(float(of - 1) * 10.0, 3.0) * px), SkillMarks.DARK["o"] as Color)
		tb.rect(Rect2(Vector2(4.0, 5.0) * px, Vector2(float(of - 1) * 10.0, 1.0) * px), Color("7a6a62"))
		for i: int in of:
			SkillMarks.stamp(tb, SkillMarks.GEM, Vector2(float(i) * 10.0, 0.0) * px, px, SkillMarks.FULL if reached >= of else (SkillMarks.LIT if i < reached else SkillMarks.DARK))
		tb.flush(get_canvas_item())


## A blood red war banner on a gilt rod, drawn in pixels of 4 pt, with a swallow tail.
class Banner extends Control:
	const PX: float = 4.0

	func _init() -> void: mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var tb := TriBatch.new()
		var w: int = int(size.x / PX)
		var h: int = int(size.y / PX)
		for x: int in range(1, w - 1):
			var end: int = h - 1 - maxi(0, int(w * 0.34) - absi(x - int(w * 0.5)))
			var red: Color = Color("7d1620").darkened(0.12 - 0.12 * sin(x * 0.55))
			var rim: bool = x <= 2 or x >= w - 3
			tb.rect(Rect2(Vector2(x, 2.0) * PX, Vector2(1.0, end - 2) * PX), Color("0b090e"))
			tb.rect(Rect2(Vector2(x, 3.0) * PX, Vector2(1.0, end - 4) * PX), Color("6b5638") if rim else red)
			if not rim: tb.rect(Rect2(Vector2(x, end - 2) * PX, Vector2(1.0, 1.0) * PX), Color("6b5638"))
		tb.rect(Rect2(Vector2.ZERO, Vector2(w, 4.0) * PX), Color("0b090e"))
		tb.rect(Rect2(Vector2(0.0, 1.0) * PX, Vector2(w, 1.0) * PX), Color("c98a3a"))
		tb.rect(Rect2(Vector2(0.0, 2.0) * PX, Vector2(w, 1.0) * PX), Color("7a5222"))
		tb.flush(get_canvas_item())


## A sheet of old paper with worn edges, as tall as what is written on it.
class Paper extends MarginContainer:
	const PX: float = 4.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		for s: Array in [["left", 64], ["right", 64], ["top", 34], ["bottom", 44]]: add_theme_constant_override("margin_" + str(s[0]), int(s[1]))
		resized.connect(queue_redraw)

	func _draw() -> void:
		var tb := TriBatch.new()
		var r := RandomNumberGenerator.new()
		r.seed = 7
		var w: int = int(size.x / PX)
		var h: int = int(size.y / PX)
		for y: int in h:
			var a: int = 2 + (r.randi() % 3 if y % 3 == 0 else 1)
			var z: int = 2 + (r.randi() % 3 if y % 4 == 0 else 1)
			var k: float = 0.2 - 0.2 * sin(PI * clampf(float(y) / h, 0.04, 0.96))
			var sheet: Color = Color("a08a64").darkened(k)
			var edge: Color = Color("5c4630").darkened(k)
			tb.rect(Rect2(Vector2(a - 1, y) * PX, Vector2(w - a - z + 2, 1.0) * PX), Color("120d0a"))
			tb.rect(Rect2(Vector2(a, y) * PX, Vector2(w - a - z, 1.0) * PX), edge if y < 2 or y > h - 3 else sheet)
			tb.rect(Rect2(Vector2(a, y) * PX, Vector2(3.0, 1.0) * PX), edge)
			tb.rect(Rect2(Vector2(w - z - 3, y) * PX, Vector2(3.0, 1.0) * PX), edge)
		for i: int in int(h * 0.8):   # fibres
			tb.rect(Rect2(Vector2(r.randi_range(8, w - 12), r.randi_range(4, maxi(5, h - 6))) * PX, Vector2(r.randi_range(1, 4), 1.0) * PX), Color(0.36, 0.26, 0.16, 0.22))
		tb.flush(get_canvas_item())
