class_name ShopStyle
extends RefCounted
## The Shop page's look, on the Home hub's kit (HomeChrome): slate cards, the violet card of the S chest and
## the pity bar. Its buttons are ButtonKit's (the S chest's are the "special" role).

const VIOLET: Color = Color("a060ff")
const VIOLET_LIGHT: Color = Color("d9bcff")
const GREY: Color = Color(0.66, 0.66, 0.72)


## The frame of a card of the page: "slate" (the A chest, the stores) or "violet" (the S chest, the special key).
static func card_box(kind: String = "slate") -> ChamferBox:
	var b: ChamferBox
	if kind == "violet":
		b = HomeChrome.make("tab_cursed")
		b.studs = Color("b78cf0"); b.glow = Color(VIOLET, 0.42); b.glow_px = 9.0; b.rim_w = 4.0
		b.fill_top = Color("34205a"); b.fill_bottom = Color("1b1033")
	else:
		b = HomeChrome.make("banner")
	b.content_margin_left = 42.0; b.content_margin_right = 42.0; b.content_margin_top = 34.0; b.content_margin_bottom = 34.0   # clear of the stone rim
	return b


static func card(kind: String = "slate") -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", card_box(kind))
	return p


## The S chest's button faces ("violet", "violet_hover", "violet_press", "violet_disabled"): ButtonKit's special role, as a copy.
static func violet_box(kind: String = "violet") -> ChamferBox:
	return ButtonKit.from_kind(kind).duplicate() as ChamferBox


## Button frames for every state: the kit's families ("slate", "gold", "play"), "violet" or a role name (ButtonKit.set_faces).
static func states(btn: Button, family: String) -> void:
	ButtonKit.set_faces(btn, family)


## A button with a word over it, outside its frame.
static func under(text: String, btn: Control, node_name: String, col: Color = UiKit.CREAM, icon_name: String = "") -> VBoxContainer:
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 8)
	var l: Label = ArchiveArt.text(text, 30, col, true)
	l.name = node_name
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	if not icon_name.is_empty(): row.add_child(UiKit.icon_rect(icon_name, 40))
	row.add_child(l)
	vb.add_child(row)
	vb.add_child(btn)
	return vb


## The pity bar: the framed bar (StoneBar) with a fill in the rank's colour.
static func pity_bar(max_value: int, value: int, col: Color) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.max_value = float(max_value)
	bar.value = float(value)
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(0.0, 30.0)
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	StoneBar.dress(bar, col.lightened(0.12), col.darkened(0.18), 3.0)
	return bar
