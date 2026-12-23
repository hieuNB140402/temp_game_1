class_name HomeChrome
extends RefCounted
## The Home hub's kit from the owner's mock-up (2026-12-21): the stage banner, the inset currency chip, the gold-trimmed name plate,
## the green "+" badge of a chip, the top / bottom band, the tab that hangs under a plate, a gear cell's frame. The button families
## ("slate", "gold", "nav_active", "play", each with _hover, _press and _disabled) are ButtonKit's faces now (secondary, reward,
## selected, primary); the old names still work.

const STUD: Color = Color("8f97ab")
const BUTTON_FAMILIES: Array[String] = ["slate", "gold", "nav_active", "play"]


static func make(kind: String) -> ChamferBox:
	if ButtonKit.is_kind_of(kind, BUTTON_FAMILIES):   # a button face: ButtonKit's, as a copy this caller may change
		return ButtonKit.from_kind(kind).duplicate() as ChamferBox
	var b := ChamferBox.new()
	match kind:
		"chip":
			_tone(b, 9.0, Color("181b24"), Color("0f1118"), Color("454b5c"), Color("6c7386"), Color("0a0b10"), 3.0)
			b.skin = "card"; b.fill_top = Color("1c1e21"); b.fill_bottom = Color("131416")
			b.inner = Color(0, 0, 0, 0)
			_margins(b, 20.0, 8.0)
		"band":
			_tone(b, 14.0, Color("2c303d"), Color("1c1f28"), Color("596073"), Color("8a93a8"), Color("12141a"), 4.0)
			b.skin = "card"; b.fill_top = Color("2b2f33"); b.fill_bottom = Color("1b1e21")
			b.grain = 0.25; b.studs = STUD; b.inner = Color(0, 0, 0, 0)
		"plate":
			_tone(b, 14.0, Color("1e2030"), Color("13141f"), Color("b3832c"), Color("f1cf7a"), Color("5c3d0e"), 3.0)
			b.skin = "card"; b.fill_top = Color("2b2f33"); b.fill_bottom = Color("1b1e21")
			b.grain = 0.2; b.ornate = true; b.inner = Color(1.0, 0.85, 0.5, 0.1)
			_margins(b, 30.0, 10.0)
		"banner":
			_tone(b, 12.0, Color("262a36"), Color("181a23"), Color("596073"), Color("8a93a8"), Color("12141a"), 4.0)
			b.skin = "card"; b.fill_top = Color("2b2f33"); b.fill_bottom = Color("1b1e21")
			b.grain = 0.25; b.studs = STUD
			_margins(b, 24.0, 18.0)
		"tab":
			_tone(b, 12.0, Color("2a2e3b"), Color("1c1f29"), Color("596073"), Color("8a93a8"), Color("12141a"), 4.0)
			b.skin = "card"; b.fill_top = Color("2b2f33"); b.fill_bottom = Color("1b1e21")
			b.grain = 0.22; b.inner = Color(0, 0, 0, 0)
		"tab_cursed":
			_tone(b, 12.0, Color("2d1d47"), Color("1a1030"), Color("7446b4"), Color("b78cf0"), Color("180b2c"), 4.0)
			b.skin = "card"
			b.grain = 0.22; b.inner = Color(0, 0, 0, 0); b.face_glow = Color("a060ff", 0.22)
		"plus":
			_tone(b, 6.0, Color("4fc143"), Color("237a26"), Color("2f8f2c"), Color("a8f58f"), Color("14501a"), 3.0)
			b.inner = Color(0, 0, 0, 0)
		"badge", "badge_other":   # the mark on a worn item: ember for the viewed hero, steel blue for the other one
			if kind == "badge":
				_tone(b, 5.0, Color("e0662a"), Color("8a2a0c"), Color("ffd27a"), Color("fff0a8"), Color("5a1c05"), 2.0)
			else:
				_tone(b, 5.0, Color("3d6a8a"), Color("1d3a52"), Color("8cc4e8"), Color("c8ecff"), Color("0f2233"), 2.0)
			b.inner = Color(0, 0, 0, 0)
			_margins(b, 6.0, 0.0)
		"sheet":   # a dialog or a full screen of the Hero tab: a dark panel with a gold rim and rivets
			_tone(b, 16.0, Color("222636"), Color("141722"), Color("b3832c"), Color("f1cf7a"), Color("5c3d0e"), 4.0)
			b.skin = "panel"
			b.grain = 0.22; b.studs = Color("f1cf7a"); b.inner = Color(1.0, 0.85, 0.5, 0.08)
			_margins(b, 60.0, 58.0)
	return b


const CELL_TONES: Dictionary = {   # gear rank -> [face top, face bottom, rim, rim light, rim dark]
	"R": [Color("34383c"), Color("222427"), Color("c3c9d8"), Color("f4f6fb"), Color("151720")],
	"SR": [Color("203860"), Color("111b32"), Color("3a82e0"), Color("9fcbff"), Color("0c1a33")],
	"S": [Color("4a2a14"), Color("2a1608"), Color("ff8a2a"), Color("ffc58a"), Color("3a1a06")],
	"SS": [Color("4a3a12"), Color("2a2008"), Color("f2c44a"), Color("fff0a8"), Color("4a3405")],
	"SSS": [Color("4d1414"), Color("2a0a0a"), Color("ff3b30"), Color("ffb0a8"), Color("3a0806")],
	"EMPTY": [Color("1c1e21"), Color("121315"), Color("3f4347"), Color("565d70"), Color("0b0c11")],
}
const CELL_GLOW: Dictionary = {"SR": [Color("4a9bff", 0.2), 5.0], "S": [Color("ff8a2a", 0.26), 6.0], "SS": [Color("f2c44a", 0.3), 7.0], "SSS": [Color("ff3b30", 0.4), 9.0]}


## A gear cell's frame: a dark face, a rim in the item's rank colour (EMPTY for a free slot), a gold glow when `selected`.
static func cell(rank: String, state: String = "", selected: bool = false) -> ChamferBox:
	var t: Array = CELL_TONES.get(rank, CELL_TONES["R"])
	var b := ChamferBox.new()
	_tone(b, 10.0, t[0] as Color, t[1] as Color, t[2] as Color, t[3] as Color, t[4] as Color, 3.0)
	b.grain = 0.2; b.skin = "slot"; b.ring = true
	if CELL_GLOW.has(rank):
		b.glow = (CELL_GLOW[rank] as Array)[0] as Color; b.glow_px = float((CELL_GLOW[rank] as Array)[1])
	if selected:
		b.rim = Color("e9b23c"); b.rim_light = Color("fff0a8"); b.glow = Color("ffbe3c", 0.6); b.glow_px = 9.0
	if state == "hover":
		b.fill_top = b.fill_top.lightened(0.08)
	elif state == "press":
		b.fill_top = b.fill_top.darkened(0.25); b.fill_bottom = b.fill_bottom.darkened(0.2)
	return b


static func cell_states(btn: Button, rank: String, selected: bool = false) -> void:
	for st: String in ["normal", "hover", "pressed", "disabled", "focus"]:
		var kind: String = {"hover": "hover", "pressed": "press"}.get(st, "") as String
		btn.add_theme_stylebox_override(st, StyleBoxEmpty.new() if st == "focus" else cell(rank, kind, selected))


## The faces of a button in one of the families (ButtonKit.set_faces: the five stylebox overrides, `btn_role`, the lock dim).
static func states(btn: Button, family: String) -> void:
	ButtonKit.set_faces(btn, family)


## A slate button with a chevron on it: `dir` -1 points left, +1 right.
static func arrow(dir: int, node_name: String) -> Button:
	var b := Button.new()
	b.name = node_name
	b.focus_mode = Control.FOCUS_NONE
	states(b, "slate")
	var t := TextureRect.new()
	t.texture = UiKit.chevron(dir)
	t.texture_filter = UiKit.ICON_FILTER
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	t.offset_left = 20.0; t.offset_right = -20.0; t.offset_top = 18.0; t.offset_bottom = -18.0
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(t)
	return b


static func _tone(b: ChamferBox, c: float, top: Color, bottom: Color, rim: Color, light: Color, dark: Color, w: float) -> void:
	b.cut = c; b.fill_top = top; b.fill_bottom = bottom; b.rim = rim; b.rim_light = light; b.rim_dark = dark; b.rim_w = w


static func _margins(b: StyleBox, h: float, v: float) -> void:
	b.content_margin_left = h; b.content_margin_right = h; b.content_margin_top = v; b.content_margin_bottom = v


## The green "+" at the end of a currency chip (the chip is the touch target, see HomeTopBar).
class Plus extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(46.0, 46.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		draw_style_box(HomeChrome.make("plus"), Rect2(Vector2.ZERO, size))
		var c: Vector2 = (size * 0.5).round()
		for r: Rect2 in [Rect2(c.x - 12.0, c.y - 4.0, 24.0, 8.0), Rect2(c.x - 4.0, c.y - 12.0, 8.0, 24.0)]:
			draw_rect(r.grow(2.0), Color("0f3a14"))
		for r: Rect2 in [Rect2(c.x - 12.0, c.y - 4.0, 24.0, 8.0), Rect2(c.x - 4.0, c.y - 12.0, 8.0, 24.0)]:
			draw_rect(r, Color("ffe98a"))
		draw_rect(Rect2(c.x - 12.0, c.y - 4.0, 24.0, 3.0), Color("fffbe0"))


## The band behind the top bar (`top`) or the bottom nav: a riveted slate frame whose outer edge lies off screen.
class Band extends Control:
	var top: bool = true

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var r := Rect2(-6.0, -30.0 if top else 0.0, size.x + 12.0, size.y + 30.0)
		draw_style_box(HomeChrome.make("band"), r)
		for i: int in range(5):   # the band's shadow on the scene
			var y: float = (size.y + float(i) * 3.0) if top else (-3.0 - float(i) * 3.0)
			draw_rect(Rect2(0.0, y, size.x, 3.0), Color(0, 0, 0, 0.3 * (1.0 - float(i) / 5.0)))


## A tab that hangs under a plate (AFK under the name plate, CURSED under the stage banner). The button is a full touch target,
## but only the part below `hang` is drawn, with a flat top edge, so it reads as coming out from behind the plate above it.
## `kind` "tab" is a secondary button, "tab_cursed" a special one; disabled, its face is the locked face of its own and its row dims.
class HangTab extends Button:
	var hang: float = 24.0
	var row: HBoxContainer
	var _body: Control
	var _face: Control
	var _box: ChamferBox
	var _locked_box: ChamferBox
	var _shown_locked: bool = false

	func _init(kind: String = "tab") -> void:
		_box = HomeChrome.make(kind)
		_locked_box = ButtonKit.locked_of(_box)
		set_meta(&"btn_role", ButtonKit.role_of(kind))
		focus_mode = Control.FOCUS_NONE
		for st: String in ["normal", "hover", "pressed", "disabled", "focus"]:
			add_theme_stylebox_override(st, StyleBoxEmpty.new())
		_body = Control.new()
		_body.clip_contents = true
		_body.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_body)
		_face = Control.new()
		_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_face.draw.connect(func() -> void: _face.draw_style_box(current_box(), Rect2(Vector2.ZERO, _face.size)))
		_body.add_child(_face)
		row = HBoxContainer.new()
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_theme_constant_override("separation", 12)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_body.add_child(row)
		resized.connect(_fit)
		button_down.connect(func() -> void: _body.modulate = Color(0.72, 0.72, 0.78))
		button_up.connect(func() -> void: _body.modulate = Color.WHITE)
		ButtonKit.attach_lock_dim(self, [row])   # the face is not dimmed again: the locked box is already grey
		draw.connect(func() -> void:
			if disabled != _shown_locked:
				_shown_locked = disabled
				_face.queue_redraw())

	## The face being drawn: the tab's own, or its locked version while disabled.
	func current_box() -> ChamferBox:
		return _locked_box if disabled else _box

	func _fit() -> void:
		_body.position = Vector2(0.0, hang)
		_body.size = Vector2(size.x, maxf(0.0, size.y - hang))
		_face.position = Vector2(0.0, -24.0)
		_face.size = _body.size + Vector2(0.0, 24.0)
		row.position = Vector2(0.0, -2.0)
		row.size = _body.size
		_face.queue_redraw()
