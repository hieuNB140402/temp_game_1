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
const UPGRADE_PATH: String = "res://assets/sprites/ui/icon_upgrade.png"   # "upgrade", what an UPGRADE button shows (art_src/ui_icons/make_upgrade.py)
const TORCH_BOX: Vector2 = Vector2(37.0, 65.0)   # the Torch in a button: slim, whole inside the stone rim
const TORCH_PATH: String = "res://assets/sprites/ui/torch/lit_s.png"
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
		tex.atlas = load("res://assets/sprites/ui/status/" + icon_name.substr(3) + ".png") as Texture2D
		tex.region = Rect2(Vector2.ZERO, tex.atlas.get_size())
		_icons[icon_name] = tex
		return tex
	if icon_name.begins_with("act_"):   # what stands on PARRY and DODGE: "act_parry" (a solar eclipse), "act_dodge" (a lunar one) (art_src/ui_icons/make_actions.py)
		tex.atlas = load("res://assets/sprites/ui/actions/%s.png" % icon_name) as Texture2D
		tex.region = Rect2(Vector2.ZERO, tex.atlas.get_size())
		_icons[icon_name] = tex
		return tex
	if icon_name in ["upgrade", "torch"]:   # files of their own; "torch": what a run of the campaign costs (art_src/ui_icons/make_torches.py)
		tex.atlas = load(UPGRADE_PATH if icon_name == "upgrade" else TORCH_PATH) as Texture2D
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


## The picture of a save-file currency id. Hell Ember has a file of its own, a still picture like the others (owner, 2026-12-25).
static func currency_tex(currency: String) -> Texture2D:
	return load("res://assets/sprites/items/icon_hell_ember.png") as Texture2D if currency == "hellEmber" else icon(str(CURRENCY_ICONS.get(currency, "coin")))


static func currency_icon(currency: String, px: int) -> Control:
	var r: TextureRect = icon_rect(str(CURRENCY_ICONS.get(currency, "coin")), px)
	if currency == "hellEmber": r.texture = currency_tex(currency)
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


## 50431 -> "50,431" in English, "50.431" in Vietnamese and German (owner, 2026-12-21).
static func fmt_int(n: int) -> String:
	var s: String = str(absi(n))
	var out: String = ""
	var sep: String = "." if Loc.comma_decimal() else ","
	while s.length() > 3:
		out = sep + s.right(3) + out
		s = s.left(s.length() - 3)
	return ("-" if n < 0 else "") + s + out


## An amount of a resource, on every screen: 999, then 2.3K, 12.3K, 123K, 1.2M (owner, 2026-12-26 and 27); cut off, never rounded up: nobody reads more than he has.
## `price`: what something costs is rounded up instead (1,250 is 1.3K), so that it never reads cheaper than it is.
static func fmt_short(n: int, price: bool = false) -> String:
	if absi(n) < 1000: return fmt_int(n)
	var unit: int = 1000 if absi(n) < 1000000 else (1000000 if absi(n) < 1000000000 else 1000000000)
	var step: int = roundi(float(unit) / (10.0 if absi(n) < unit * 100 else 1.0))   # what is shown: tenths up to 99.9, whole ones above
	if price and absi(n) % step > 0: return fmt_short((absi(n) + step - absi(n) % step) * signi(n))
	var tenths: int = floori(float(absi(n)) * 10.0 / float(unit))
	var out: String = str(floori(float(tenths) / 10.0))
	if tenths < 1000 and tenths % 10 > 0: out += ("," if Loc.comma_decimal() else ".") + str(tenths % 10)
	return ("-" if n < 0 else "") + out + str({1000: "K", 1000000: "M", 1000000000: "B"}[unit])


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


## Sets the font size of a one-line label so its text fits `room` px: the largest size from `max_size` down to `min_size` that does (a long Vietnamese name).
static func fit_font(lbl: Label, room: float, max_size: int, min_size: int = 20) -> void:
	var font: Font = lbl.get_theme_font(&"font")
	var fs: int = near_px(font, lbl.atr(lbl.text), room, max_size, min_size)
	while fs > min_size and font.get_string_size(lbl.atr(lbl.text), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > room:
		fs -= 1
	lbl.add_theme_font_size_override("font_size", fs)


## The size to start from when a text has to fit `room`: just above the one that will do, from its width at the largest. Every size that is only tried
## leaves a sheet of letters in memory (up to 2 MB), so going down one by one from the largest cost some 20 MB.
static func near_px(font: Font, text: String, room: float, most: int, least: int) -> int:
	var w: float = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, most).x
	return most if w <= room else clampi(ceili(float(most) * room / w) + 1, least, most)


## Old helper kept for the existing screens: sizes >= 44 get the gothic title face, the rest the body face.
static func style_label(lbl: Label, size: int, col: Color, outline: int = 6) -> void:
	lbl.add_theme_font_override("font", UiTokens.title_font() if size >= 44 else UiTokens.bold_font())
	lbl.add_theme_font_size_override("font_size", size + (6 if size >= 44 else 0))
	lbl.add_theme_color_override("font_color", col)
	lbl.add_theme_color_override("font_outline_color", UiTokens.INK)
	lbl.add_theme_constant_override("outline_size", maxi(3, outline))
	lbl.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.5))
	lbl.add_theme_constant_override("shadow_offset_y", 3)
