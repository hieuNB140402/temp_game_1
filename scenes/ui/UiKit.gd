class_name UiKit
extends RefCounted
## Shared pixel-UI toolkit: icon atlas (pixel-art-mcp), 9-slice frames scaled for the 1080-wide layout, generated dots and chevrons.

const ICON_SHEET: String = "res://assets/sprites/ui/home_icons.png"
const ICON_NAMES: Array[String] = ["coin", "gem", "key", "gear", "gift", "scroll", "ad", "bag", "chest", "shop", "helmet", "torii", "swords", "star", "skull", "sword", "drop", "fog",
	"heart", "shield", "lock", "armor", "ring", "talisman", "chest_gold", "bolt", "close", "check", "stone"]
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


## Popup card: shrinks to its content (centred) and gets a gold title.
static func setup_popup(card: Control, title: Label) -> void:
	card.offset_top = -1.0
	card.offset_bottom = 1.0
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	style_label(title, 46, GOLD, 8)


## 9-slice frame drawn from a 24x24 pixel frame, upscaled `scale`x with nearest filtering so borders match the icons.
static func frame_box(frame_name: String, scale: int = 3, margin: int = 8) -> StyleBoxTexture:
	var key: String = "%s_%d_%d" % [frame_name, scale, margin]
	if not _boxes.has(key):
		var img: Image = (load(FRAME_PATH % frame_name) as Texture2D).get_image()
		img.resize(img.get_width() * scale, img.get_height() * scale, Image.INTERPOLATE_NEAREST)
		var box := StyleBoxTexture.new()
		box.texture = ImageTexture.create_from_image(img)
		var m: float = float(margin * scale)
		box.texture_margin_left = m
		box.texture_margin_right = m
		box.texture_margin_top = m
		box.texture_margin_bottom = m
		_boxes[key] = box
	return (_boxes[key] as StyleBoxTexture).duplicate() as StyleBoxTexture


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


## Pixel theme for the whole home hub: framed buttons, gold-bevel panels, chunky progress bars, outlined cream text.
static func build_theme() -> Theme:
	var t := Theme.new()
	t.default_font_size = 26
	var normal: StyleBoxTexture = frame_box("btn")
	var pressed: StyleBoxTexture = frame_box("btn_press")
	for box: StyleBoxTexture in [normal, pressed]:
		box.content_margin_left = 22.0
		box.content_margin_right = 22.0
		box.content_margin_top = 14.0
		box.content_margin_bottom = 14.0
	pressed.content_margin_top = 18.0
	pressed.content_margin_bottom = 10.0
	t.set_stylebox("normal", "Button", normal)
	t.set_stylebox("hover", "Button", normal.duplicate() as StyleBoxTexture)
	t.set_stylebox("pressed", "Button", pressed)
	t.set_stylebox("disabled", "Button", pressed.duplicate() as StyleBoxTexture)
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_color("font_color", "Button", CREAM)
	t.set_color("font_hover_color", "Button", Color(1.0, 0.95, 0.70))
	t.set_color("font_pressed_color", "Button", Color(0.90, 0.84, 0.68))
	t.set_color("font_disabled_color", "Button", Color(0.50, 0.50, 0.56))
	t.set_color("font_outline_color", "Button", INK)
	t.set_constant("outline_size", "Button", 4)
	t.set_font_size("font_size", "Button", 26)
	t.set_color("font_color", "Label", CREAM)
	t.set_color("font_outline_color", "Label", INK)
	t.set_constant("outline_size", "Label", 4)
	var panel: StyleBoxTexture = frame_box("panel")
	panel.content_margin_left = 24.0
	panel.content_margin_right = 24.0
	panel.content_margin_top = 20.0
	panel.content_margin_bottom = 20.0
	t.set_stylebox("panel", "PanelContainer", panel)
	var bar_bg := StyleBoxFlat.new()
	bar_bg.bg_color = Color(0.06, 0.05, 0.08)
	bar_bg.set_border_width_all(3)
	bar_bg.border_color = Color(0.48, 0.33, 0.08)
	var bar_fill := StyleBoxFlat.new()
	bar_fill.bg_color = Color(0.96, 0.46, 0.10)
	bar_fill.border_width_bottom = 5
	bar_fill.border_color = Color(0.78, 0.20, 0.06)
	t.set_stylebox("background", "ProgressBar", bar_bg)
	t.set_stylebox("fill", "ProgressBar", bar_fill)
	t.set_color("font_color", "ProgressBar", CREAM)
	t.set_color("font_outline_color", "ProgressBar", INK)
	t.set_constant("outline_size", "ProgressBar", 4)
	var line := StyleBoxFlat.new()
	line.bg_color = Color(0.48, 0.33, 0.08)
	line.content_margin_top = 2.0
	line.content_margin_bottom = 2.0
	t.set_stylebox("separator", "HSeparator", line)
	var grab := StyleBoxFlat.new()
	grab.bg_color = Color(0.62, 0.43, 0.10)
	var scroll_bg := StyleBoxFlat.new()
	scroll_bg.bg_color = Color(0.05, 0.04, 0.07, 0.8)
	for bar: String in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", bar, scroll_bg)
		t.set_stylebox("grabber", bar, grab)
		t.set_stylebox("grabber_highlight", bar, grab)
		t.set_stylebox("grabber_pressed", bar, grab)
	return t


static func style_label(lbl: Label, size: int, col: Color, outline: int = 6) -> void:
	lbl.add_theme_font_size_override("font_size", size)
	lbl.add_theme_color_override("font_color", col)
	lbl.add_theme_color_override("font_outline_color", INK)
	lbl.add_theme_constant_override("outline_size", outline)
