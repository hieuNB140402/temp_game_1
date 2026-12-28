class_name SkillDeck
extends RefCounted
## The skill area of the battle screen (the owner's pick of 2026-12-25, a hand of cards): SKIP TURN in the corner beside the AP row, the skills as
## picture cards, at most three in a row, and the basic attack as a wide bar under them; while the enemy is staggered it stands back in plain stone and gives two thirds of its row to EXECUTE
## (CombatMechHud lays its button on "ExecSlot"). Tap casts; holding a skill for HOLD_SEC shows its details instead (the card closes on release and that
## press casts nothing). The faces are SkillPlate's.

const HOLD_SEC: float = 0.35
const SKIP_W: float = 250.0
const SKIP_ROOM: float = SKIP_W - 100.0   # for the words of SKIP TURN: inside its frame, beside the hourglass
const HEAD_H: float = 96.0     # SKIP TURN, level with the AP row
const GAP: float = 12.0
const COLS: int = 3
const ROW_MIN: float = 118.0
const ROW_MAX: float = 540.0   # one row on a long phone: the picture square, the name under it
const BASIC_MIN: float = 96.0
const BASIC_MAX: float = 190.0
const BASIC_PART: float = 0.2  # of the room the cards and the basic attack share


static func rebuild(decision_box: VBoxContainer, box: VBoxContainer, dm: Node, hero_data: Dictionary, fsm: BattleFSM, on_pick: Callable, on_skip: Callable) -> Dictionary:
	_head(decision_box, on_skip)
	for child: Node in box.get_children():
		box.remove_child(child)   # now, so the new grid takes the name "Grid"
		child.queue_free()
	box.add_theme_constant_override("separation", int(GAP))
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	var grid := VBoxContainer.new()
	grid.name = "Grid"
	grid.add_theme_constant_override("separation", int(GAP))
	var foot := HBoxContainer.new()
	foot.name = "BasicRow"
	foot.add_theme_constant_override("separation", int(GAP))
	box.add_child(grid); box.add_child(foot)
	var cards: Array[Button] = []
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
		var btn: Button = SkillPlate.bar(sk) if basic else SkillPlate.card(sk)
		_set_cost(btn, sk, cost, true)
		btn.pressed.connect(func() -> void:
			if bool(btn.get_meta(&"long", false)):
				btn.set_meta(&"long", false)   # the hold showed the details: this release casts nothing
				return
			if not bool(btn.get_meta(&"affordable", true)):
				UiMotion.pulse(btn.get_node("Row/Cost") as Control, 0.25)   # not enough AP: the cost chip pulses
				return
			on_pick.call(sid))
		btn.button_down.connect(func() -> void:
			for other: Dictionary in btn_map.values(): (other["btn"] as Button).set_meta(&"held", false)   # only the last finger down holds
			SkillDetail.hide_others(btn)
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
			foot.add_child(btn)
		else:
			cards.append(btn)
		btn_map[sid] = {"btn": btn, "cost": cost, "skill": sk}
	var per: int = 2 if cards.size() == 4 else COLS
	for i: int in range(0, cards.size(), per):
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", int(GAP))
		line.size_flags_vertical = Control.SIZE_EXPAND_FILL
		grid.add_child(line)
		for b: Button in cards.slice(i, i + per): line.add_child(b)
	var slot := Control.new()   # EXECUTE's place, taken only while the enemy is staggered
	slot.name = "ExecSlot"
	slot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slot.size_flags_stretch_ratio = 2.0
	slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slot.visible = false
	foot.add_child(slot)
	fit(decision_box, float(decision_box.get_meta(&"deck_h", 0.0)))
	return btn_map


## Row heights for the room the skill area has (`avail`, the decision box's height): the cards take what the basic attack leaves.
static func fit(decision_box: VBoxContainer, avail: float) -> void:
	decision_box.set_meta(&"deck_h", avail)
	var grid: VBoxContainer = decision_box.get_node_or_null("SkillButtons/Grid") as VBoxContainer
	if grid == null or avail <= 0.0:
		return
	var rows: int = grid.get_child_count()
	var room: float = avail - HEAD_H - GAP * float(rows + 1)
	var basic_h: float = clampf(room * BASIC_PART, BASIC_MIN, BASIC_MAX)
	var row_h: float = clampf((room - basic_h) / float(maxi(1, rows)), ROW_MIN, ROW_MAX)
	(decision_box.get_node("SkillButtons/BasicRow") as Control).custom_minimum_size.y = floorf(basic_h)
	for c: Node in grid.get_children():
		(c as Control).custom_minimum_size.y = floorf(row_h)


## While the ultimate is up the basic attack stands back in plain stone: one button burns, not two.
static func step_back(box: VBoxContainer, on: bool) -> void:
	var foot: Node = box.get_node_or_null("BasicRow")
	if foot == null or foot.get_child_count() < 2: return
	var btn: Button = foot.get_child(0) as Button
	if btn == null or bool(btn.get_meta(&"back", false)) == on: return
	btn.set_meta(&"back", on)
	HudChrome.states(btn, "btn" if on else "primary")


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


## The top line of the skill area: SKIP TURN at its right end, the AP row (HudLayout) at its left (the "SELECT TECHNIQUE" title is hidden).
static func _head(decision_box: VBoxContainer, on_skip: Callable) -> void:
	var title: Label = decision_box.get_node_or_null("Title") as Label
	if title != null:
		title.visible = false
	if decision_box.get_node_or_null("DeckHead") != null:
		return
	decision_box.add_theme_constant_override("separation", int(GAP))
	var line := HBoxContainer.new()
	line.name = "DeckHead"
	line.alignment = BoxContainer.ALIGNMENT_END
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	decision_box.add_child(line)
	decision_box.move_child(line, 0)
	var skip := Button.new()
	skip.name = "SkipTurnBtn"
	skip.custom_minimum_size = Vector2(SKIP_W, HEAD_H)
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
	l.name = "Words"
	l.text = "Skip Turn"
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, "body", UiTokens.TEXT)
	l.add_theme_font_override("font", UiTokens.bold_font())
	hb.add_child(l)
	UiKit.fit_font(l, SKIP_ROOM, l.get_theme_font_size("font_size"))
	skip.tooltip_text = "Pass the turn to the enemy (no AP)"
	skip.pressed.connect(on_skip)
	line.add_child(skip)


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

