extends "res://tests/test_fight_flow.gd"
## The first fight with a rule of its own points at the scroll that tells it (RulesGuide), by finger: once, and never where there is no rule.
##   godot --headless --fixed-fps 60 --path . -s tests/test_rules_guide.gd        (prints RULESGUIDETEST pass=N fail=M)


func _initialize() -> void: _go.call_deferred()


func _tap_at(at: Vector2) -> void:
	_touch(0, root.get_final_transform() * at, true); await _frames(3)
	_touch(0, root.get_final_transform() * at, false); await _frames(3)


func _guide() -> RulesGuide: return hud.get_node_or_null("RulesGuide") as RulesGuide
func _seen() -> bool: return "RULES" in (sm.get("data")["tutorial"]["seen"] as Array)


func _save(step: String) -> void:
	var d: Dictionary = sm.call("create_default_save")
	d["tutorial"]["step"] = step
	sm.set("data", d)


func _stage(ch: int, st: int) -> void:
	em.call("start_stage_expedition", ch, st)
	await _battle(0)
	ok(await _ready_to_act(), "%d-%d: the first turn comes" % [ch, st])
	await _frames(12)


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.set("save_path", "user://rules_guide_test.dat")
	_save("DONE")
	await _stage(1, 1)
	ok(_guide() == null and not _seen(), "1-1 has no rule: no guide")
	await _stage(2, 1)
	var g: RulesGuide = _guide()
	ok(g != null and g.veil.visible and g.line.said() == RulesGuide.WORDS, "2-1: the guide points at the scroll")
	if g == null: _end(); return
	var btn: Rect2 = (hud._exp_overlay._rules_btn.get_node("Face") as Control).get_global_rect()
	ok(g.veil.holes.size() == 1 and g.veil.holes[0].encloses(btn), "the light is on it")
	ok(g.line.get_global_rect().end.y < btn.position.y and g.line.position.y > 0.0, "the words stand over it: %s" % g.line.get_global_rect())
	for v: Dictionary in hud._skill_btn_map.values(): await _tap_at((v["btn"] as Button).get_global_rect().get_center())
	await _tap_at((hud.find_child("SkipTurnBtn", true, false) as Control).get_global_rect().get_center())
	ok(fsm.current_state == BattleFSM.State.PLAYER_DECISION and _guide() != null and hud.get_node_or_null("RunSheet") == null, "nothing else answers")
	await _tap_at(hud._pause.button.get_global_rect().get_center()); await _frames(10)
	ok(paused and not _seen(), "but the pause does")
	hud._pause.close(); await _frames(20)
	await _tap_at(btn.get_center()); await _frames(6)
	var sheet: RunSheet = hud.get_node_or_null("RunSheet") as RunSheet
	ok(sheet != null and paused, "the rules open")
	ok(_seen() and _guide() == null, "and the guide is done")
	if sheet != null: sheet.close()
	await _frames(10)
	ok(not paused and fsm.submit_player_action(str(fsm.hero_data["basicAttackId"])), "the fight goes on")
	await _stage(3, 1)
	ok(_guide() == null, "never again")
	_save("GEAR")
	await _stage(2, 1)
	ok(_guide() == null, "not while the tutorial itself runs")
	_end()


func _end() -> void:
	paused = false
	print("RULESGUIDETEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
