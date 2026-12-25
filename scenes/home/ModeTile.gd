class_name ModeTile
extends Button
## A game mode, or a section of the ARCHIVE, as a poster that is one button: its name on the dark foot, what is left or done there in the corner (`set_marks`: the mode's
## emblem and a number), and a "more" button for its rules. A mode that is shut is dark, with a lock and what opens it; one with nothing left for now is half
## dark. `call_out` hangs a red gem in the other corner: something there waits. Everything on it grows with `zoom` (the screen's width).

signal more_pressed

const RIM: float = 16.0   # the stone of the frame shows round the picture
const PX: float = 4.0      # an art pixel at zoom 1: the pixel of the background
const SHUT: Color = Color(0.30, 0.30, 0.36)
const SPENT: Color = Color(0.58, 0.58, 0.64)

var mode: String = ""
var icon_name: String = ""
var desc: String = ""
var can_start: bool = false   # a tap starts the mode or opens its sheet; else it tells the rules
var title_label: Label
var lock_label: Label
var gem: Control              # the red gem
var zoom: float = 1.0

var _poster: ModePoster
var _marks: HBoxContainer
var _lock: VBoxContainer


func setup(mode_id: String, icon: String, title: String, desc_text: String = "") -> ModeTile:
	mode = mode_id
	icon_name = icon
	desc = desc_text
	name = "Mode_%s" % mode_id
	focus_mode = Control.FOCUS_NONE
	clip_contents = true
	ButtonKit.card(self, "a poster: the whole of it opens what it shows")
	var bed := ColorRect.new()
	bed.color = Color("0b0a0e")
	bed.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bed.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
	add_child(bed)
	_poster = ModePoster.new().setup(mode)
	UiKit.crisp(_poster)
	add_child(_poster)
	title_label = ArchiveArt.text(title, 46, UiTokens.GOLD_LIGHT)
	UiTokens.style(title_label, "title", UiTokens.GOLD_LIGHT)
	title_label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	add_child(title_label)
	_marks = HBoxContainer.new()
	_marks.position = Vector2(16.0, 14.0)
	_marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_marks.add_theme_constant_override("separation", 10)
	add_child(_marks)
	_lock = VBoxContainer.new()
	_lock.alignment = BoxContainer.ALIGNMENT_CENTER
	_lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lock.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_lock.offset_bottom = -70.0
	var pic: TextureRect = UiKit.icon_rect("lock", 88)
	pic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_lock.add_child(pic)
	lock_label = ArchiveArt.text("", 28, UiKit.CREAM)
	_lock.add_child(lock_label)
	add_child(_lock)
	var more: MoreButton = MoreButton.make("MoreBtn", func() -> void: more_pressed.emit())
	add_child(more)
	more.name = "More"
	more.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)   # over the end of the name: the corner above is the gem's
	more.visible = not desc.is_empty()   # nothing to tell: no button
	gem = Gem.new()
	add_child(gem)
	return self


func _ready() -> void:
	for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:   # the thin frame of a card, as on Home and in the ARCHIVE
		add_theme_stylebox_override(state, get_theme_stylebox("panel", "Card"))
	button_down.connect(func() -> void: modulate = Color(0.72, 0.72, 0.78))
	button_up.connect(func() -> void: modulate = Color.WHITE)
	resized.connect(_fit)
	_fit()


func _fit() -> void:
	var cell: Rect2 = ModePoster.cell_of(mode)
	var px: float = PX * zoom
	var shown := Vector2(minf(cell.size.x, floorf((size.x - RIM) / px)), minf(cell.size.y, floorf((size.y - RIM) / px)))
	if shown.x <= 0.0 or shown.y <= 0.0: return
	(_poster.texture as AtlasTexture).region = Rect2(cell.position + Vector2(floorf((cell.size.x - shown.x) * 0.5), cell.size.y - shown.y), shown)
	_poster.size = shown * px
	_poster.position = Vector2(roundf((size.x - _poster.size.x) * 0.5), size.y - RIM * 0.5 - _poster.size.y)
	title_label.offset_top = -88.0 * zoom; title_label.offset_bottom = -20.0 * zoom
	UiKit.fit_font(title_label, size.x - 44.0, roundi(48.0 * zoom), 26)
	UiKit.fit_font(lock_label, size.x - 40.0, roundi(28.0 * zoom), 20)
	_marks.scale = Vector2.ONE * zoom
	gem.scale = Vector2.ONE * zoom
	gem.position = Vector2(size.x - 18.0 - Gem.SIDE * zoom, 16.0)
	var more: Control = get_node("More") as Control
	more.offset_left = -18.0 - UiTokens.TOUCH; more.offset_right = -18.0
	more.offset_bottom = -88.0 * zoom; more.offset_top = more.offset_bottom - MoreButton.TILE_H


func set_zoom(z: float) -> void:
	zoom = z
	custom_minimum_size.y = roundf((ModePoster.cell_of(mode).size.y * PX + RIM) * z)
	_fit()


func call_out(on: bool) -> void: gem.visible = on


## Shut, with what opens it (`how`), or open again when that is empty.
func set_shut(how: String) -> void:
	can_start = how.is_empty()
	_lock.visible = not how.is_empty()
	lock_label.text = how
	_poster.modulate = Color.WHITE if can_start else SHUT
	title_label.modulate = Color.WHITE if can_start else Color(0.7, 0.7, 0.74)
	if not can_start: set_marks([])
	_fit()


## Nothing left there for now.
func set_spent(on: bool) -> void:
	if not _lock.visible: _poster.modulate = SPENT if on else Color.WHITE


## `list`: [icon, text] each.
func set_marks(list: Array) -> void:
	for c: Node in _marks.get_children():
		_marks.remove_child(c)
		c.queue_free()
	for m: Array in list: _marks.add_child(mark(str(m[0]), str(m[1])))


## The texts of the marks, for the tests.
func marks() -> Array[String]:
	var out: Array[String] = []
	for l: Node in _marks.find_children("*", "Label", true, false): out.append((l as Label).text)
	return out


## An emblem half out of a dark plate with a short text on it.
static func mark(icon: String, text_: String, side: float = 68.0) -> Control:
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	hb.add_theme_constant_override("separation", roundi(side * -0.45))   # the plate starts behind the emblem
	var pic: TextureRect = UiKit.icon_rect(icon, roundi(side))
	hb.add_child(pic)
	var p := PanelContainer.new()
	p.show_behind_parent = true   # under the emblem; a z_index would show through the pages opened over it
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.05, 0.04, 0.05, 0.9)
	s.border_color = Color("8a6a34")
	s.set_border_width_all(2)
	s.content_margin_left = side * 0.5; s.content_margin_right = 14.0; s.content_margin_top = 2.0; s.content_margin_bottom = 3.0
	p.add_theme_stylebox_override("panel", s)
	hb.add_child(p)
	p.add_child(ArchiveArt.text(text_, roundi(side * 0.46), UiKit.CREAM))
	return hb


## The red gem with a "!" on it: it glows and fades slowly, like an ember, so that the eye finds it.
class Gem extends Control:
	const SIDE: float = 84.0
	var _t: float = 0.0
	var _halo: TextureRect

	func _init() -> void:
		name = "Gem"
		size = Vector2(SIDE, SIDE)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		visible = false
		var fade := Gradient.new()
		fade.set_color(0, Color(1.0, 0.24, 0.14, 0.95)); fade.set_color(1, Color(0.8, 0.05, 0.02, 0.0))
		var light := GradientTexture2D.new()
		light.gradient = fade
		light.fill = GradientTexture2D.FILL_RADIAL
		light.fill_from = Vector2(0.5, 0.5); light.fill_to = Vector2(0.5, 0.0)
		light.width = 64; light.height = 64
		_halo = TextureRect.new()
		_halo.texture = light
		_halo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_halo.position = Vector2(-26.0, -26.0); _halo.size = Vector2(SIDE + 52.0, SIDE + 52.0)
		var add := CanvasItemMaterial.new()
		add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		_halo.material = add
		_halo.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_halo)
		var d: TextureRect = ArchiveArt.dot(self, true)
		d.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var l: Label = ArchiveArt.text("!", 50, UiKit.CREAM)
		l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(l)

	func _process(delta: float) -> void:
		if not is_visible_in_tree(): return
		_t += delta
		_halo.modulate.a = 0.62 + 0.38 * sin(_t * 2.6)
