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
	strip_panel.anchor_left = 0.5; strip_panel.anchor_right = 0.5
	strip_panel.offset_left = -410.0; strip_panel.offset_right = 410.0
	strip_panel.offset_top = 356.0; strip_panel.offset_bottom = 396.0
	strip_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip_panel.visible = false
	strip_panel.add_theme_stylebox_override("panel", ThemeHelper.make_box(Color(0.06, 0.06, 0.09, 0.90), Color(0.54, 0.44, 0.28, 0.92), 2, 4))
	var strip_lbl := Label.new()
	strip_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	strip_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	strip_lbl.add_theme_font_size_override("font_size", 19)
	strip_lbl.add_theme_color_override("font_color", Color(0.95, 0.88, 0.70))
	strip_panel.add_child(strip_lbl)
	host.add_child(strip_panel)

	var backdrop := ColorRect.new()
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.color = Color(0.02, 0.02, 0.04, 0.86)
	backdrop.visible = false
	host.add_child(backdrop)

	var card := PanelContainer.new()
	card.anchor_left = 0.5; card.anchor_right = 0.5; card.anchor_top = 0.5; card.anchor_bottom = 0.5
	card.offset_left = -440.0; card.offset_right = 440.0; card.offset_top = -510.0; card.offset_bottom = 510.0
	card.add_theme_stylebox_override("panel", ThemeHelper.make_box(Color(0.08, 0.08, 0.11, 0.98), Color(0.64, 0.52, 0.32, 0.98), 3, 8))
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
	title_lbl.add_theme_font_size_override("font_size", 36)
	title_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.48))
	root_vbox.add_child(title_lbl)

	var sub_lbl := Label.new()
	sub_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub_lbl.add_theme_font_size_override("font_size", 23)
	sub_lbl.add_theme_color_override("font_color", Color(0.86, 0.84, 0.80))
	root_vbox.add_child(sub_lbl)

	var btn_box := VBoxContainer.new()
	btn_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	btn_box.alignment = BoxContainer.ALIGNMENT_CENTER
	btn_box.add_theme_constant_override("separation", 14)
	root_vbox.add_child(btn_box)
	return {"stripPanel": strip_panel, "stripLbl": strip_lbl, "backdrop": backdrop, "title": title_lbl, "sub": sub_lbl, "btnBox": btn_box}


static func format_strip_text(em: Node) -> String:
	var bl_cnt: int = (em.get("active_blessings") as Array).size()
	if str(em.get("mode")) == "GREED":
		var pot: Dictionary = em.get("greed_pot")
		return "GREED FLOOR %d (x%.1f)  •  Pot: %dG / %dS  •  Blessings: %d" % [
			int(em.get("greed_floor")), float(em.get("greed_mult")), int(pot.get("gold", 0)), int(pot.get("upgradeStones", 0)), bl_cnt
		]
	var cur: Dictionary = em.call("get_current_node")
	var tag: String = str(cur.get("role", cur.get("type", "NODE")))
	var mut: String = str(em.get("mutator"))
	var mut_txt: String = "" if mut == "NONE" else ("  •  [%s]" % mut.replace("_", " "))
	var ct_txt: String = "" if (em.get("active_contract") as Dictionary).is_empty() else "  •  [PACT]"
	return "NODE %d/%d [%s]  •  Blessings: %d%s%s" % [
		int(em.get("node_index")) + 1, maxi(1, (em.get("nodes") as Array).size()), tag, bl_cnt, mut_txt, ct_txt
	]


static func populate_blessings(box: VBoxContainer, choices: Array[Dictionary], picked_ids: Array[String], can_reroll: bool, can_take2: bool, online: bool, on_pick: Callable, on_ad: Callable) -> void:
	for bl: Dictionary in choices:
		var bid: String = str(bl.get("id", ""))
		var rar: String = str(bl.get("rarity", "COMMON"))
		var col: Color = RARITY_COLORS.get(rar, Color.WHITE)
		var b: Button = ThemeHelper.make_modal_button("[%s] %s\n%s" % [rar, str(bl.get("name", "")), str(bl.get("desc", ""))], col, 112.0, 23)
		b.disabled = picked_ids.has(bid)
		b.pressed.connect(func() -> void: on_pick.call(bid))
		box.add_child(b)
	var reroll_btn: Button = ThemeHelper.make_modal_button("REROLL 3 BLESSINGS [WATCH AD]" if online else "REROLL (OFFLINE)", Color(0.45, 0.88, 1.0), 86.0, 22)
	reroll_btn.disabled = not can_reroll or not online
	reroll_btn.pressed.connect(func() -> void: on_ad.call("blessing_reroll"))
	box.add_child(reroll_btn)
	if can_take2:
		var take2: Button = ThemeHelper.make_modal_button("ELITE BONUS: TAKE 2 BLESSINGS [WATCH AD]" if online else "TAKE 2 (OFFLINE)", Color(1.0, 0.82, 0.30), 86.0, 22)
		take2.disabled = not online
		take2.pressed.connect(func() -> void: on_ad.call("blessing_take_two"))
		box.add_child(take2)


static func add_choice_btn(box: VBoxContainer, txt: String, col: Color, min_h: float, disabled: bool, cb: Callable) -> void:
	var b: Button = ThemeHelper.make_modal_button(txt, col, min_h, 23)
	b.disabled = disabled
	b.pressed.connect(cb)
	box.add_child(b)
