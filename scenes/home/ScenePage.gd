class_name ScenePage
extends Control
## The shell of the pages before a mode starts (BountySheet, TrialSheet, BossRushSheet, TreasureSheet, CursedPicker): each is a scene of its own, a full
## page with a painted backdrop, BACK and the title, and a line of marks under them. What it shows lies free on `page`, placed by `_lay(size)` whenever the
## size changes. The scenery is one sheet painted by art_src/ui_modes/scenes.py; one art pixel is 4 px.

signal closed

const SHEET: String = "res://assets/sprites/ui/mode_scenes.png"
const PX: float = 4.0
const TOP: float = 226.0   # under the head and the marks
const CELLS: Dictionary = {   # CELLS of scenes.py
	"PAPER": Rect2(0, 0, 124, 196), "BANNER": Rect2(124, 0, 60, 150), "TIER": Rect2(184, 0, 48, 40), "ROOF": Rect2(184, 40, 120, 50), "SCRAP": Rect2(184, 90, 66, 60),
	"GATE_1": Rect2(0, 196, 82, 190), "GATE_2": Rect2(82, 196, 82, 190), "GATE_3": Rect2(164, 196, 82, 190), "SLAB": Rect2(246, 196, 78, 66), "SLAB_ON": Rect2(246, 262, 78, 66),
}
const PAY: Array[String] = ["gold", "upgradeStones", "hellEmber", "gems", "standardKeys", "goldenKeys"]

var page: Control
var note: SceneNote
var _marks: HBoxContainer
var _head: Control


func _shell(title: String, backdrop: String, shade: Color) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var ground := ColorRect.new()
	ground.color = Color("07080b")
	ground.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(ground)
	var back := TextureRect.new()
	back.name = "Backdrop"
	back.texture = load(backdrop) as Texture2D
	back.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	back.modulate = shade
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var frame := SafeFrame.new()
	add_child(frame)
	page = Control.new()
	page.name = "Page"
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(page)
	_head = TabHeader.with_back(title, _on_close)
	page.add_child(_head)
	_marks = HBoxContainer.new()
	_marks.name = "Marks"
	_marks.alignment = BoxContainer.ALIGNMENT_CENTER
	_marks.add_theme_constant_override("separation", 26)
	_marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_marks)
	page.resized.connect(_arrange)
	UiMotion.fade_in(self, 0.18)


func _arrange() -> void:
	if page.size.x < 300.0: return
	_head.position = Vector2(8.0, 14.0); _head.size = Vector2(page.size.x - 16.0, 130.0)
	_marks.position = Vector2(0.0, 152.0); _marks.size = Vector2(page.size.x, 64.0)
	_lay(page.size)


func _lay(_s: Vector2) -> void: pass


## `list`: [icon, text] each, as on the posters of MODES.
func set_marks(list: Array) -> void:
	clear(_marks)
	for m: Array in list: _marks.add_child(ModeTile.mark(str(m[0]), str(m[1]), 60.0))


## What a thing is in full, over the page: SceneNote.open.
func tell(title: String, colour: Color, lines: Array, pay: Dictionary = {}, foot: String = "") -> void:
	note = SceneNote.new()
	add_child(note)
	note.open(title, colour, lines, pay, foot)


## BACK, and the phone's own Back while no note lies over the page.
func _on_close() -> void:
	closed.emit()
	queue_free()


func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or not is_inside_tree(): return
	if is_instance_valid(note) and not note.is_queued_for_deletion(): note.close()
	else: _on_close()


# --- pieces ---------------------------------------------------------------------

static func clear(box: Node) -> void:
	for c: Node in box.get_children():
		box.remove_child(c)
		c.queue_free()


static func put(host: Node, c: Control, r: Rect2) -> Control:
	host.add_child(c)
	c.position = r.position; c.size = r.size
	return c


static func art(cell: String) -> TextureRect:
	var t := TextureRect.new()
	var part := AtlasTexture.new()
	part.atlas = load(SHEET) as Texture2D
	part.region = CELLS[cell]
	t.texture = part
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.size = part.region.size * PX
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## A foe of the ARCHIVE's sheets, `side` wide at most; black while it is not known yet.
static func foe(id: String, known: bool = true) -> TextureRect:
	var t := TextureRect.new()
	t.name = "Foe"
	t.texture = ArchiveArt.portrait_tex("MONSTERS", id)
	UiKit.crisp(t)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if not known: t.self_modulate = Color(0.02, 0.02, 0.03)
	return t


## One line of text `r` wide, made smaller until it fits.
static func line(host: Node, text_: String, size_: int, col: Color, r: Rect2, centred: bool = true, least: int = 20) -> Label:
	var l: Label = ArchiveArt.text(text_, size_, col, centred)
	put(host, l, r)
	UiKit.fit_font(l, r.size.x, size_, least)
	l.size = r.size
	return l


## Writing on paper: dark, without an outline.
static func ink(host: Node, text_: String, size_: int, r: Rect2, centred: bool = true, col: Color = Color("35190f")) -> Label:
	var l: Label = line(host, text_, size_, col, r, centred)
	l.add_theme_constant_override("outline_size", 0)
	l.add_theme_color_override("font_shadow_color", Color(1.0, 0.93, 0.75, 0.35))
	return l


static func pic(host: Node, icon: String, side: float, at: Vector2, tint: Color = Color.WHITE) -> TextureRect:
	var i: TextureRect = UiKit.icon_rect(icon, roundi(side))
	put(host, i, Rect2(at, Vector2(side, side)))
	i.mouse_filter = Control.MOUSE_FILTER_IGNORE
	i.modulate = tint
	return i


## A reward as chips in a row; a Relic is its emblem alone.
static func pay_row(host: Node, rew: Dictionary, size_: int, r: Rect2) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.name = "Pay"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for k: String in PAY:
		if int(rew.get(k, 0)) > 0: row.add_child(CostChip.new().setup(k, int(rew[k]), size_))
	if rew.has("relic") and str(rew["relic"]) not in ["", "false"]:
		var chip := PanelContainer.new()
		chip.name = "RelicChip"
		chip.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
		chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var shape: TextureRect = UiKit.icon_rect("rl_cursed_crown", roundi(float(size_) * 1.7))   # which one is not known yet: a dark shape and a question mark
		shape.self_modulate = Color(0.32, 0.26, 0.4)
		chip.add_child(shape)
		chip.add_child(ArchiveArt.text("?", roundi(float(size_) * 1.3), UiKit.GOLD))
		row.add_child(chip)
	put(host, row, r)
	return row


static func go(host: Node, id: String, text_: String, role: String, r: Rect2, size_: int, on_press: Callable) -> Button:
	var b := Button.new()
	b.name = id
	b.text = text_
	b.focus_mode = Control.FOCUS_NONE
	ButtonKit.assign(b, role)
	b.add_theme_font_size_override("font_size", size_)
	if role in ["primary", "special"]: b.add_theme_font_override("font", UiTokens.title_font())
	b.pressed.connect(on_press)
	put(host, b, r)
	return b


## A tappable thing drawn by its children: no face of its own, darker while it is held.
static func tap(id: String, why: String, on_press: Callable) -> Button:
	var b := Button.new()
	b.name = id
	b.focus_mode = Control.FOCUS_NONE
	ButtonKit.card(b, why)
	for state: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]: b.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	b.button_down.connect(func() -> void: b.self_modulate = Color.WHITE; b.modulate = b.modulate * Color(0.8, 0.8, 0.85, 1.0))
	b.button_up.connect(func() -> void: b.modulate = b.get_meta("tone", Color.WHITE) as Color)
	b.pressed.connect(on_press)
	return b


## The colour a tappable thing keeps (and goes back to after a tap).
static func tone(b: Button, col: Color) -> void:
	b.set_meta("tone", col)
	b.modulate = col


