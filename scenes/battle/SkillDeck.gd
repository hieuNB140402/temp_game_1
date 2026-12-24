class_name SkillDeck
extends RefCounted
## The skill area of the battle screen (the owner's mock-up, 2026-12-21): the basic attack across the width with its ember
## edge, the other skills two by two (its picture with the icons of its effects, name, a cost chip with the energy icon), a rule and SKIP TURN at the bottom right.
## Tap casts; holding a skill for HOLD_SEC shows its details instead (the card closes on release and that press casts nothing).

const HOLD_SEC: float = 0.35
const ROW_H: float = 104.0     # a skill row at 1920 high; shorter screens shrink it (fit), never under ROW_MIN
const BASIC_H: float = 96.0
const ROW_MIN: float = 96.0
const V_GAP: float = 20.0
const FOOTER_H: float = 130.0  # the rule and SKIP TURN under the skills


static func rebuild(decision_box: VBoxContainer, box: VBoxContainer, dm: Node, hero_data: Dictionary, fsm: BattleFSM, on_pick: Callable, on_skip: Callable) -> Dictionary:
	_footer(decision_box, on_skip)
	for child: Node in box.get_children():
		box.remove_child(child)   # now, so the new grid takes the name "Grid"
		child.queue_free()
	box.add_theme_constant_override("separation", int(V_GAP))
	var grid := GridContainer.new()
	grid.name = "Grid"
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 20)
	grid.add_theme_constant_override("v_separation", int(V_GAP))
	var ids: Array[String] = [str(hero_data.get("basicAttackId", ""))]
	for sid: Variant in hero_data.get("skillIds", []):
		ids.append(str(sid))
	var btn_map: Dictionary = {}
	var hero_id: String = str(hero_data.get("id", ""))
	for sid: String in ids:
		var sk: Dictionary = SkillLevels.of(hero_id, sid)   # at its level
		if sk.is_empty():
			continue
		var cost: int = int(sk.get("apCost", 0))
		var basic: bool = sid == ids[0]
		var btn: Button = _skill_button(sk, cost, basic)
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
					SkillDetail.show_for(btn, sk, int(btn.get_meta(&"ap_cost", cost)), fsm, SkillInfo.tree_desc(hero_id, sid, btn.get_tree()))))   # real time: a slow-motion beat must not stretch the hold
		btn.button_up.connect(func() -> void:
			btn.set_meta(&"held", false)
			_hold_strip(btn, false)
			SkillDetail.hide_from(btn))
		if str(sk.get("type", "")) != "BASIC":
			UiLive.shine(btn, randf_range(0.0, 3.0))
		if basic:
			box.add_child(btn)
		else:
			grid.add_child(btn)
		btn_map[sid] = {"btn": btn, "cost": cost, "skill": sk}
	box.add_child(grid)
	fit(decision_box, float(decision_box.get_meta(&"deck_h", 0.0)))
	return btn_map


## Row heights for the room the skill area has (`avail`, the decision box's height): the 1920-high sizes when they fit,
## shorter rows on a short screen.
static func fit(decision_box: VBoxContainer, avail: float) -> void:
	decision_box.set_meta(&"deck_h", avail)
	var box: VBoxContainer = decision_box.get_node_or_null("SkillButtons") as VBoxContainer
	if box == null or avail <= 0.0:
		return
	var grid: GridContainer = box.get_node_or_null("Grid") as GridContainer
	var rows: int = ceili(float(grid.get_child_count()) / 2.0) if grid != null else 0
	var room: float = avail - FOOTER_H - float(rows) * V_GAP
	var k: float = clampf(room / (BASIC_H + float(rows) * ROW_H), ROW_MIN / ROW_H, 1.0)
	for c: Node in box.get_children():
		if c is Button: (c as Button).custom_minimum_size.y = roundf(BASIC_H * k)
	if grid != null:
		for c: Node in grid.get_children():
			(c as Control).custom_minimum_size.y = roundf(ROW_H * k)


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
		if cost != int(entry["cost"]) or ok != was: _set_cost(btn, entry["skill"] as Dictionary, cost, ok)   # styling the number again costs 1 ms a button on the phone
		entry["cost"] = cost


## Under the skills: a rule and SKIP TURN at the bottom right (the "SELECT TECHNIQUE" title is hidden in this layout).
static func _footer(decision_box: VBoxContainer, on_skip: Callable) -> void:
	var title: Label = decision_box.get_node_or_null("Title") as Label
	if title != null:
		title.visible = false
	if decision_box.get_node_or_null("DeckFooter") != null:
		return
	var foot := VBoxContainer.new()
	foot.name = "DeckFooter"
	foot.add_theme_constant_override("separation", 16)
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	decision_box.add_child(foot)
	foot.add_child(HudChrome.Rule.new())
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_END
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.add_child(line)
	var skip := Button.new()
	skip.name = "SkipTurnBtn"
	skip.custom_minimum_size = Vector2(300.0, 96.0)
	skip.focus_mode = Control.FOCUS_NONE
	HudChrome.states(skip, "btn")
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 12)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	skip.add_child(hb)
	var glass: TextureRect = UiKit.icon_rect("hourglass", 44)
	glass.pivot_offset = Vector2(22.0, 22.0)
	glass.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(glass)
	var tw: Tween = glass.create_tween().set_loops()   # the sand turns over now and then
	tw.tween_interval(2.6)
	tw.tween_property(glass, "rotation", PI, 0.45).as_relative().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT)
	var l := Label.new()
	l.text = "Skip Turn"
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, "body", UiTokens.TEXT)
	l.add_theme_font_override("font", UiTokens.bold_font())
	hb.add_child(l)
	skip.tooltip_text = "Pass the turn to the enemy (no AP)"
	skip.pressed.connect(on_skip)
	line.add_child(skip)


static func _skill_button(sk: Dictionary, cost: int, basic: bool) -> Button:
	var btn := Button.new()
	btn.custom_minimum_size = Vector2(0.0, BASIC_H if basic else ROW_H)
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	btn.focus_mode = Control.FOCUS_NONE
	btn.tooltip_text = str(sk.get("name", ""))
	HudChrome.states(btn, "primary" if basic else "btn")
	var hb := HBoxContainer.new()
	hb.name = "Row"
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 8.0
	hb.offset_right = -20.0
	hb.add_theme_constant_override("separation", 14)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(hb)
	hb.add_child(_tile(sk, 84.0 if basic else 92.0))
	var name_lbl := Label.new()
	name_lbl.name = "Name"
	name_lbl.text = str(sk.get("name", ""))
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name_lbl.max_lines_visible = 2
	name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(name_lbl, "body", UiTokens.TEXT)
	name_lbl.add_theme_font_override("font", UiTokens.bold_font())
	name_lbl.add_theme_font_size_override("font_size", 31 if basic else 29)
	name_lbl.add_theme_constant_override("line_spacing", -4)
	hb.add_child(name_lbl)
	var chip := PanelContainer.new()
	chip.name = "Cost"
	chip.add_theme_stylebox_override("panel", HudChrome.make("chip"))
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	chip.custom_minimum_size = Vector2(0.0, 56.0)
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
	hb.add_child(chip)
	_set_cost(btn, sk, cost, true)
	return btn


static func _set_cost(btn: Button, sk: Dictionary, cost: int, affordable: bool) -> void:
	btn.set_meta(&"ap_cost", cost)
	var cl: Label = btn.get_node_or_null("Row/Cost/Box/Val") as Label
	if cl == null:
		return
	var gain: bool = cost == 0 and int(sk.get("apGain", 0)) > 0
	cl.text = SkillInfo.cost_text(sk, cost).trim_suffix(" AP")   # the icon beside it says AP
	UiTokens.style(cl, "number", UiTokens.TEXT if gain or affordable else UiTokens.BLOOD_LIGHT)
	cl.add_theme_font_size_override("font_size", 40)
	(btn.get_node("Row/Cost/Box/Gem") as EnergyIcon).dear = not affordable and not gain


## The skill's own picture (captured from the fight) in a thin frame, with up to two icons of what it brings in its lower corner.
static func _tile(sk: Dictionary, h: float) -> Control:
	var box := Control.new()
	box.name = "Tile"
	box.custom_minimum_size = Vector2(roundf(h * 1.32), h)
	box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.clip_contents = true
	var back := ColorRect.new()
	back.color = UiTokens.INK
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(back)
	var tex: Texture2D = SkillTreeArt.picture(str(sk.get("id", "")), true)
	if tex != null:
		var t: TextureRect = SkillTreeArt.picture_rect(tex)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 3)
		box.add_child(t)
	var x: float = 3.0
	for kind: String in SkillFacts.badges(sk):
		var plate := ColorRect.new()   # the pictures are busy: each icon sits on ink
		plate.color = Color("17131aee")
		plate.position = Vector2(x, h - 39.0); plate.size = Vector2(36.0, 37.0)
		plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(plate)
		var ic: TextureRect = SkillDetail._icon(kind, 32.0)
		ic.position = Vector2(x + 2.0, h - 37.0)
		ic.size = Vector2(32.0, 32.0)
		box.add_child(ic)
		x += 38.0
	return box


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

