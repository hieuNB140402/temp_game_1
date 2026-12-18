class_name SkillDeck
extends RefCounted
## The skill area of the battle screen: a header ("SELECT TECHNIQUE" and a separate SKIP TURN button) and a two-column
## grid of compact skill buttons (name + AP cost chip). Tap casts; holding a skill for HOLD_SEC shows its details
## instead (the card closes on release and that press casts nothing).

const HOLD_SEC: float = 0.35


static func rebuild(decision_box: VBoxContainer, box: VBoxContainer, dm: Node, hero_data: Dictionary, stats: Dictionary, on_pick: Callable, on_skip: Callable) -> Dictionary:
	_header(decision_box, on_skip)
	for child: Node in box.get_children():
		child.queue_free()
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 14)
	box.add_child(grid)
	var ids: Array[String] = [str(hero_data.get("basicAttackId", ""))]
	for sid: Variant in hero_data.get("skillIds", []):
		ids.append(str(sid))
	var btn_map: Dictionary = {}
	var hero_id: String = str(hero_data.get("id", ""))
	for sid: String in ids:
		var sk: Dictionary = dm.call("get_skill", sid)
		if sk.is_empty():
			continue
		var cost: int = int(sk.get("apCost", 0))
		var btn: Button = _skill_button(sk, cost, ids.size() <= 4)
		btn.pressed.connect(func() -> void:
			if bool(btn.get_meta(&"long", false)):
				btn.set_meta(&"long", false)   # the hold showed the details: this release casts nothing
				return
			if not bool(btn.get_meta(&"affordable", true)):
				UiMotion.pulse(btn.get_node("Row/Cost") as Control, 0.25)   # not enough AP: the cost chip pulses
				return
			on_pick.call(sid))
		btn.button_down.connect(func() -> void:
			btn.set_meta(&"held", true)
			btn.set_meta(&"long", false)
			_hold_strip(btn, true)
			VfxKit.later(btn, HOLD_SEC, func() -> void:
				if bool(btn.get_meta(&"held", false)):
					btn.set_meta(&"long", true)
					SkillDetail.show_for(btn, sk, int(btn.get_meta(&"ap_cost", cost)), stats, SkillInfo.tree_desc(hero_id, sid, btn.get_tree()))))   # real time: a slow-motion beat must not stretch the hold
		btn.button_up.connect(func() -> void:
			btn.set_meta(&"held", false)
			_hold_strip(btn, false)
			SkillDetail.hide_from(btn))
		if str(sk.get("type", "")) != "BASIC":
			UiLive.shine(btn, randf_range(0.0, 3.0))
		grid.add_child(btn)
		btn_map[sid] = {"btn": btn, "cost": cost, "skill": sk, "stats": stats}
	return btn_map


## Dims what the current AP cannot pay (still holdable, so its details can be read) and re-prices skills a hero
## mechanic makes cheaper or dearer.
static func refresh(btn_map: Dictionary, fsm: BattleFSM, current_ap: int) -> void:
	for entry: Dictionary in btn_map.values():
		var cost: int = fsm.skill_cost(entry["skill"] as Dictionary)
		var btn: Button = entry["btn"] as Button
		var was: bool = bool(btn.get_meta(&"affordable", true))
		var ok: bool = current_ap >= cost and not RunRules.skill_locked(fsm, entry["skill"] as Dictionary)   # No Skills seals it
		btn.set_meta(&"affordable", ok)
		btn.modulate = Color.WHITE if ok else (Color(0.42, 0.4, 0.46, 0.7) if current_ap >= cost else Color(0.62, 0.6, 0.66, 0.85))
		if ok and not was:
			UiMotion.pulse(btn, 0.07)   # just became affordable
		if cost != int(entry["cost"]):
			entry["cost"] = cost
		_set_cost(btn, entry["skill"] as Dictionary, cost, ok)


static func _header(decision_box: VBoxContainer, on_skip: Callable) -> void:
	var title: Label = decision_box.get_node_or_null("Title") as Label
	if decision_box.get_node_or_null("DeckHeader") != null or title == null:
		return
	var head := HBoxContainer.new()
	head.name = "DeckHeader"
	head.add_theme_constant_override("separation", 16)
	decision_box.add_child(head)
	decision_box.move_child(head, title.get_index())
	title.reparent(head)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	UiTokens.style(title, "heading", UiTokens.GOLD_LIGHT)
	var skip := Button.new()
	skip.name = "SkipTurnBtn"
	skip.custom_minimum_size = Vector2(250.0, 96.0)
	skip.focus_mode = Control.FOCUS_NONE
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 10)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	skip.add_child(hb)
	var glass: TextureRect = UiKit.icon_rect("hourglass", 48)
	glass.pivot_offset = Vector2(24.0, 24.0)
	hb.add_child(glass)
	var tw: Tween = glass.create_tween().set_loops()   # the sand turns over now and then
	tw.tween_interval(2.6)
	tw.tween_property(glass, "rotation", PI, 0.45).as_relative().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT)
	var l := Label.new()
	l.text = "SKIP TURN"
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, "small", UiTokens.TEXT)
	hb.add_child(l)
	skip.tooltip_text = "Pass the turn to the enemy (no AP)"
	skip.pressed.connect(on_skip)
	head.add_child(skip)


static func _skill_button(sk: Dictionary, cost: int, roomy: bool) -> Button:
	var btn := Button.new()
	btn.custom_minimum_size = Vector2(0.0, 118.0 if roomy else 104.0)
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	btn.focus_mode = Control.FOCUS_NONE
	btn.tooltip_text = str(sk.get("name", ""))
	btn.theme_type_variation = "BtnPrimary" if str(sk.get("type", "")) == "BASIC" else ""
	var hb := HBoxContainer.new()
	hb.name = "Row"
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 30.0
	hb.offset_right = -24.0
	hb.offset_bottom = -9.0
	hb.add_theme_constant_override("separation", 10)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(hb)
	var ic: TextureRect = UiKit.icon_rect(kind_icon(sk), 48)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(ic)
	var name_lbl := Label.new()
	name_lbl.name = "Name"
	name_lbl.text = str(sk.get("name", "")).to_upper()
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name_lbl.max_lines_visible = 2
	name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(name_lbl, "small", UiTokens.TEXT)
	name_lbl.add_theme_font_override("font", UiTokens.bold_font())
	hb.add_child(name_lbl)
	var chip := PanelContainer.new()
	chip.name = "Cost"
	chip.theme_type_variation = "Chip"
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cl := Label.new()
	cl.name = "Val"
	cl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chip.add_child(cl)
	hb.add_child(chip)
	_set_cost(btn, sk, cost, true)
	return btn


static func _set_cost(btn: Button, sk: Dictionary, cost: int, affordable: bool) -> void:
	btn.set_meta(&"ap_cost", cost)
	var cl: Label = btn.get_node_or_null("Row/Cost/Val") as Label
	if cl == null:
		return
	var gain: bool = cost == 0 and int(sk.get("apGain", 0)) > 0
	cl.text = SkillInfo.cost_text(sk, cost)
	UiTokens.style(cl, "number", UiTokens.JADE_LIGHT if gain else (UiTokens.GOLD_LIGHT if affordable else UiTokens.BLOOD_LIGHT))
	cl.add_theme_font_size_override("font_size", 34)


## An icon for what a skill mostly does: a buff, several hits, a drain, a pierce, a heavy break or a plain cut.
static func kind_icon(sk: Dictionary) -> String:
	if bool(sk.get("selfOnly", false)) or bool(sk.get("noDamage", false)):
		return "shield"
	if float(sk.get("lifestealRatio", 0.0)) > 0.0 or float(sk.get("hpCostPct", 0.0)) > 0.0:
		return "drop"
	if int(sk.get("hits", 1)) > 1:
		return "swords"
	if float(sk.get("ignoreDefRatio", 0.0)) >= 0.25:
		return "bolt"
	if int(sk.get("breakDamage", 0)) >= 50:
		return "skull"
	return "sword"


## While a skill is held, an ember strip fills along its bottom edge over HOLD_SEC (then the details open).
static func _hold_strip(btn: Button, on: bool) -> void:
	var strip: ColorRect = btn.get_node_or_null("HoldStrip") as ColorRect
	if strip == null:
		strip = ColorRect.new()
		strip.name = "HoldStrip"
		strip.color = Color(UiTokens.GOLD_LIGHT, 0.9)
		strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		btn.add_child(strip)
	strip.visible = on
	if not on:
		return
	strip.position = Vector2(12.0, btn.size.y - 21.0)
	strip.size = Vector2(0.0, 6.0)
	var tw: Tween = strip.create_tween().set_ignore_time_scale(true)
	tw.tween_property(strip, "size:x", btn.size.x - 24.0, HOLD_SEC)

