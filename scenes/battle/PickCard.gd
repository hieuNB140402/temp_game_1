class_name PickCard
extends Button
## One choice between two fights (RewardSheet): a card with its picture at the top, then what it gives as one big value and a few lines, its name, and its
## price in the corner. `d` says what stands on it (PickBook makes them):
## id, name, col; art (a scene of SCENES) or icon; big and sub (the value and what it is of); rows ([{icon, text, bad}]); note; harm (the note is what it costs: red); foot (the rarity);
## cost ({ad} | {gold, short} | {text}); off (shown but not to be taken).

const SHEET: String = "res://assets/sprites/ui/pick_posters.png"   # art_src/ui_modes/pick_posters.py
const SCENES: Array[String] = ["campfire", "bonfire", "altar", "merchant", "whetstone", "greed", "razor", "decline"]
const CELL: Vector2 = Vector2(168.0, 120.0)
const PX: float = 3.0         # an art pixel of the picture; a tall card shows it larger
const PX_TALL: float = 4.0
const RIM: float = 8.0
const ICON: float = 176.0
const FIGURE: float = 72.0     # rows of the picture that are lit: the words of a tall card start under them
const OUTLINE: Color = Color("0b090e")

static var _halo: GradientTexture2D

var info: Dictionary = {}


func setup(d: Dictionary, wide: bool) -> PickCard:
	info = d
	name = "Bless_" + str(d.get("id", ""))
	focus_mode = Control.FOCUS_NONE
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	clip_contents = true
	disabled = bool(d.get("off", false))
	HudChrome.states(self, "btn")
	if has_meta(&"btn_role"): remove_meta(&"btn_role")   # a card, not a role button
	ButtonKit.card(self, "a choice between two fights: a card with its picture")
	var ink := ColorRect.new()
	ink.color = UiTokens.INK
	_fill(ink)
	_picture(d, PX if wide else PX_TALL)
	_words(d, wide)
	add_child(SkillTreeArt.over("card"))
	_price(d.get("cost", {}) as Dictionary)
	return self


func _fill(c: Control) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM))


func _picture(d: Dictionary, px: float) -> void:
	var at: int = SCENES.find(str(d.get("art", "")))
	if at >= 0:
		var box := Control.new()
		box.clip_contents = true
		_fill(box)
		var pic: ModePoster = ModePoster.new().cut(SHEET, CELL, 4, at)
		pic.size = CELL * px
		box.add_child(pic)
		box.resized.connect(func() -> void: pic.position = Vector2(roundf((box.size.x - CELL.x * px) * 0.5), 0.0))
		return
	var halo := TextureRect.new()
	halo.texture = _light()
	halo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	halo.modulate = Color(d.get("col", Color.WHITE) as Color, 0.5)
	_fill(halo)
	var ic: TextureRect
	if str(d.get("icon", "")) == "energy":
		ic = EnergyIcon.make("energy")
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	else:
		ic = UiKit.icon_rect(str(d.get("icon", "star")), int(ICON))
	UiKit.crisp(ic)
	add_child(ic)
	ic.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	ic.offset_left = -ICON * 0.5; ic.offset_right = ICON * 0.5
	ic.offset_top = 34.0; ic.offset_bottom = 34.0 + ICON


## A tall card: the value under the picture, the name at the foot. A wide one (two in a row): all of it at the foot, the name first.
func _words(d: Dictionary, wide: bool) -> void:
	var v := VBoxContainer.new()
	v.name = "Words"
	v.add_theme_constant_override("separation", -7 if wide else 4)
	var scene: bool = d.has("art")
	v.alignment = BoxContainer.ALIGNMENT_END if wide else (BoxContainer.ALIGNMENT_CENTER if scene else BoxContainer.ALIGNMENT_BEGIN)
	_fill(v)
	v.offset_left = 18.0; v.offset_right = -18.0; v.offset_bottom = -(14.0 if wide else 22.0)
	v.offset_top = 0.0 if wide else (FIGURE * PX_TALL + 4.0 if scene else ICON + 52.0)
	var col: Color = d.get("col", UiTokens.GOLD_LIGHT) as Color
	var nm: Label = _label(str(d.get("name", "")), "title", col, 40 if scene and not wide else 34, true)
	if scene: v.add_child(nm)
	if d.has("big"):
		var big: Label = _label(str(d["big"]), "title", UiKit.CREAM, 48 if wide else (64 if scene else 80), true)
		if big.text.right(1) in ["K", "M"] and big.text[-2].is_valid_int(): big.add_theme_font_override("font", UiTokens.bold_font())   # 1.5K: the K like its digits
		v.add_child(big)
	if d.has("sub"): v.add_child(_label(str(d["sub"]), "body", UiKit.CREAM, 26 if wide else 28, true))
	if d.has("rows"):
		if not wide: v.add_child(_gap(14.0))
		for r: Dictionary in d["rows"] as Array: v.add_child(_row(r))
	if d.has("note"):
		if not wide: v.add_child(_gap(10.0))
		v.add_child(_label(str(d["note"]), "body" if d.has("harm") else "small", UiTokens.BLOOD_LIGHT if d.has("harm") else UiTokens.TEXT_MUTED, 27 if d.has("harm") else 25, true))
	if scene: return
	var push := _gap(0.0)
	push.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(push)
	v.add_child(nm)
	if d.has("foot"): v.add_child(_label(str(d["foot"]), "caption", col, 24, false))


## One line of what comes with it: its icon and a few words; what goes against the hero is red.
func _row(r: Dictionary) -> Control:
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", 8)
	hb.custom_minimum_size.y = 52.0
	var ic: Control
	if str(r.get("icon", "")) == "energy": ic = EnergyIcon.make("orb")
	else: ic = UiKit.icon_rect(str(r.get("icon", "star")), 40)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(ic)
	hb.add_child(_label(str(r.get("text", "")), "body", UiTokens.BLOOD_LIGHT if bool(r.get("bad", false)) else UiKit.CREAM, 27, false))
	return hb


func _price(c: Dictionary) -> void:
	if c.is_empty(): return
	var chip: PanelContainer
	if c.has("gold"):
		chip = CostChip.new().setup("gold", int(c["gold"]), 28, bool(c.get("short", false))).as_price()
	else:
		chip = PanelContainer.new()
		chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var box: ChamferBox = HomeChrome.make("chip")
		box.content_margin_left = 14.0; box.content_margin_right = 14.0; box.content_margin_top = 6.0; box.content_margin_bottom = 6.0
		chip.add_theme_stylebox_override("panel", box)
		var hb := HBoxContainer.new()
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hb.add_theme_constant_override("separation", 8)
		chip.add_child(hb)
		if c.has("ad"):
			hb.add_child(UiKit.icon_rect("ad", 40))
			hb.add_child(_label("AD", "body", UiTokens.GOLD_LIGHT, 28, false))
		else:
			hb.add_child(_label(str(c["text"]), "body", UiTokens.BLOOD_LIGHT, 28, false))
	add_child(chip)
	chip.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	chip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	chip.offset_right = -14.0; chip.offset_left = -14.0; chip.offset_top = 14.0


func _label(txt: String, role: String, col: Color, px: int, wrap: bool) -> Label:
	var l := Label.new()
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, role, col)
	if role == "body": l.add_theme_font_override("font", UiTokens.bold_font())
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_constant_override("outline_size", 8)
	l.add_theme_constant_override("line_spacing", -4)
	l.add_theme_color_override("font_outline_color", OUTLINE)
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func _gap(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size.y = h
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func _light() -> GradientTexture2D:
	if _halo == null:
		var g := Gradient.new()
		g.set_color(0, Color.WHITE); g.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
		_halo = GradientTexture2D.new()
		_halo.gradient = g; _halo.width = 48; _halo.height = 96
		_halo.fill = GradientTexture2D.FILL_RADIAL
		_halo.fill_from = Vector2(0.5, 0.18); _halo.fill_to = Vector2(1.15, 0.7)
	return _halo
