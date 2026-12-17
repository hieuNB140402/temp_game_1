class_name ExpeditionModalBuilder
extends RefCounted
## Pure UI construction helper for ExpeditionOverlay strip, Blessing cards, Events, Contracts, and Greed modals.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const RARITY_COLORS: Dictionary = {
	"COMMON": Color(0.76, 0.80, 0.86),
	"RARE": Color(0.38, 0.78, 1.0),
	"EPIC": Color(1.0, 0.78, 0.28),
}


static func build_shell(host: Control) -> Dictionary:
	var strip_panel := PanelContainer.new()
	strip_panel.name = "ExpeditionStrip"   # HudLayout places it under the cards and moves the banner below it
	strip_panel.anchor_left = 0.5; strip_panel.anchor_right = 0.5
	strip_panel.offset_left = -410.0; strip_panel.offset_right = 410.0
	strip_panel.offset_top = 356.0; strip_panel.offset_bottom = 396.0
	strip_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip_panel.visible = false
	var strip_box: PixelBox = PixelKinds.tinted(Color(0.06, 0.06, 0.09, 0.92), Color(0.54, 0.44, 0.28), 2); PixelKinds.margins(strip_box, 16, 0)
	strip_panel.add_theme_stylebox_override("panel", strip_box)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip_panel.add_child(row)
	var strip_lbl := Label.new()
	strip_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	strip_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	strip_lbl.clip_text = true
	strip_lbl.add_theme_font_size_override("font_size", 19)
	strip_lbl.add_theme_color_override("font_color", Color(0.95, 0.88, 0.70))
	row.add_child(strip_lbl)
	var bag: Dictionary = {}   # the run's bag: blessings held, and the loot the kills sent flying into it
	for part: Array in [["star", "blessings", Color(1.0, 0.86, 0.5)], ["bag", "", Color.WHITE], ["coin", "gold", UiTokens.GOLD_LIGHT], ["stone", "upgradeStones", Color(0.72, 0.86, 1.0)], ["gem", "gems", Color(0.62, 0.95, 1.0)]]:
		var ic: TextureRect = UiKit.icon_rect(str(part[0]), 48 if str(part[0]) == "bag" else 24)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ic.pivot_offset = ic.custom_minimum_size * 0.5
		row.add_child(ic)
		bag[str(part[0]) + "Icon"] = ic
		if str(part[1]).is_empty():
			continue
		var n := Label.new()
		n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		UiTokens.style(n, "number", part[2] as Color)
		n.add_theme_font_size_override("font_size", 30)
		n.custom_minimum_size = Vector2(0, 40)
		row.add_child(n)
		bag[str(part[1])] = n
	host.add_child(strip_panel)

	var backdrop := ColorRect.new()
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.color = Color(0.02, 0.02, 0.04, 0.86)
	backdrop.visible = false
	host.add_child(backdrop)

	var card := PanelContainer.new()
	card.anchor_left = 0.5; card.anchor_right = 0.5; card.anchor_top = 0.5; card.anchor_bottom = 0.5
	card.offset_left = -440.0; card.offset_right = 440.0; card.offset_top = -510.0; card.offset_bottom = 510.0
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); card.add_theme_stylebox_override("panel", frame); UiLive.glints(card)
	backdrop.add_child(card)

	var margin := MarginContainer.new()
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		margin.add_theme_constant_override(side, 26)
	card.add_child(margin)
	var root_vbox := VBoxContainer.new()
	root_vbox.add_theme_constant_override("separation", 16)
	margin.add_child(root_vbox)

	var title_lbl := Label.new()
	title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(title_lbl, "title", UiTokens.GOLD_LIGHT)
	UiLive.plaque(title_lbl)
	root_vbox.add_child(title_lbl)

	var sub_lbl := Label.new()
	sub_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(sub_lbl, "small", UiTokens.TEXT_MUTED)
	root_vbox.add_child(sub_lbl)

	var btn_box := VBoxContainer.new()
	btn_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	btn_box.alignment = BoxContainer.ALIGNMENT_CENTER
	btn_box.add_theme_constant_override("separation", 14)
	root_vbox.add_child(btn_box)
	return {"stripPanel": strip_panel, "stripLbl": strip_lbl, "bag": bag, "backdrop": backdrop, "title": title_lbl, "sub": sub_lbl, "btnBox": btn_box}


static func format_strip_text(em: Node) -> String:
	if str(em.get("mode")) == "GREED":
		return "GREED FLOOR %d  (x%.1f)" % [int(em.get("greed_floor")), float(em.get("greed_mult"))]
	var cur: Dictionary = em.call("get_current_node")
	var tag: String = str(cur.get("role", cur.get("type", "NODE")))
	var mut: String = str(em.get("mutator"))
	var mut_txt: String = "" if mut == "NONE" else ("  •  [%s]" % mut.replace("_", " "))
	var ct_txt: String = "" if (em.get("active_contract") as Dictionary).is_empty() else "  •  [PACT]"
	return "NODE %d/%d [%s]%s%s" % [int(em.get("node_index")) + 1, maxi(1, (em.get("nodes") as Array).size()), tag, mut_txt, ct_txt]


## The bag's numbers: blessings held and ExpeditionManager.bag_totals (gems only in Greed).
static func refresh_bag(bag: Dictionary, em: Node) -> void:
	var t: Dictionary = em.call("bag_totals")
	(bag["blessings"] as Label).text = str((em.get("active_blessings") as Array).size())
	for k: String in ["gold", "upgradeStones", "gems"]:
		(bag[k] as Label).text = str(int(t.get(k, 0)))
	var greed: bool = str(em.get("mode")) == "GREED"
	(bag["gems"] as Label).visible = greed; (bag["gemIcon"] as Control).visible = greed


static func add_choice_btn(box: VBoxContainer, txt: String, col: Color, min_h: float, disabled: bool, cb: Callable) -> void:
	var b: Button = ThemeHelper.make_modal_button(txt, col, min_h, 23)
	b.disabled = disabled
	b.pressed.connect(cb)
	box.add_child(b)
