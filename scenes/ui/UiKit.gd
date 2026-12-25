class_name UiKit
extends RefCounted
## Shared pixel-UI toolkit: HD icon atlas (art_src/icons_hd, and the owner's pack in art_src/ui_icons), frames for the 1080-wide layout, dot and chevron icons.

const ICON_SHEET: String = "res://assets/sprites/ui/home_icons.png"
const ICON_NAMES: Array[String] = ["coin", "gem", "key", "gear", "gift", "scroll", "ad", "bag", "chest", "shop", "helmet", "torii", "swords", "star", "skull", "sword", "drop", "fog",
	"heart", "shield", "lock", "armor", "ring", "talisman", "chest_gold", "bolt", "close", "check", "stone", "music", "sound", "hourglass",
	"key_gold", "nav_home", "nav_hero", "nav_shop", "nav_modes", "nav_talents", "story", "daily", "quests", "skills_up", "stats_up"]
const RELIC_ICON: String = "res://assets/sprites/ui/relics/%s.png"   # a Relic has a picture of its own, named by its id (art_src/ui_icons/make_relics.py)
const ICON_COLUMNS: int = 6
const ICON_ORIGIN: int = 2
const ICON_STEP: int = 100
const ICON_SIZE: int = 96
## The HD icons are filtered smoothly (mipmapped), unlike the rest of the pixel UI.
const ICON_FILTER: CanvasItem.TextureFilter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
const DOT_PATH: String = "res://assets/sprites/ui/icon_dot.png"
static var _crisp: ShaderMaterial
const CHEVRON_PATH: String = "res://assets/sprites/ui/icon_chevron.png"
const PAUSE_PATH: String = "res://assets/sprites/ui/icon_pause.png"
const RULES_PATH: String = "res://assets/sprites/ui/icon_rules.png"   # the scroll on the top band
const FRAME_PATH: String = "res://assets/sprites/ui/ui_%s.png"
const TOP_H: float = 124.0
const GOLD: Color = Color(1.0, 0.83, 0.38)
const CREAM: Color = Color(0.95, 0.90, 0.78)
const EMBER: Color = Color(1.0, 0.55, 0.16)
const CYAN: Color = Color(0.55, 0.88, 1.0)
const INK: Color = Color(0.06, 0.07, 0.09)

const CURRENCY_ICONS: Dictionary = {"gold": "coin", "gems": "gem", "upgradeStones": "stone", "standardKeys": "key", "goldenKeys": "key_gold"}

static var _icons: Dictionary = {}
static var _boxes: Dictionary = {}
static var _textures: Dictionary = {}


static func icon(icon_name: String) -> AtlasTexture:
	if _icons.has(icon_name):
		return _icons[icon_name] as AtlasTexture
	var tex := AtlasTexture.new()
	if icon_name.begins_with("rl_") and ResourceLoader.exists(RELIC_ICON % icon_name):
		tex.atlas = load(RELIC_ICON % icon_name) as Texture2D
		tex.region = Rect2(Vector2.ZERO, tex.atlas.get_size())
		_icons[icon_name] = tex
		return tex
	if icon_name.begins_with("card_"):   # the emblem of a section of the ARCHIVE
		tex.atlas = load("res://assets/sprites/ui/archive/%s.png" % icon_name) as Texture2D
		tex.region = Rect2(Vector2.ZERO, tex.atlas.get_size())
		_icons[icon_name] = tex
		return tex
	if icon_name.begins_with("st_"):   # a status's picture (StatusBook), "st_moon_dark"
		tex.atlas = load(StatusBook.DIR + icon_name.substr(3) + ".png") as Texture2D
		tex.region = Rect2(Vector2.ZERO, tex.atlas.get_size())
		_icons[icon_name] = tex
		return tex
	var idx: int = maxi(0, ICON_NAMES.find(icon_name))
	tex.atlas = load(ICON_SHEET) as Texture2D
	var col: int = idx % ICON_COLUMNS
	var row: int = floori(float(idx) / float(ICON_COLUMNS))
	tex.region = Rect2(float(ICON_ORIGIN + col * ICON_STEP), float(ICON_ORIGIN + row * ICON_STEP), float(ICON_SIZE), float(ICON_SIZE))
	_icons[icon_name] = tex
	return tex


## The icon for a big picture (100 px and up): its own 176 px file where there is one, else the atlas cell.
static func big_icon(icon_name: String) -> Texture2D:
	var path: String = "res://assets/sprites/ui/big/%s.png" % icon_name
	return load(path) as Texture2D if ResourceLoader.exists(path) else icon(icon_name)


## An icon at `px` x `px` (the 96 px source is mipmapped, so any size stays clean).
static func icon_rect(icon_name: String, px: int) -> TextureRect:
	var r := TextureRect.new()
	r.texture = icon(icon_name) if px <= 100 else big_icon(icon_name)
	r.texture_filter = ICON_FILTER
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
	return icon_rect(str(CURRENCY_ICONS.get(currency, "coin")), px)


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


## 50431 -> "50,431" in English, "50.431" in Vietnamese (owner, 2026-12-21).
static func fmt_int(n: int) -> String:
	var s: String = str(absi(n))
	var out: String = ""
	var sep: String = "." if Loc.is_vi() else ","
	while s.length() > 3:
		out = sep + s.right(3) + out
		s = s.left(s.length() - 3)
	return ("-" if n < 0 else "") + s + out


static func dot_texture() -> Texture2D:
	return load(DOT_PATH) as Texture2D


## Chevron icon: dir = -1 points left, +1 points right (the source points right).
## A pixel picture shown at a size that is not a whole multiple of its own: no missing or fat lines of pixels.
static func crisp(t: TextureRect) -> void:
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	if _crisp == null: _crisp = ShaderMaterial.new(); _crisp.shader = load("res://assets/shaders/crisp_scale.gdshader") as Shader
	t.material = _crisp


static func chevron(dir: int) -> Texture2D:
	var src: Texture2D = load(CHEVRON_PATH) as Texture2D
	if dir > 0 or src == null:
		return src
	if _textures.has("chev_left"):
		return _textures["chev_left"] as Texture2D
	var img: Image = src.get_image()
	img.flip_x()
	img.generate_mipmaps()
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_textures["chev_left"] = tex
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


## A labelled row of choice buttons with an icon (the picked one wears ButtonKit's selected face) and an optional note under it;
## `apply(index)` runs when the player picks another one.
static func choice_row(caption: String, icon_name: String, options: Array[String], picked: int, note: String, apply: Callable) -> Control:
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
	var buttons: Array[Button] = []
	for i: int in options.size():
		var b := Button.new()
		b.text = options[i]
		b.custom_minimum_size = Vector2(150.0, 96.0)   # the project's minimum touch size
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 26)
		buttons.append(b)
		head.add_child(b)
	var mark := func(sel: int) -> void:
		for j: int in buttons.size():
			ButtonKit.style(buttons[j], "secondary", j == sel)
	mark.call(picked)
	for i: int in buttons.size():
		buttons[i].pressed.connect(func() -> void:
			if bool(buttons[i].get_meta(&"btn_selected", false)):
				return
			mark.call(i)
			apply.call(i))
	row.add_child(head)
	if note != "":
		var note_lbl := Label.new()
		note_lbl.text = note
		note_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		UiTokens.style(note_lbl, "small", UiTokens.TEXT_MUTED)
		row.add_child(note_lbl)
	return row


## Sets the font size of a one-line label so its text fits `room` px: the largest size from `max_size` down to `min_size` that does (a long Vietnamese name).
static func fit_font(lbl: Label, room: float, max_size: int, min_size: int = 20) -> void:
	var font: Font = lbl.get_theme_font(&"font")
	var fs: int = max_size
	while fs > min_size and font.get_string_size(lbl.atr(lbl.text), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room:
		fs -= 1
	lbl.add_theme_font_size_override("font_size", fs)


## Old helper kept for the existing screens: sizes >= 44 get the gothic title face, the rest the body face.
static func style_label(lbl: Label, size: int, col: Color, outline: int = 6) -> void:
	lbl.add_theme_font_override("font", UiTokens.title_font() if size >= 44 else UiTokens.bold_font())
	lbl.add_theme_font_size_override("font_size", size + (6 if size >= 44 else 0))
	lbl.add_theme_color_override("font_color", col)
	lbl.add_theme_color_override("font_outline_color", UiTokens.INK)
	lbl.add_theme_constant_override("outline_size", maxi(3, outline))
	lbl.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.5))
	lbl.add_theme_constant_override("shadow_offset_y", 3)
