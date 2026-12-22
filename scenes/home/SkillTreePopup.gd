class_name SkillTreePopup
extends Control
## The skill screen of one hero (the owner's mock-up, 2026-12-22): the wallet and the title under a blood moon, who the hero is, the
## loadout, the tree of pictures, the skill on show and what can be done with it (UNLOCK, or EQUIP / UNEQUIP and LEVEL UP).
## Parts: SkillTreeHead (wallet, title, hero), SkillTreeArt (drawn scenery and frames), SkillCard (one skill), SkillTreeDetail (the lower panel).

signal closed

const SLOTS_H: float = 168.0
const BUTTONS_H: float = 136.0
const ROW_MIN: float = 290.0          # a row of the tree with its arrow: the tree scrolls when the rows need more height
const ROW_MAX: float = 330.0
const ARROW_H: float = 42.0

var hero_id: String = ""
var _sel: String = ""
var _calling: bool = false            # an empty slot was tapped: the skills that can go in it are lit
var _node_btns: Dictionary = {}
var _head: SkillTreeHead
var _loadout_lbl: Label
var _loadout_row: HBoxContainer
var _tree_scroll: StoneScroll
var _tree_area: Control
var _lines: Control
var _detail: SkillTreeDetail
var _unlock_btn: Button
var _equip_btn: Button
var _level_btn: Button
var _level_price: Label


func open_for(new_hero_id: String) -> void:
	hero_id = new_hero_id
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var nodes: Array = _tree().get("nodes", []) as Array
	if not nodes.is_empty(): _sel = str((nodes[0] as Dictionary)["id"])
	_build()
	_refresh()


func _stm() -> Node:
	return get_tree().root.get_node("SkillTreeManager")


func _dm() -> Node:
	return get_tree().root.get_node("DataManager")


func _sm() -> Node:
	return get_tree().root.get_node("SaveManager")


func _tree() -> Dictionary:
	return _stm().call("get_tree_def", hero_id) as Dictionary


func _build() -> void:
	var back := ColorRect.new()
	back.color = Color("0c090f")
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var sky := SkillTreeArt.NightSky.new()
	sky.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	sky.offset_bottom = SkillTreeHead.HEADER_H + 90.0
	add_child(sky)
	var frame := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	frame.pad = Vector4(18.0, 14.0, 18.0, 14.0)
	add_child(frame)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	frame.add_child(vb)
	_head = SkillTreeHead.new()
	_head.setup(_dm().call("get_hero", hero_id) as Dictionary)
	_head.back_pressed.connect(_on_close)
	vb.add_child(_head)
	vb.add_child(_slots())
	vb.add_child(_tree_panel())
	_detail = SkillTreeDetail.new()
	vb.add_child(_detail)
	vb.add_child(_buttons())


func _slots() -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", StoneFrame.make("band").pad(24.0, 10.0, 16.0))
	p.custom_minimum_size = Vector2(0.0, SLOTS_H)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	p.add_child(vb)
	var cap := HBoxContainer.new()
	vb.add_child(cap)
	cap.add_child(UiKit.currency_icon("hellEmber", 32))
	_loadout_lbl = Label.new()
	UiKit.style_label(_loadout_lbl, 23, UiTokens.TEXT, 4)
	cap.add_child(_loadout_lbl)
	_loadout_row = HBoxContainer.new()
	_loadout_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_loadout_row.add_theme_constant_override("separation", 12)
	vb.add_child(_loadout_row)
	return p


func _tree_panel() -> Control:
	var p := PanelContainer.new()
	var b: StoneFrame = StoneFrame.make("panel").pad(22.0, 20.0, 20.0)
	b.crest = true; b.clasps = true
	p.add_theme_stylebox_override("panel", b)
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_tree_scroll = StoneScroll.make()
	p.add_child(_tree_scroll)
	_tree_area = Control.new()
	_tree_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tree_area.mouse_filter = Control.MOUSE_FILTER_PASS
	_tree_scroll.add_child(_tree_area)
	_lines = Control.new()
	_lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lines.draw.connect(_draw_lines)
	_tree_area.add_child(_lines)
	_tree_scroll.resized.connect(_place_nodes)
	return p


func _buttons() -> Control:
	var row := HBoxContainer.new()
	row.custom_minimum_size = Vector2(0.0, BUTTONS_H)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 0)
	_unlock_btn = SkillTreeArt.big_button(row, _on_unlock, "primary", 620.0)
	_equip_btn = SkillTreeArt.big_button(row, _on_equip, "primary", 500.0)
	_level_btn = SkillTreeArt.big_button(row, _on_level_up, "reward", 500.0)
	_level_price = Label.new()
	_level_price.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_level_price.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_level_price.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_level_price.offset_top = -46.0; _level_price.offset_bottom = -8.0
	UiKit.style_label(_level_price, 24, SkillTreeArt.GOLD[0], 5)
	_level_btn.add_child(_level_price)
	return row


func _refresh() -> void:
	_head.set_wallet(_sm().call("get_currencies") as Dictionary)
	var most: int = int(_stm().call("get_max_loadout", hero_id))
	var loadout: Array = _stm().call("get_loadout", hero_id)
	if loadout.size() >= most: _calling = false
	_loadout_lbl.text = Loc.t("LOADOUT %d / %d  (tap a slot to unequip)") % [loadout.size(), most]
	for c: Node in _loadout_row.get_children(): c.queue_free()
	for i: int in range(most): _loadout_row.add_child(_slot(str(loadout[i]) if i < loadout.size() else ""))
	_place_nodes()
	_show_picked()


func _slot(sid: String) -> Button:
	var b := Button.new()
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_NONE
	ButtonKit.card(b, "a loadout slot: a tap takes the skill out, an empty one lights the skills that fit")
	var kind: String = "slot" if sid.is_empty() else "card_on"
	if sid.is_empty() and _calling: kind = "card_call"
	for s: String in ["normal", "hover", "pressed", "focus"]: b.add_theme_stylebox_override(s, StyleBoxEmpty.new() if s == "focus" else StoneFrame.make(kind))
	if sid.is_empty():
		b.text = "+"
		b.add_theme_font_size_override("font_size", 40)
		b.add_theme_color_override("font_color", Color("c98a80"))
		b.pressed.connect(func() -> void: _calling = not _calling; _refresh(); _show_lit())
		return b
	var tex: Texture2D = SkillTreeArt.picture(sid, true)
	if tex != null:
		var t: TextureRect = SkillTreeArt.picture_rect(tex)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
		b.add_child(t)
		b.add_child(SkillTreeArt.over(kind))
	var lv := Label.new()
	lv.text = Loc.t("Lv.%d") % int(_stm().call("get_level", hero_id, sid))
	lv.position = Vector2(18.0, 11.0)
	lv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(lv, 20, UiTokens.TEXT, 5)
	b.add_child(lv)
	b.pressed.connect(func() -> void: _stm().call("toggle_equip", hero_id, sid); _refresh())
	return b


## Lays the skills out: one column a branch; the rows share the height there is, and scroll when it is too little.
func _place_nodes() -> void:
	if _tree_scroll.size.x < 50.0: return
	for b: Variant in _node_btns.values(): (b as Node).queue_free()
	_node_btns.clear()
	var nodes: Array = _tree().get("nodes", []) as Array
	var cols: int = 0
	var rows: int = 0
	for n: Dictionary in nodes:
		cols = maxi(cols, int((n["pos"] as Array)[0]) + 1); rows = maxi(rows, int((n["pos"] as Array)[1]) + 1)
	var room: Vector2 = _tree_scroll.size - Vector2(StoneScroll.BAR_W, 0.0)   # the bar has its own strip
	var step := Vector2(room.x / float(cols), clampf((room.y + ARROW_H - 24.0) / float(rows), ROW_MIN, ROW_MAX))
	var card := Vector2(minf(270.0, step.x - 18.0), step.y - ARROW_H)
	var tall: float = step.y * float(rows) - ARROW_H + 24.0
	_tree_area.custom_minimum_size = Vector2(0.0, tall)
	var top: float = maxf(12.0, (room.y - tall) * 0.5 + 12.0)
	for n: Dictionary in nodes:
		var nid: String = str(n["id"])
		var pos: Array = n["pos"]
		var c: SkillCard = SkillCard.make(_card_state(n), card)
		c.position = Vector2((float(pos[0]) + 0.5) * step.x - card.x * 0.5, top + float(pos[1]) * step.y).round()
		c.pressed.connect(_on_pick.bind(nid))
		_tree_area.add_child(c)
		_node_btns[nid] = c
	_lines.size = Vector2(room.x, maxf(tall, room.y))
	_lines.queue_redraw()


## Brings the first lit skill (one that can go in the tapped slot) into view.
func _show_lit() -> void:
	for n: Dictionary in _tree().get("nodes", []):
		if bool(_card_state(n)["call"]):
			_tree_scroll.ensure_control_visible(_node_btns[str(n["id"])] as Control)
			return


func _card_state(n: Dictionary) -> Dictionary:
	var sid: String = str(n["skillId"])
	var level: int = int(_stm().call("get_level", hero_id, sid))
	var on: bool = level > 0 and bool(_stm().call("is_equipped", hero_id, sid))
	return {"skill": sid, "name": str((_dm().call("get_skill", sid) as Dictionary).get("name", sid)), "level": level, "equipped": on, "picked": str(n["id"]) == _sel,
		"ready": level == 0 and bool((_stm().call("can_unlock", hero_id, str(n["id"])) as Dictionary)["ok"]), "call": _calling and level > 0 and not on, "tint": SkillTreeArt.branch_color(_tree(), str(n["branch"]))}


func _draw_lines() -> void:
	var tb := TriBatch.new()
	for n: Dictionary in _tree().get("nodes", []):
		for req: Variant in n.get("requires", []):
			if not (_node_btns.has(str(req)) and _node_btns.has(str(n["id"]))): continue
			var a: Control = _node_btns[str(req)]
			var b: Control = _node_btns[str(n["id"])]
			SkillTreeArt.arrow(tb, a.position + Vector2(a.size.x * 0.5, a.size.y + 1.0), b.position + Vector2(b.size.x * 0.5, -1.0), bool(_stm().call("is_unlocked", hero_id, str(req))))
	tb.flush(_lines.get_canvas_item())


## The lower panel and the buttons for the skill on show.
func _show_picked() -> void:
	var n: Dictionary = _stm().call("get_node_def", hero_id, _sel)
	var sid: String = str(n.get("skillId", ""))
	var sk: Dictionary = _dm().call("get_skill", sid)
	var level: int = int(_stm().call("get_level", hero_id, sid))
	var on: bool = level > 0 and bool(_stm().call("is_equipped", hero_id, sid))
	var can: Dictionary = _stm().call("can_unlock", hero_id, _sel) as Dictionary
	var gold: int = int(_sm().call("get_currency", "gold"))
	var blocked: bool = (n.get("requires", []) as Array).any(func(r: Variant) -> bool: return not bool(_stm().call("is_unlocked", hero_id, str(r))))
	_detail.show_skill({"skill": sid, "sk": SkillLevels.at(sk, level), "next": SkillLevels.at(sk, level + 1) if level > 0 and level < int(_stm().call("max_level")) else {}, "name": str(sk.get("name", sid)), "desc": str(n.get("desc", "")), "level": level, "equipped": on, "can": can, "blocked": blocked,
		"cost": n.get("cost", {}), "gold": gold, "ember": int(_sm().call("get_currency", "hellEmber")),
		"mechanic": (_dm().call("get_hero", hero_id) as Dictionary).get("mechanicConfig", {})})
	(_unlock_btn.get_parent() as Control).visible = level == 0
	(_equip_btn.get_parent() as Control).visible = level > 0
	(_level_btn.get_parent() as Control).visible = level > 0
	if level == 0:
		_unlock_btn.text = "UNLOCK"
		_unlock_btn.disabled = not bool(can["ok"])
		return
	var full: bool = (_stm().call("get_loadout", hero_id) as Array).size() >= int(_stm().call("get_max_loadout", hero_id))
	_equip_btn.text = "UNEQUIP" if on else ("LOADOUT FULL" if full else "EQUIP")
	_equip_btn.disabled = not on and full
	ButtonKit.style(_equip_btn, "secondary" if on or full else "primary")   # EQUIP is the primary, UNEQUIP and LOADOUT FULL are not
	var price: int = int(_stm().call("level_cost", hero_id, sid))
	_level_btn.text = Loc.t("LEVEL UP") + char(10) + " " if price > 0 else Loc.t("MAX LEVEL")
	_level_btn.disabled = price <= 0 or gold < price
	_level_price.visible = price > 0
	_level_price.text = Loc.t("%s Gold") % UiKit.fmt_int(price)
	_level_price.add_theme_color_override("font_color", SkillTreeArt.GOLD[0] if gold >= price else SkillTreeDetail.SHORT)


func _on_pick(node_id: String) -> void:
	_sel = node_id
	var sid: String = str((_stm().call("get_node_def", hero_id, node_id) as Dictionary).get("skillId", ""))
	if _calling and int(_stm().call("get_level", hero_id, sid)) > 0 and not bool(_stm().call("is_equipped", hero_id, sid)):
		_calling = false
		_stm().call("toggle_equip", hero_id, sid)   # it goes into the slot that was tapped
	_refresh()


func _picked_skill() -> String:
	return str((_stm().call("get_node_def", hero_id, _sel) as Dictionary).get("skillId", ""))


func _on_unlock() -> void:
	if bool(_stm().call("unlock", hero_id, _sel)): _refresh()


func _on_equip() -> void:
	_stm().call("toggle_equip", hero_id, _picked_skill())
	_refresh()


func _on_level_up() -> void:
	if bool(_stm().call("level_up", hero_id, _picked_skill())): _refresh()


func _on_close() -> void:
	closed.emit()
	queue_free()
