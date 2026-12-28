class_name UiTokens
extends RefCounted
## Design tokens of the pixel-gothic UI: palette, art-pixel size, spacing, type scale and the three fonts.
## Every screen takes its colours and sizes from here so they stay consistent.

## One art pixel of the UI frames, in 1080-wide layout units.
const PX: float = 3.0
## Spacing scale (layout units).
const S1: float = 8.0
const S2: float = 16.0
const S3: float = 24.0
const S4: float = 32.0
const S6: float = 48.0
## Smallest comfortable touch target.
const TOUCH: float = 104.0
## Widest a screen's content gets (wider viewports centre it).
const CONTENT_W: float = 1080.0

# --- palette ---------------------------------------------------------------
const INK: Color = Color("0d0b10")
const STONE_950: Color = Color("110f15")
const STONE_900: Color = Color("17141c")
const STONE_800: Color = Color("201c27")
const STONE_700: Color = Color("2b2633")
const STONE_600: Color = Color("3a3343")
const STONE_500: Color = Color("4d4457")
const IRON_DARK: Color = Color("26242d")
const IRON: Color = Color("4f4b5a")
const IRON_LIGHT: Color = Color("8c8799")
const GOLD_DARK: Color = Color("6e4a14")
const GOLD: Color = Color("c4943a")
const GOLD_LIGHT: Color = Color("f3d27c")
const EMBER_DARK: Color = Color("6e1b0b")
const EMBER: Color = Color("c9481a")
const EMBER_MID: Color = Color("e8662a")
const EMBER_LIGHT: Color = Color("ff9d45")
const BLOOD_DARK: Color = Color("420a12")
const BLOOD: Color = Color("8f1b28")
const BLOOD_LIGHT: Color = Color("d9505a")
const JADE: Color = Color("2c8456")
const JADE_LIGHT: Color = Color("7fe0a2")
const ICE: Color = Color("3b78a6")
const ICE_LIGHT: Color = Color("a3dcff")
const TEXT: Color = Color("f1e7cf")
const TEXT_MUTED: Color = Color("a99f90")
const TEXT_DIM: Color = Color("6c6470")
const DIM: Color = Color(0.02, 0.01, 0.03, 0.72)

# --- type scale (layout units) ------------------------------------------------
const FS_DISPLAY: int = 92
const FS_TITLE: int = 56
const FS_HEADING: int = 38
const FS_BODY: int = 30
const FS_SMALL: int = 25
const FS_CAPTION: int = 22
const FS_NUMBER: int = 40

const FONT_BODY: String = "res://assets/fonts/Grenze-SemiBold.ttf"
const FONT_BODY_BOLD: String = "res://assets/fonts/Grenze-Bold.ttf"
const FONT_TITLE: String = "res://assets/fonts/GrenzeGotisch[wght].ttf"
const FONT_NUMBER: String = "res://assets/fonts/Grenze-Number.ttf"

## Japanese and Korean letters, only those the game's texts hold (tools/i18n/make_cjk_fonts.py: run it after changing a ja_ or ko_ table): the serif stands behind the gothic titles, the sans behind the rest.
const CJK_SERIF: String = "res://assets/fonts/CjkSerif-Bold.otf"
const CJK_SANS: String = "res://assets/fonts/CjkSans-Bold.otf"

static var _fonts: Dictionary = {}


## Body text: Grenze, the roman sister of the gothic titles, brought to the size of the layouts (tools/i18n/make_text_fonts.py).
static func body_font() -> Font:
	return _font("body", FONT_BODY, 0)


static func bold_font() -> Font:
	return _font("bold", FONT_BODY_BOLD, 0)


## Titles: Grenze Gotisch at weight 700.
static func title_font() -> Font:
	return _font("title", FONT_TITLE, 700)


## Numbers (currencies, HP, costs): Grenze with digits of one width.
static func number_font() -> Font:
	return _font("number", FONT_NUMBER, 0)


static func _font(key: String, path: String, weight: int) -> Font:
	if _fonts.has(key):
		return _fonts[key] as Font
	var base: FontFile = load(path) as FontFile
	base.fallbacks = [load(CJK_SERIF if path == FONT_TITLE else CJK_SANS) as Font]
	var f: Font = base
	if weight > 0:
		var v := FontVariation.new()
		v.base_font = base
		var ts: TextServer = TextServerManager.get_primary_interface()
		v.variation_opentype = {ts.name_to_tag("wght"): weight}
		v.opentype_features = {ts.name_to_tag("lnum"): 1}   # digits as tall as the capitals
		f = v
	_fonts[key] = f
	return f


## Lets go of the letters drawn so far, each size and outline a sheet of its own: 79 MB after a fight on the phone, and as much again beside it. Those a screen
## shows are drawn anew. Only while no text is on the screen (between Home and a fight).
static func forget_letters() -> void:
	for path: String in [FONT_BODY, FONT_BODY_BOLD, FONT_TITLE, FONT_NUMBER, CJK_SERIF, CJK_SANS]:
		var f: FontFile = load(path) as FontFile
		for i: int in f.get_cache_count(): f.clear_size_cache(i)


## A Label in one of the type roles: "display", "title", "heading", "body", "small", "caption", "number".
static func style(lbl: Control, role: String, col: Color = TEXT) -> void:
	var size: int = FS_BODY
	var font: Font = body_font()
	var outline: int = 0
	match role:
		"display":
			size = FS_DISPLAY; font = title_font(); outline = 12
		"title":
			size = FS_TITLE; font = title_font(); outline = 10
		"heading":
			size = FS_HEADING; font = bold_font(); outline = 6
		"small":
			size = FS_SMALL
		"caption":
			size = FS_CAPTION; font = body_font()
		"number":
			size = FS_NUMBER; font = number_font(); outline = 6
	lbl.add_theme_font_override("font", font)
	lbl.add_theme_font_size_override("font_size", size)
	lbl.add_theme_color_override("font_color", col)
	lbl.add_theme_color_override("font_outline_color", INK)
	lbl.add_theme_constant_override("outline_size", outline)
	lbl.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
	lbl.add_theme_constant_override("shadow_offset_x", 0)
	lbl.add_theme_constant_override("shadow_offset_y", 3 if role in ["display", "title", "heading", "number"] else 2)
