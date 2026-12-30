class_name SkillPlate
extends RefCounted
## The faces of the skill buttons (SkillDeck): a skill is a card with its picture (captured from the fight) filling it, its name on the dark foot, the
## icons of what it brings in the upper left corner and its cost in the upper right one; the basic attack is a wide bar with its picture at the left.
## Both keep the same parts under "Row": Tile, Name, Cost/Box/Val and Gem.

const RIM: float = 8.0         # the stone of the frame shows round the picture
const FOOT: float = 84.0       # room for a name of two lines
const NAME: Color = UiTokens.TEXT
const ALONE: int = 42   # the basic attack's name over the whole row
const BESIDE: Array[int] = [34, 27]   # the basic attack's name while EXECUTE stands beside it, on a wide screen and on a narrow one


static func card(sk: Dictionary) -> Button:
	var btn: Button = _button(sk, "btn")
	var row := Control.new()
	row.name = "Row"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, int(RIM))
	btn.add_child(row)
	var ink := ColorRect.new()
	ink.color = UiTokens.INK
	ink.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ink.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.add_child(ink)
	var tile: Control = _tile(sk, false)
	row.add_child(tile)
	var dusk := TextureRect.new()   # the picture sinks into the dark under the name
	dusk.texture = _dusk()
	dusk.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dusk.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(dusk)
	var nm: Label = _name(sk, 28)
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	row.resized.connect(func() -> void:   # a tall card keeps its picture square at the top and the name in the dark under it
		tile.size = Vector2(row.size.x, minf(row.size.y, row.size.x))
		dusk.position = Vector2(0.0, maxf(0.0, tile.size.y - 190.0))
		dusk.size = Vector2(row.size.x, row.size.y - dusk.position.y)
		nm.position = Vector2(6.0, minf(row.size.y - FOOT, tile.size.y - 10.0))
		nm.size = Vector2(row.size.x - 12.0, row.size.y - nm.position.y - 4.0)
		nm.add_theme_font_size_override("font_size", UiKit.near_px(UiTokens.bold_font(), nm.tr(nm.text), nm.size.x - 44.0, 28, 24)))   # a long name keeps off the frame
	row.add_child(nm)
	marks(row, sk, Vector2(6.0, 6.0))
	var chip: PanelContainer = _cost()
	chip.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	chip.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	chip.offset_right = -4.0; chip.offset_top = 4.0
	row.add_child(chip)
	btn.add_child(SkillTreeArt.over("card"))
	return btn


static func bar(sk: Dictionary) -> Button:
	var btn: Button = _button(sk, "primary")
	var row := HBoxContainer.new()
	row.name = "Row"
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	row.offset_right = -24.0
	row.add_theme_constant_override("separation", 16)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(row)
	var tile: Control = _tile(sk, true)
	tile.custom_minimum_size.x = 164.0
	row.add_child(tile)
	var nm: Label = _name(sk, 34)
	UiTokens.style(nm, "title", NAME)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pics := HBoxContainer.new()
	pics.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.resized.connect(func() -> void:   # beside EXECUTE there is no room for the picture and the icons
		tile.visible = btn.size.x > 600.0
		pics.visible = tile.visible and pics.get_child_count() > 0
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if tile.visible else HORIZONTAL_ALIGNMENT_CENTER
		nm.add_theme_font_size_override("font_size", ALONE if tile.visible else BESIDE[0 if btn.size.x > 420.0 else 1]))
	row.add_child(nm)
	for kind: String in SkillFacts.badges(sk):
		var b: Control = _badge(kind, Vector2.ZERO, 46.0)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		pics.add_child(b)
	row.add_child(pics)
	pics.visible = pics.get_child_count() > 0
	var chip: PanelContainer = _cost()
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(chip)
	return btn


static func _button(sk: Dictionary, family: String) -> Button:
	var btn := Button.new()
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	btn.focus_mode = Control.FOCUS_NONE
	btn.tooltip_text = str(sk.get("name", ""))
	HudChrome.states(btn, family)
	return btn


static func _name(sk: Dictionary, px: int) -> Label:
	var l := Label.new()
	l.name = "Name"
	l.text = str(sk.get("name", ""))
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.max_lines_visible = 2
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, "body", NAME)
	l.add_theme_font_override("font", UiTokens.bold_font())
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_constant_override("line_spacing", -5)
	l.add_theme_constant_override("outline_size", 8)
	l.add_theme_color_override("font_outline_color", Color("0b090e"))
	return l


static func _cost() -> PanelContainer:
	var chip := PanelContainer.new()
	chip.name = "Cost"
	chip.add_theme_stylebox_override("panel", HudChrome.make("chip"))
	chip.custom_minimum_size = Vector2(0.0, 54.0)
	chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cb := HBoxContainer.new()
	cb.name = "Box"
	cb.add_theme_constant_override("separation", 6)
	cb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chip.add_child(cb)
	var cl := Label.new()
	cl.name = "Val"
	cl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	cl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cb.add_child(cl)
	var gem := EnergyIcon.make()
	gem.name = "Gem"
	cb.add_child(gem)
	return chip


## The skill's own picture, filling its box.
static func _tile(sk: Dictionary, wide: bool) -> Control:
	var box := Control.new()
	box.name = "Tile"
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.clip_contents = true
	var tex: Texture2D = SkillTreeArt.picture(str(sk.get("id", "")), wide)
	if tex != null:
		var t: TextureRect = SkillTreeArt.picture_rect(tex)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		box.add_child(t)
	return box


## The icons of a skill from `at` on: what it brings in a row, and under it, smaller, what makes it stronger or what it spends.
static func marks(into: Control, sk: Dictionary, at: Vector2) -> void:
	var y: float = at.y
	for with: bool in [false, true]:
		var px: float = 34.0 if with else 46.0
		var kinds: Array[String] = SkillFacts.badges(sk, with)
		for i: int in kinds.size(): into.add_child(_badge(kinds[i], Vector2(at.x + float(i) * (px + 4.0), y), px))
		if not kinds.is_empty(): y += px + 4.0


## An effect's icon on ink: the pictures are busy.
static func _badge(kind: String, at: Vector2, px: float) -> Control:
	var plate := ColorRect.new()
	plate.color = Color("17131ae0")
	plate.position = at; plate.size = Vector2(px, px); plate.custom_minimum_size = plate.size
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ic: TextureRect = SkillDetail._icon(kind, px - 6.0)
	ic.position = Vector2(3.0, 3.0); ic.size = Vector2(px - 6.0, px - 6.0)
	plate.add_child(ic)
	return plate


static var _shade: GradientTexture2D

static func _dusk() -> GradientTexture2D:
	if _shade == null:
		var g := Gradient.new()
		g.set_color(0, Color(UiTokens.INK, 0.0)); g.set_color(1, Color(UiTokens.INK, 0.96))
		g.add_point(0.55, Color(UiTokens.INK, 0.82))
		_shade = GradientTexture2D.new()
		_shade.gradient = g; _shade.width = 4; _shade.height = 64
		_shade.fill_from = Vector2.ZERO; _shade.fill_to = Vector2(0.0, 1.0)
	return _shade
