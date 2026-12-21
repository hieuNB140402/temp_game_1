class_name ShopStyle
extends RefCounted
## The Shop page's look, on the Home hub's kit (HomeChrome): slate cards, the violet card of the S chest, the part and block titles,
## the violet chest picture and the pity bar. Its buttons are ButtonKit's (the S chest's are the "special" role).

const VIOLET: Color = Color("a060ff")
const VIOLET_LIGHT: Color = Color("d9bcff")
const VIOLET_HUE: float = 0.76
const GREY: Color = Color(0.66, 0.66, 0.72)

static var _violet_icons: Dictionary = {}


## The frame of a card of the page: "slate" (the A chest, the stores) or "violet" (the S chest, the special key).
static func card_box(kind: String = "slate") -> ChamferBox:
	var b: ChamferBox
	if kind == "violet":
		b = HomeChrome.make("tab_cursed")
		b.studs = Color("b78cf0"); b.glow = Color(VIOLET, 0.42); b.glow_px = 9.0; b.rim_w = 4.0
		b.fill_top = Color("34205a"); b.fill_bottom = Color("1b1033")
	else:
		b = HomeChrome.make("banner")
	b.content_margin_left = 24.0; b.content_margin_right = 24.0; b.content_margin_top = 20.0; b.content_margin_bottom = 20.0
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


## A title between two rules, centred: "THE CHESTS", "THE STORE" (a part of the page).
static func part_title(text: String, node_name: String, col: Color = UiTokens.GOLD_LIGHT) -> Control:
	var hb := HBoxContainer.new()
	hb.name = node_name
	hb.add_theme_constant_override("separation", 18)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(_rule())
	var l := Label.new()
	l.text = text
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(l, 44, col, 8)
	hb.add_child(l)
	hb.add_child(_rule())
	return hb


## A block's title, left aligned with its icon ("HEROES", "KEYS", "FREE REWARDS"); `info` fills the right end (a note or chips).
static func block_title(icon_name: String, text: String, node_name: String) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.name = node_name
	hb.add_theme_constant_override("separation", 14)
	hb.add_child(UiKit.icon_rect(icon_name, 56))
	var l := Label.new()
	l.text = text
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(l, 38, UiKit.GOLD, 7)
	hb.add_child(l)
	var rule: Control = _rule()
	rule.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hb.add_child(rule)
	return hb


static func _rule() -> Control:
	var c := ColorRect.new()
	c.color = Color(UiTokens.GOLD_DARK, 0.9)
	c.custom_minimum_size = Vector2(40.0, 4.0)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


## An atlas icon turned violet (its hue only: the shading stays), for the S chest.
static func violet_icon(icon_name: String) -> Texture2D:
	if _violet_icons.has(icon_name):
		return _violet_icons[icon_name] as Texture2D
	var img: Image = UiKit.icon(icon_name).get_image()
	img.convert(Image.FORMAT_RGBA8)
	for y: int in range(img.get_height()):
		for x: int in range(img.get_width()):
			var c: Color = img.get_pixel(x, y)
			if c.a > 0.0:
				img.set_pixel(x, y, Color.from_hsv(VIOLET_HUE, clampf(maxf(c.s, 0.35) * 1.05, 0.0, 1.0), c.v, c.a))
	img.generate_mipmaps()
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_violet_icons[icon_name] = tex
	return tex


## The pity bar: a dark trough with a fill in the rank's colour.
static func pity_bar(max_value: int, value: int, col: Color) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.max_value = float(max_value)
	bar.value = float(value)
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(0.0, 30.0)
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var bg := StyleBoxFlat.new()
	bg.bg_color = UiTokens.STONE_950
	bg.set_border_width_all(3)
	bg.border_color = UiTokens.INK
	var fill := StyleBoxFlat.new()
	fill.bg_color = col
	fill.border_width_top = 3
	fill.border_width_bottom = 3
	fill.border_color = col.darkened(0.55)
	bar.add_theme_stylebox_override("background", bg)
	bar.add_theme_stylebox_override("fill", fill)
	return bar
