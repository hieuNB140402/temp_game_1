class_name HudStyle
extends RefCounted
## Battle cards in the pixel-gothic kit: the name as a heading (gold for the hero, blood for the enemy), a tall
## bevelled HP bar with tick marks and the number on the bar, a thin break bar, AP as nine ember crystals with the count
## beside them, and card bands coloured by side.

const HP_H: float = 46.0
const BREAK_H: float = 18.0
const GEM: Vector2 = Vector2(27.0, 33.0)


static func apply(hud: Node) -> void:
	var hero_card: PanelContainer = hud.get("hero_card")
	var enemy_card: PanelContainer = hud.get("enemy_card")
	hero_card.add_theme_stylebox_override("panel", _card(UiTokens.GOLD_DARK))
	enemy_card.add_theme_stylebox_override("panel", _card(UiTokens.BLOOD))
	UiTokens.style(hud.get("hero_name_lbl") as Label, "heading", UiTokens.GOLD_LIGHT)
	UiTokens.style(hud.get("enemy_name_lbl") as Label, "heading", UiTokens.BLOOD_LIGHT)
	(hud.get("enemy_name_lbl") as Label).add_theme_font_size_override("font_size", 32)
	(hud.get("hero_name_lbl") as Label).add_theme_font_size_override("font_size", 32)
	UiTokens.style(hud.get("wave_lbl") as Label, "caption", UiTokens.TEXT_MUTED)
	_bar(hud.get("hero_hp_bar") as ProgressBar, hud.get("hero_hp_lbl") as Label, HP_H, UiTokens.JADE_LIGHT, UiTokens.JADE)
	_bar(hud.get("enemy_hp_bar") as ProgressBar, hud.get("enemy_hp_lbl") as Label, HP_H, UiTokens.BLOOD_LIGHT, UiTokens.BLOOD)
	_bar(hud.get("enemy_break_bar") as ProgressBar, null, BREAK_H, UiTokens.ICE_LIGHT, UiTokens.ICE)
	_portraits(hud)
	_icon_beside(hud.get("hero_hp_bar") as ProgressBar, "heart", true)
	_icon_beside(hud.get("enemy_hp_bar") as ProgressBar, "skull", false)
	_icon_beside(hud.get("enemy_break_bar") as ProgressBar, "shield", false)
	for side: Array in [[hud.get("hero_hp_bar"), hero_card], [hud.get("enemy_hp_bar"), enemy_card]]:
		var lh := HudLive.LowHp.new()
		lh.bar = side[0] as ProgressBar
		lh.card = side[1] as Control
		lh.hero = side[1] == hero_card
		(side[1] as Node).add_child(lh)
	var ap: Label = hud.get("ap_lbl") as Label
	var row: HBoxContainer = hud.get("ap_orbs_row") as HBoxContainer
	if ap.get_parent() != row:
		var hp_row: Control = ap.get_parent() as Control
		ap.reparent(row)
		hp_row.visible = false
	row.add_theme_constant_override("separation", 4)
	ap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ap.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	UiTokens.style(ap, "number", UiTokens.EMBER_LIGHT)
	ap.add_theme_font_size_override("font_size", 36)
	if row.get_node_or_null("Shimmer") == null:
		var sh := HudLive.GemShimmer.new()
		sh.name = "Shimmer"
		sh.label = ap
		row.add_child(sh)


## Framed portraits on the outer side of each card (hero left of his name, enemy right of its name) and a badge.
static func _portraits(hud: Node) -> void:
	var name_lbl: Label = hud.get("hero_name_lbl") as Label
	if name_lbl.get_parent().name == &"NameRow":
		return
	var vb: VBoxContainer = name_lbl.get_parent() as VBoxContainer
	var row := HBoxContainer.new()
	row.name = "NameRow"
	row.add_theme_constant_override("separation", 12)
	vb.add_child(row)
	vb.move_child(row, name_lbl.get_index())
	var hp := HudLive.Portrait.new()
	hp.actor = hud.get("hero_actor") as UnitActor
	row.add_child(hp)
	name_lbl.reparent(row)
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var head: HBoxContainer = (hud.get("enemy_name_lbl") as Label).get_parent() as HBoxContainer
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_child(col)
	var line := HBoxContainer.new()   # the epithet ("Rustbone Warden") in the free space left of the name; it trims itself before the name does
	line.add_theme_constant_override("separation", 10)
	col.add_child(line)
	var title := Label.new()
	title.name = "EnemyTitle"
	title.visible = false
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	title.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	UiTokens.style(title, "caption", UiTokens.TEXT_MUTED)
	title.add_theme_font_size_override("font_size", UiTokens.FS_CAPTION - 4)   # "Rustbone Warden" fits beside the name on a narrow card
	line.add_child(title)
	var en: Label = hud.get("enemy_name_lbl") as Label
	en.reparent(line)
	en.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var sub := HBoxContainer.new()
	sub.alignment = BoxContainer.ALIGNMENT_END
	sub.add_theme_constant_override("separation", 10)
	col.add_child(sub)
	var badge := Label.new()
	badge.visible = false
	sub.add_child(badge)
	(hud.get("wave_lbl") as Label).reparent(sub)
	var ep := HudLive.Portrait.new()
	ep.actor = hud.get("enemy_actor") as UnitActor
	ep.hero = false
	ep.fsm = hud.get("fsm") as BattleFSM
	ep.badge = badge
	head.add_child(ep)


static func enemy_title(hud: Node, text: String) -> void:
	var lbl: Label = (hud.get("enemy_name_lbl") as Label).get_parent().get_node_or_null("EnemyTitle") as Label
	if lbl != null:
		lbl.text = text
		lbl.visible = not text.is_empty()


## A pixel icon beside a bar (left of the hero's, right of the enemy's), in a row that takes the bar's place.
static func _icon_beside(bar: ProgressBar, icon_name: String, left: bool) -> void:
	if bar.get_parent().name.begins_with("BarRow"):
		return
	var parent: Node = bar.get_parent()
	var row := HBoxContainer.new()
	row.name = "BarRow" + str(bar.name)
	row.add_theme_constant_override("separation", 6)
	parent.add_child(row)
	parent.move_child(row, bar.get_index())
	bar.reparent(row)
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var ic: TextureRect = UiKit.icon_rect(icon_name, 48 if bar.custom_minimum_size.y > 30.0 else 24)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(ic)
	if left:
		row.move_child(ic, 0)


static func _card(band: Color) -> PixelBox:
	var b: PixelBox = PixelKinds.tinted(Color(0.075, 0.072, 0.10, 0.94), band, 3)
	b.corners = "bracket"
	b.corner_col = band.lightened(0.25)
	PixelKinds.margins(b, 18, 12)
	return b


## A tall pixel bar; its number (when given) moves onto the bar, centred, in pixel digits.
static func _bar(bar: ProgressBar, num: Label, h: float, top: Color, bottom: Color) -> void:
	bar.custom_minimum_size.y = h
	bar.add_theme_stylebox_override("background", PixelBarBox.make("back"))
	bar.add_theme_stylebox_override("fill", PixelBarBox.make("fill", top, bottom))
	var fx: Node = null
	for c: Node in bar.get_children():
		if c.has_method("reset"):
			fx = c
	if fx != null:
		fx.set("ticks", 10)
	if num != null and num.get_parent() != bar:
		num.reparent(bar)
		num.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		num.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiTokens.style(num, "number", UiTokens.TEXT)
		num.add_theme_font_size_override("font_size", 38)
		num.add_theme_constant_override("outline_size", 8)


## AP crystal styles (lit / empty) for ThemeHelper's orbs.
static func gem(lit: bool) -> PixelBarBox:
	return PixelBarBox.make("gem", UiTokens.GOLD_LIGHT, UiTokens.EMBER) if lit else PixelBarBox.make("gem", UiTokens.STONE_600, UiTokens.STONE_900)
