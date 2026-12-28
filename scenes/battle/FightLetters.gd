class_name FightLetters
extends Control
## Draws the letters a fight will need, unseen and a few a picture, while the fighters come in. A letter is cut from its font the first time it is drawn at a size:
## the turn plate's took 53 ms on the phone in the middle of the first turn, the basic attack's name beside EXECUTE 20 ms.

const BUDGET_US: int = 2500
const DIGITS: String = "0123456789/x+%"

var _todo: Array[Array] = []   # font, size, outline, letter


static func warm(hud: BattleHUD, plate_word: Label) -> void:
	if DisplayServer.get_name() == "headless": return
	var old: Node = hud.get_node_or_null("FightLetters")
	if old != null: old.name = "Gone"; old.queue_free()
	var l := FightLetters.new()
	l.name = "FightLetters"
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.self_modulate = Color(1.0, 1.0, 1.0, 0.0)
	var fsm: BattleFSM = hud.fsm
	var dm: Node = hud.get_tree().root.get_node("DataManager")
	l._line(plate_word, l.tr("YOUR TURN") + l.tr("ENEMY TURN"))
	var names: String = "!"
	for sid: Variant in [fsm.hero_data.get("basicAttackId", ""), fsm.hero_data.get("counterAttackId", ""), fsm.hero_data.get("executionId", "")] + (fsm.hero_data.get("skillIds", []) as Array):
		if not str(sid).is_empty(): names += Loc.up(str((dm.call("get_skill", str(sid)) as Dictionary).get("name", "")))
	l._line(hud.action_hint_lbl, names)
	var calls: String = l.tr("EXECUTION")
	for a: Variant in fsm.enemy_data.get("attacks", []): calls += Loc.t(str((a as Dictionary).get("name", "")))
	l._line(hud.state_banner, calls)
	for n: Label in [hud.hero_hp_lbl, hud.enemy_hp_lbl, hud.ap_lbl] as Array[Label]: l._line(n, DIGITS)
	var basic: Label = hud.skill_buttons_box.get_node_or_null("BasicRow").get_child(0).get_node_or_null("Row/Name") as Label
	if basic != null:
		for px: int in [SkillPlate.ALONE] + SkillPlate.BESIDE: l._line(basic, l.tr(basic.text), px)   # its width may still come, and EXECUTE stands beside it later
	for n: Node in hud.skill_buttons_box.find_children("Name", "Label", true, false):
		if n != basic: l._line(n as Label, l.tr((n as Label).text))
	hud.add_child(l)


func _line(from: Label, txt: String, px: int = 0) -> void:
	var seen: Dictionary = {}
	for i: int in txt.length():
		var c: String = txt[i]
		if c == " " or seen.has(c): continue
		seen[c] = true
		_todo.append([from.get_theme_font("font"), px if px > 0 else from.get_theme_font_size("font_size"), from.get_theme_constant("outline_size"), c])


func _process(_delta: float) -> void:
	if _todo.is_empty(): queue_free()
	else: queue_redraw()


func _draw() -> void:
	var t0: int = Time.get_ticks_usec()
	while not _todo.is_empty() and Time.get_ticks_usec() - t0 < BUDGET_US:
		var e: Array = _todo.pop_front()
		if int(e[2]) > 0: draw_string_outline(e[0] as Font, Vector2(0.0, 100.0), str(e[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, int(e[1]), int(e[2]))
		draw_string(e[0] as Font, Vector2(0.0, 100.0), str(e[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, int(e[1]))
