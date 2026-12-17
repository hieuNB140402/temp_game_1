class_name UiKit
extends RefCounted
## Shared pixel-UI toolkit: icon atlas (pixel-art-mcp), 9-slice frames scaled for the 1080-wide layout, generated dots and chevrons.

const ICON_SHEET: String = "res://assets/sprites/ui/home_icons.png"
const ICON_NAMES: Array[String] = ["coin", "gem", "key", "gear", "gift", "scroll", "ad", "bag", "chest", "shop", "helmet", "torii", "swords", "star", "skull", "sword", "drop", "fog",
	"heart", "shield", "lock", "armor", "ring", "talisman", "chest_gold", "bolt", "close", "check", "stone", "music", "sound", "hourglass"]
const ICON_COLUMNS: int = 6
const ICON_ORIGIN: int = 2
const ICON_STEP: int = 26
const ICON_SIZE: int = 24
const FRAME_PATH: String = "res://assets/sprites/ui/ui_%s.png"
const TOP_H: float = 124.0
const NAV_H: float = 204.0
const GOLD: Color = Color(1.0, 0.83, 0.38)
const CREAM: Color = Color(0.95, 0.90, 0.78)
const EMBER: Color = Color(1.0, 0.55, 0.16)
const CYAN: Color = Color(0.55, 0.88, 1.0)
const INK: Color = Color(0.06, 0.07, 0.09)

const CURRENCY_ICONS: Dictionary = {"gold": "coin", "gems": "gem", "upgradeStones": "stone", "standardKeys": "key", "goldenKeys": "key"}

static var _icons: Dictionary = {}
static var _boxes: Dictionary = {}
static var _textures: Dictionary = {}


static func icon(icon_name: String) -> AtlasTexture:
	if _icons.has(icon_name):
		return _icons[icon_name] as AtlasTexture
	var idx: int = maxi(0, ICON_NAMES.find(icon_name))
	var tex := AtlasTexture.new()
	tex.atlas = load(ICON_SHEET) as Texture2D
	var col: int = idx % ICON_COLUMNS
	var row: int = floori(float(idx) / float(ICON_COLUMNS))
	tex.region = Rect2(float(ICON_ORIGIN + col * ICON_STEP), float(ICON_ORIGIN + row * ICON_STEP), float(ICON_SIZE), float(ICON_SIZE))
	_icons[icon_name] = tex
	return tex


## A crisp pixel icon: `px` should be a multiple of 24 (48, 72, 96) so every source pixel stays square.
static func icon_rect(icon_name: String, px: int) -> TextureRect:
	var r := TextureRect.new()
	r.texture = icon(icon_name)
	r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = Vector2(float(px), float(px))
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


## Icon for a save-file currency id; Hell Ember returns the animated EmberIcon.
static func currency_icon(currency: String, px: int) -> Control:
	if currency == "hellEmber":
		var e := EmberIcon.new()
		e.custom_minimum_size = Vector2(float(px), float(px))
		return e
	var r: TextureRect = icon_rect(str(CURRENCY_ICONS.get(currency, "coin")), px)
	if currency == "goldenKeys":
		r.modulate = Color(1.0, 0.82, 0.35)
	return r


## Popup card: shrinks to its content (centred) and gets a gothic gold title.
static func setup_popup(card: Control, title: Label) -> void:
	card.offset_top = -1.0
	card.offset_bottom = 1.0
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	UiLive.plaque(title)
	UiLive.glints(card)


## Pixel-gothic frame (PixelBox). Old frame names keep working: btn, btn_press, btn_hot, panel, chip, nav_active.
## `scale` / `margin` are kept for the old call sites; the box is drawn on the UiTokens.PX grid at any size.
static func frame_box(frame_name: String, _scale: int = 3, _margin: int = 8) -> StyleBox:
	var kind: String = str({"btn_hot": "primary", "nav_active": "tab_active"}.get(frame_name, frame_name))
	return PixelBox.make(kind)


static func dot_texture() -> ImageTexture:
	if _textures.has("dot"):
		return _textures["dot"] as ImageTexture
	var img: Image = Image.create(9, 9, false, Image.FORMAT_RGBA8)
	for y: int in range(9):
		for x: int in range(9):
			var d: float = Vector2(float(x) - 4.0, float(y) - 4.0).length()
			if d <= 4.3:
				img.set_pixel(x, y, INK if d > 3.2 else (Color(1.0, 0.45, 0.4) if (x < 4 and y < 4 and d < 2.5) else Color(0.9, 0.12, 0.18)))
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_textures["dot"] = tex
	return tex


## Pixel chevron: dir = -1 points left, +1 points right.
static func chevron(dir: int) -> ImageTexture:
	var key: String = "chev%d" % dir
	if _textures.has(key):
		return _textures[key] as ImageTexture
	var img: Image = Image.create(10, 14, false, Image.FORMAT_RGBA8)
	for y: int in range(14):
		var d: int = int(absf(float(y) - 6.5))
		for t: int in range(3):
			var x: int = (d + t) if dir < 0 else (9 - d - t)
			if x >= 0 and x < 10:
				img.set_pixel(x, y, CREAM)
	for y: int in range(14):
		for x: int in range(10):
			if img.get_pixel(x, y).a == 0.0:
				for n: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var nx: int = x + n.x
					var ny: int = y + n.y
					if nx >= 0 and nx < 10 and ny >= 0 and ny < 14 and img.get_pixel(nx, ny) == CREAM:
						img.set_pixel(x, y, INK)
						break
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_textures[key] = tex
	return tex


## Project-wide theme (built by UiTheme, set on the root window by UiRouter).
static func build_theme() -> Theme:
	return UiTheme.build()


## A labelled 0..100 slider row with an icon, the value in pixel digits, applied live through `apply(value 0..1)`.
static func slider_row(caption: String, icon_name: String, start: float, apply: Callable) -> Control:
	var row := VBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	head.add_child(icon_rect(icon_name, 48))
	var name_lbl := Label.new()
	name_lbl.text = caption
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(name_lbl, "body")
	head.add_child(name_lbl)
	var pct := Label.new()
	pct.text = "%d%%" % roundi(start * 100.0)
	UiTokens.style(pct, "number", UiTokens.GOLD_LIGHT)
	head.add_child(pct)
	row.add_child(head)
	var slider := HSlider.new()
	slider.min_value = 0.0
	slider.max_value = 100.0
	slider.step = 1.0
	slider.value = start * 100.0
	slider.custom_minimum_size = Vector2(0.0, 64.0)
	slider.value_changed.connect(func(v: float) -> void:
		pct.text = "%d%%" % roundi(v)
		apply.call(v / 100.0))
	row.add_child(slider)
	return row


## Old helper kept for the existing screens: sizes >= 44 get the gothic title face, the rest the body face.
static func style_label(lbl: Label, size: int, col: Color, outline: int = 6) -> void:
	lbl.add_theme_font_override("font", UiTokens.title_font() if size >= 44 else UiTokens.bold_font())
	lbl.add_theme_font_size_override("font_size", size + (6 if size >= 44 else 0))
	lbl.add_theme_color_override("font_color", col)
	lbl.add_theme_color_override("font_outline_color", UiTokens.INK)
	lbl.add_theme_constant_override("outline_size", maxi(3, outline))
	lbl.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.5))
	lbl.add_theme_constant_override("shadow_offset_y", 3)
