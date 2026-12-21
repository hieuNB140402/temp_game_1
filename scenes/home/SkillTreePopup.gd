class_name SkillTreePopup
extends Control
## Modal skill tree + loadout editor for one hero. Built in code; unlock with Hell Ember + Gold, equip up to maxLoadout.

signal closed

const NODE_W: float = 290.0
const NODE_H: float = 132.0
const COL_STEP: float = 330.0
const ROW_STEP: float = 178.0
const PAD: float = 20.0
const AREA_W: float = PAD * 2.0 + COL_STEP * 2.0 + NODE_W   # three columns fill the width; a fourth branch narrows every column (Aldric)

var hero_id: String = ""
var _sel: String = ""
var _node_btns: Dictionary = {}
var _tree_area: Control
var _node_w: float = NODE_W
var _col_step: float = COL_STEP
var _lines: Control
var _loadout_row: HBoxContainer
var _currency_lbl: Label
var _gold_lbl: Label
var _loadout_lbl: Label
var _detail_lbl: Label
var _unlock_btn: Button
var _equip_btn: Button


func open_for(new_hero_id: String) -> void:
	hero_id = new_hero_id
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_shell()
	_refresh()


func _stm() -> Node:
	return get_tree().root.get_node("SkillTreeManager")


func _dm() -> Node:
	return get_tree().root.get_node("DataManager")


func _build_shell() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.0, 0.0, 0.80)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	column.pad = Vector4(24.0, 24.0, 24.0, 24.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); panel.add_theme_stylebox_override("panel", frame); UiLive.glints(panel)
	column.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	panel.add_child(margin)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	margin.add_child(vb)

	var head := HBoxContainer.new()
	vb.add_child(head)
	var title := Label.new()
	title.text = Loc.t("SKILL TREE — %s") % Loc.t(str(_dm().call("get_hero", hero_id).get("name", hero_id)))
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", UiTokens.GOLD_LIGHT)
	head.add_child(title)
	var close_btn := Button.new()
	close_btn.text = "X"
	close_btn.custom_minimum_size = Vector2(96, 96)
	close_btn.add_theme_font_size_override("font_size", 28); ButtonKit.assign(close_btn, "danger")
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)

	var wallet := HBoxContainer.new()
	wallet.add_theme_constant_override("separation", 10)
	vb.add_child(wallet)
	wallet.add_child(EmberIcon.new())
	_currency_lbl = Label.new()
	_currency_lbl.add_theme_font_size_override("font_size", 28)
	_currency_lbl.add_theme_color_override("font_color", Color(1.0, 0.72, 0.38))
	_currency_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	wallet.add_child(_currency_lbl)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	wallet.add_child(spacer)
	_gold_lbl = Label.new()
	_gold_lbl.add_theme_font_size_override("font_size", 26)
	_gold_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	wallet.add_child(_gold_lbl)
	_loadout_lbl = Label.new()
	_loadout_lbl.add_theme_font_size_override("font_size", 22)
	vb.add_child(_loadout_lbl)
	_loadout_row = HBoxContainer.new()
	_loadout_row.add_theme_constant_override("separation", 8)
	vb.add_child(_loadout_row)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(scroll)
	_tree_area = Control.new()
	_tree_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_tree_area)
	_lines = Control.new()
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lines.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_lines.draw.connect(_draw_lines)
	_tree_area.add_child(_lines)

	_detail_lbl = Label.new()
	_detail_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_detail_lbl.custom_minimum_size = Vector2(0, 130)
	_detail_lbl.add_theme_font_size_override("font_size", 22)
	vb.add_child(_detail_lbl)
	var btns := HBoxContainer.new()
	btns.add_theme_constant_override("separation", 12)
	vb.add_child(btns)
	_unlock_btn = _make_action_button(btns, _on_unlock, "primary")
	_equip_btn = _make_action_button(btns, _on_equip, "primary")   # UNEQUIP turns it secondary (_update_detail)


func _make_action_button(parent: Control, handler: Callable, role: String) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, 96)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", 26)
	ButtonKit.style(b, role)
	b.pressed.connect(handler)
	parent.add_child(b)
	return b


func _refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	_currency_lbl.text = Loc.t("Hell Ember  x %d") % int(sm.call("get_currency", "hellEmber"))
	_gold_lbl.text = Loc.t("Gold  %d") % int(sm.call("get_currency", "gold"))
	var max_slots: int = int(_stm().call("get_max_loadout", hero_id))
	var loadout: Array = _stm().call("get_loadout", hero_id)
	_loadout_lbl.text = Loc.t("LOADOUT %d / %d  (tap a slot to unequip)") % [loadout.size(), max_slots]
	_rebuild_loadout(loadout, max_slots)
	_rebuild_nodes()
	_update_detail()
	_lines.queue_redraw()


func _rebuild_loadout(loadout: Array, max_slots: int) -> void:
	for c: Node in _loadout_row.get_children():
		c.queue_free()
	for i: int in range(max_slots):
		var b := Button.new()
		b.custom_minimum_size = Vector2(0, 96)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # Vietnamese names are long: wrap instead of clipping
		b.add_theme_font_size_override("font_size", 16)
		BattleThemeHelper.style_skill_button(b)
		if i < loadout.size():
			var sid: String = str(loadout[i])
			b.text = str(_dm().call("get_skill", sid).get("name", sid))
			b.pressed.connect(func() -> void: _stm().call("toggle_equip", hero_id, sid); _refresh())
		else:
			b.text = "—"
			b.disabled = true
		_loadout_row.add_child(b)


func _rebuild_nodes() -> void:
	for b: Variant in _node_btns.values():
		(b as Node).queue_free()
	_node_btns.clear()
	var tree: Dictionary = _stm().call("get_tree_def", hero_id)
	var max_col: int = 0
	var max_row: int = 0
	for n: Variant in tree.get("nodes", []):
		max_col = maxi(max_col, int(((n as Dictionary).get("pos", [0, 0]) as Array)[0]))
	var gap: float = COL_STEP - NODE_W
	_node_w = minf(NODE_W, (AREA_W - PAD * 2.0 - gap * float(max_col)) / float(max_col + 1))
	_col_step = _node_w + gap
	for n: Variant in tree.get("nodes", []):
		var nd: Dictionary = n
		var pos: Array = nd.get("pos", [0, 0])
		max_col = maxi(max_col, int(pos[0])); max_row = maxi(max_row, int(pos[1]))
		var btn := Button.new()
		ButtonKit.card(btn, "a skill-tree node: tinted by its branch, a gold border when picked")
		btn.size = Vector2(_node_w, NODE_H)
		btn.position = Vector2(PAD + float(pos[0]) * _col_step, PAD + float(pos[1]) * ROW_STEP)
		btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		btn.add_theme_font_size_override("font_size", (22 if _node_w >= NODE_W else 19) - (2 if Loc.is_vi() else 0))   # a narrower column (four branches): a smaller name; Vietnamese names are wider
		_style_node_button(btn, nd)
		var nid: String = str(nd["id"])
		btn.pressed.connect(func() -> void: _sel = nid; _refresh())
		_tree_area.add_child(btn)
		_node_btns[nid] = btn
	_tree_area.custom_minimum_size = Vector2(PAD * 2.0 + float(max_col) * _col_step + _node_w, PAD * 2.0 + float(max_row) * ROW_STEP + NODE_H)


func _style_node_button(btn: Button, nd: Dictionary) -> void:
	var nid: String = str(nd["id"])
	var sk: Dictionary = _dm().call("get_skill", str(nd.get("skillId", "")))
	var unlocked: bool = bool(_stm().call("is_unlocked", hero_id, nid))
	var can: bool = bool(_stm().call("can_unlock", hero_id, nid)["ok"])
	var equipped: bool = unlocked and bool(_stm().call("is_equipped", hero_id, str(nd.get("skillId", ""))))
	var accent: Color = _branch_color(str(nd.get("branch", "")))
	var state_txt: String = Loc.t("EQUIPPED" if equipped else ("UNLOCKED" if unlocked else ("READY" if can else "LOCKED")))
	btn.text = "%s\n%s" % [Loc.up(str(sk.get("name", nd.get("skillId", "")))), state_txt]
	var bg: Color = accent.darkened(0.55) if unlocked else Color(0.10, 0.09, 0.13, 0.96)
	var border: Color = Color(1.0, 0.90, 0.45) if (equipped or nid == _sel) else (accent if (unlocked or can) else accent.darkened(0.6))
	btn.add_theme_stylebox_override("normal", PixelKinds.tinted(bg, border, 4 if nid == _sel else 3, 10.0))
	btn.add_theme_stylebox_override("hover", PixelKinds.tinted(bg.lightened(0.1), border.lightened(0.2), 3, 10.0))
	btn.add_theme_stylebox_override("pressed", PixelKinds.tinted(bg.lightened(0.05), border, 4, 10.0))
	btn.add_theme_color_override("font_color", Color(0.95, 0.90, 0.80) if (unlocked or can) else Color(0.55, 0.53, 0.58))


func _branch_color(branch_id: String) -> Color:
	for b: Variant in _stm().call("get_tree_def", hero_id).get("branches", []):
		if str((b as Dictionary).get("id", "")) == branch_id:
			return Color.html(str((b as Dictionary).get("color", "#CCCCCC")))
	return Color(0.8, 0.8, 0.8)


func _draw_lines() -> void:
	var tree: Dictionary = _stm().call("get_tree_def", hero_id)
	for n: Variant in tree.get("nodes", []):
		var nd: Dictionary = n
		if not _node_btns.has(str(nd["id"])):
			continue
		var to_btn: Button = _node_btns[str(nd["id"])]
		for req: Variant in nd.get("requires", []):
			if not _node_btns.has(str(req)):
				continue
			var from_btn: Button = _node_btns[str(req)]
			var done: bool = bool(_stm().call("is_unlocked", hero_id, str(req)))
			var col: Color = Color(1.0, 0.62, 0.25, 0.95) if done else Color(0.35, 0.33, 0.40, 0.8)
			_lines.draw_line(from_btn.position + Vector2(_node_w * 0.5, NODE_H), to_btn.position + Vector2(_node_w * 0.5, 0.0), col, 4.0)


func _update_detail() -> void:
	_unlock_btn.visible = false
	_equip_btn.visible = false
	if _sel.is_empty():
		_detail_lbl.text = "Tap a skill to inspect it. Farm Hell Ember from stage clears, Elite nodes and Bosses to unlock deeper skills."
		return
	var nd: Dictionary = _stm().call("get_node_def", hero_id, _sel)
	var sid: String = str(nd.get("skillId", ""))
	var sk: Dictionary = _dm().call("get_skill", sid)
	var unlocked: bool = bool(_stm().call("is_unlocked", hero_id, _sel))
	var cost: Dictionary = nd.get("cost", {})
	_detail_lbl.text = "%s — %s\n%s\n%s" % [Loc.t(str(sk.get("name", sid))), _skill_stats(sk), Loc.t(str(nd.get("desc", ""))), "" if unlocked else Loc.t("Cost: %d Hell Ember + %d Gold") % [int(cost.get("hellEmber", 0)), int(cost.get("gold", 0))]]
	if unlocked:
		var equipped: bool = bool(_stm().call("is_equipped", hero_id, sid))
		var full: bool = (_stm().call("get_loadout", hero_id) as Array).size() >= int(_stm().call("get_max_loadout", hero_id))
		_equip_btn.visible = true
		_equip_btn.text = "UNEQUIP" if equipped else ("LOADOUT FULL" if full else "EQUIP")
		_equip_btn.disabled = (not equipped) and full
		ButtonKit.style(_equip_btn, "secondary" if equipped or full else "primary")   # EQUIP is the primary, UNEQUIP and LOADOUT FULL are not
	else:
		var chk: Dictionary = _stm().call("can_unlock", hero_id, _sel)
		_unlock_btn.visible = true
		_unlock_btn.disabled = not bool(chk["ok"])
		_unlock_btn.text = "UNLOCK" if bool(chk["ok"]) else str(chk["reason"]).to_upper()


func _skill_stats(sk: Dictionary) -> String:
	var parts: Array[String] = ["%d AP" % int(sk.get("apCost", 0))]
	if sk.has("info"):
		parts.append(Loc.t(str(sk["info"])))   # hero mechanics describe themselves (Nghiệp Hỏa, stances)
		if not bool(sk.get("selfOnly", false)) and not bool(sk.get("noDamage", false)):
			parts.append(Loc.t("x%.2f dmg") % (float(sk.get("damageMultiplier", 1.0)) * float(maxi(1, int(sk.get("hits", 1))))))
		return " | ".join(parts)
	if bool(sk.get("selfOnly", false)):
		parts.append(Loc.t("Buff"))
	else:
		parts.append(Loc.t("x%.2f dmg") % float(sk.get("damageMultiplier", 1.0)))
		parts.append("Break %d" % int(sk.get("breakDamage", 0)))
	if int(sk.get("hits", 1)) > 1:
		parts.append(Loc.t("%d hits") % int(sk.get("hits", 1)))
	if float(sk.get("hpCostPct", 0.0)) > 0.0:
		parts.append("-%d%% HP" % roundi(float(sk.get("hpCostPct", 0.0)) * 100.0))
	return " | ".join(parts)


func _on_unlock() -> void:
	if bool(_stm().call("unlock", hero_id, _sel)):
		_refresh()


func _on_equip() -> void:
	var sid: String = str(_stm().call("get_node_def", hero_id, _sel).get("skillId", ""))
	_stm().call("toggle_equip", hero_id, sid)
	_refresh()


func _on_close() -> void:
	closed.emit()
	queue_free()
