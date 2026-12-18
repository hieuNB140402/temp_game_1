class_name UiTheme
extends RefCounted
## The project-wide pixel-gothic Theme: fonts, every button state and variation (BtnPrimary, BtnGold, BtnDanger),
## panels (PanelContainer, Card, Slot, Chip), labels (LabelTitle, LabelMuted, LabelNumber), bars, sliders, toggles and scrollbars.

static var _tex: Dictionary = {}


## Project-wide theme (set on the root window by UiRouter): fonts, every button state, panels, cards, bars, sliders, toggles, scrollbars.
static func build() -> Theme:
	var t := Theme.new()
	t.default_font = UiTokens.body_font()
	t.default_font_size = UiTokens.FS_BODY
	_button_type(t, "Button", "btn", UiTokens.TEXT, UiTokens.INK, 3)
	for v: Array in [["BtnPrimary", "primary", UiTokens.TEXT, UiTokens.EMBER_DARK.darkened(0.4), 4], ["BtnGold", "gold", UiTokens.INK, Color(0, 0, 0, 0), 0], ["BtnDanger", "danger", UiTokens.TEXT, UiTokens.INK, 3], ["BtnCursed", "cursed", UiTokens.TEXT, Color("1e0b33"), 4]]:
		t.set_type_variation(str(v[0]), "Button")
		_button_type(t, str(v[0]), str(v[1]), v[2] as Color, v[3] as Color, int(v[4]))
	t.set_color("font_color", "Label", UiTokens.TEXT)
	t.set_color("font_outline_color", "Label", UiTokens.INK)
	t.set_constant("outline_size", "Label", 3)
	t.set_color("font_shadow_color", "Label", Color(0, 0, 0, 0.5))
	t.set_constant("shadow_offset_y", "Label", 2)
	t.set_constant("shadow_offset_x", "Label", 0)
	t.set_type_variation("LabelTitle", "Label")
	t.set_font("font", "LabelTitle", UiTokens.title_font())
	t.set_font_size("font_size", "LabelTitle", UiTokens.FS_TITLE)
	t.set_color("font_color", "LabelTitle", UiTokens.GOLD_LIGHT)
	t.set_constant("outline_size", "LabelTitle", 10)
	t.set_type_variation("LabelMuted", "Label")
	t.set_color("font_color", "LabelMuted", UiTokens.TEXT_MUTED)
	t.set_font_size("font_size", "LabelMuted", UiTokens.FS_SMALL)
	t.set_type_variation("LabelNumber", "Label")
	t.set_font("font", "LabelNumber", UiTokens.number_font())
	t.set_font_size("font_size", "LabelNumber", UiTokens.FS_NUMBER)
	t.set_stylebox("panel", "PanelContainer", PixelBox.make("panel"))
	for v: Array in [["Card", "card"], ["Slot", "slot"], ["Chip", "chip"]]:
		t.set_type_variation(str(v[0]), "PanelContainer")
		t.set_stylebox("panel", str(v[0]), PixelBox.make(str(v[1])))
	var bar_bg := StyleBoxFlat.new()
	bar_bg.bg_color = UiTokens.STONE_950
	bar_bg.set_border_width_all(3)
	bar_bg.border_color = UiTokens.INK
	var bar_fill := StyleBoxFlat.new()
	bar_fill.bg_color = UiTokens.EMBER_MID
	bar_fill.border_width_top = 3
	bar_fill.border_width_bottom = 3
	bar_fill.border_color = UiTokens.EMBER_DARK
	t.set_stylebox("background", "ProgressBar", bar_bg)
	t.set_stylebox("fill", "ProgressBar", bar_fill)
	t.set_color("font_color", "ProgressBar", UiTokens.TEXT)
	t.set_color("font_outline_color", "ProgressBar", UiTokens.INK)
	t.set_constant("outline_size", "ProgressBar", 4)
	t.set_font("font", "ProgressBar", UiTokens.number_font())
	var line := StyleBoxLine.new()
	line.color = UiTokens.GOLD_DARK
	line.thickness = 3
	t.set_stylebox("separator", "HSeparator", line)
	t.set_constant("separation", "HSeparator", 18)
	# sliders
	var track := StyleBoxFlat.new()
	track.bg_color = UiTokens.STONE_950
	track.set_border_width_all(3)
	track.border_color = UiTokens.INK
	track.content_margin_top = 9.0
	track.content_margin_bottom = 9.0
	var track_fill := track.duplicate() as StyleBoxFlat
	track_fill.bg_color = UiTokens.GOLD
	track_fill.border_color = UiTokens.GOLD_DARK
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", track_fill)
	t.set_stylebox("grabber_area_highlight", "HSlider", track_fill)
	t.set_icon("grabber", "HSlider", _knob(false))
	t.set_icon("grabber_highlight", "HSlider", _knob(true))
	# toggles
	t.set_icon("checked", "CheckButton", _toggle(true))
	t.set_icon("unchecked", "CheckButton", _toggle(false))
	t.set_stylebox("normal", "CheckButton", StyleBoxEmpty.new())
	t.set_stylebox("pressed", "CheckButton", StyleBoxEmpty.new())
	t.set_stylebox("hover", "CheckButton", StyleBoxEmpty.new())
	t.set_stylebox("hover_pressed", "CheckButton", StyleBoxEmpty.new())
	t.set_stylebox("focus", "CheckButton", StyleBoxEmpty.new())
	t.set_color("font_color", "CheckButton", UiTokens.TEXT)
	# scrollbars
	var grab := StyleBoxFlat.new()
	grab.bg_color = UiTokens.GOLD_DARK
	grab.content_margin_left = 6.0
	grab.content_margin_right = 6.0
	var grab_hi := grab.duplicate() as StyleBoxFlat
	grab_hi.bg_color = UiTokens.GOLD
	var scroll_bg := StyleBoxFlat.new()
	scroll_bg.bg_color = Color(UiTokens.STONE_950, 0.7)
	scroll_bg.content_margin_left = 6.0
	scroll_bg.content_margin_right = 6.0
	for bar: String in ["VScrollBar", "HScrollBar"]:
		t.set_stylebox("scroll", bar, scroll_bg)
		t.set_stylebox("grabber", bar, grab)
		t.set_stylebox("grabber_highlight", bar, grab_hi)
		t.set_stylebox("grabber_pressed", bar, grab_hi)
	return t


static func _button_type(t: Theme, type_name: String, kind: String, font_col: Color, outline_col: Color, outline: int) -> void:
	t.set_stylebox("normal", type_name, PixelBox.make(kind))
	t.set_stylebox("hover", type_name, PixelBox.make(kind + "_hover"))
	t.set_stylebox("pressed", type_name, PixelBox.make(kind + "_press"))
	t.set_stylebox("hover_pressed", type_name, PixelBox.make(kind + "_press"))
	t.set_stylebox("disabled", type_name, PixelBox.make(kind + "_disabled"))
	t.set_stylebox("focus", type_name, StyleBoxEmpty.new())
	t.set_font("font", type_name, UiTokens.bold_font())
	t.set_font_size("font_size", type_name, 28)
	t.set_color("font_color", type_name, font_col)
	t.set_color("font_hover_color", type_name, font_col.lightened(0.1))
	t.set_color("font_pressed_color", type_name, font_col.darkened(0.08))
	t.set_color("font_hover_pressed_color", type_name, font_col.darkened(0.08))
	t.set_color("font_focus_color", type_name, font_col)
	t.set_color("font_disabled_color", type_name, UiTokens.TEXT_DIM)
	t.set_color("font_outline_color", type_name, outline_col)
	t.set_constant("outline_size", type_name, outline)
	t.set_constant("h_separation", type_name, 14)


## Slider knob: a 12x12 art-pixel gold lozenge with a light rim, drawn at 3x.
static func _knob(hot: bool) -> ImageTexture:
	var key: String = "knob%d" % int(hot)
	if _tex.has(key):
		return _tex[key] as ImageTexture
	var n: int = 12
	var img: Image = Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y: int in range(n):
		for x: int in range(n):
			var d: int = absi(x * 2 - (n - 1)) + absi(y * 2 - (n - 1))
			if d <= n:
				var c: Color = UiTokens.INK
				if d <= n - 3:
					c = UiTokens.GOLD_LIGHT if (y < n / 2 - 1) else UiTokens.GOLD
					if hot:
						c = c.lightened(0.2)
				img.set_pixel(x, y, c)
	img.resize(n * 4, n * 4, Image.INTERPOLATE_NEAREST)
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_tex[key] = tex
	return tex


## On / off toggle: a 22x12 art-pixel switch drawn at 4x.
static func _toggle(on: bool) -> ImageTexture:
	var key: String = "tog%d" % int(on)
	if _tex.has(key):
		return _tex[key] as ImageTexture
	var w: int = 22
	var h: int = 12
	var img: Image = Image.create(w, h, false, Image.FORMAT_RGBA8)
	var track: Color = UiTokens.JADE if on else UiTokens.STONE_700
	for y: int in range(h):
		for x: int in range(w):
			var edge: bool = x == 0 or y == 0 or x == w - 1 or y == h - 1
			var corner: bool = (x == 0 or x == w - 1) and (y == 0 or y == h - 1)
			if corner:
				continue
			img.set_pixel(x, y, UiTokens.INK if edge else track)
	var kx: int = w - 11 if on else 1
	for y: int in range(1, h - 1):
		for x: int in range(kx, kx + 10):
			var rim: bool = y == 1 or y == h - 2 or x == kx or x == kx + 9
			img.set_pixel(x, y, UiTokens.INK if rim else (UiTokens.TEXT if y < h / 2 else UiTokens.TEXT_MUTED))
	img.resize(w * 4, h * 4, Image.INTERPOLATE_NEAREST)
	var tex: ImageTexture = ImageTexture.create_from_image(img)
	_tex[key] = tex
	return tex
