class_name SkillTreeHead
extends VBoxContainer
## The top of the skill screen: the hero's picture, the wallet, the way back, the title on its plaque, and the band that says who the
## hero is and how to play them.

signal back_pressed

const HEADER_H: float = 226.0
const BAND_H: float = 150.0

var _chips: Dictionary = {}


func setup(hero: Dictionary) -> void:
	add_theme_constant_override("separation", 8)
	add_child(_header(hero))
	add_child(_band(hero))


func set_wallet(have: Dictionary) -> void:
	for c: String in _chips: (_chips[c] as CurrencyChip).set_value(UiKit.fmt_int(int(have.get(c, 0))))


func _header(hero: Dictionary) -> Control:
	var h := Control.new()
	h.custom_minimum_size = Vector2(0.0, HEADER_H)
	var pic := Panel.new()
	pic.position = Vector2(4.0, 2.0); pic.size = Vector2(124.0, 124.0)
	pic.add_theme_stylebox_override("panel", RankStyle.frame(RankStyle.unit_color(str(hero.get("rank", "")))))
	var path: String = SkillTreeArt.AVATAR % str(hero.get("id", ""))
	if ResourceLoader.exists(path):
		var art: TextureRect = SkillTreeArt.picture_rect(load(path) as Texture2D)
		art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
		pic.add_child(art)
	h.add_child(pic)
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	row.offset_left = 142.0; row.offset_right = -4.0; row.offset_top = 8.0; row.offset_bottom = 80.0
	row.add_theme_constant_override("separation", 12)
	h.add_child(row)
	for c: Array in [["gold", UiKit.GOLD], ["gems", UiKit.CYAN], ["hellEmber", UiKit.EMBER]]:
		var chip: CurrencyChip = CurrencyChip.new().setup(UiKit.currency_icon(str(c[0]), 46), c[1] as Color)
		row.add_child(chip)
		_chips[c[0]] = chip
	var back: Button = HomeChrome.arrow(-1, "BackBtn")
	back.position = Vector2(8.0, 129.0); back.size = Vector2(116.0, 97.0)
	back.pressed.connect(func() -> void: back_pressed.emit())
	h.add_child(back)
	var plaque := SkillTreeArt.Plaque.new()
	plaque.set_anchors_preset(Control.PRESET_CENTER_TOP)
	plaque.offset_left = -290.0; plaque.offset_right = 290.0; plaque.offset_top = 112.0; plaque.offset_bottom = 222.0
	h.add_child(plaque)
	var title := Label.new()
	title.text = "SKILL TREE"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	plaque.add_child(title)
	return h


## Who this is: the name, the rank letter and the archetype, then how the hero plays.
func _band(hero: Dictionary) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", StoneFrame.make("band").pad(28.0, 9.0, 18.0))
	p.custom_minimum_size = Vector2(0.0, BAND_H)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 0)
	p.add_child(vb)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 14)
	vb.add_child(top)
	top.add_child(RankStyle.badge(str(hero.get("rank", "")), false, 38.0))
	var nm := Label.new()
	nm.text = str(hero.get("name", ""))
	UiKit.style_label(nm, 32, UiTokens.GOLD_LIGHT, 5)
	top.add_child(nm)
	var kind := Label.new()
	kind.text = Loc.t(str(hero.get("archetype", "")))
	kind.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(kind, 23, UiTokens.TEXT_MUTED, 4)
	top.add_child(kind)
	var how := Label.new()
	how.text = Loc.t(str(hero.get("gimmick", "")))
	how.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	how.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	how.mouse_filter = Control.MOUSE_FILTER_IGNORE
	how.add_theme_constant_override("line_spacing", 0)
	UiKit.style_label(how, 25, UiTokens.TEXT, 3)
	vb.add_child(StoneScroll.make(how))
	return p
