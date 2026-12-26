extends "res://tests/test_fight_flow.gd"
## The tutorial, played by finger. The teaching fight (TutorialCoach): every lesson in order, only the lesson's button answers, the halts before the blows, a player who
## answers nothing cannot lose, skipping, and a replay with another hero late in the game.
##   godot --headless --fixed-fps 60 --path . -s tests/test_tutorial.gd        (prints TUTORIALTEST pass=N fail=M)

var coach: TutorialCoach
var ended: Array = []


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	await _learn(false)
	await _learn(true)
	await _skip()
	print("TUTORIALTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _tap_at(at: Vector2) -> void:
	_touch(0, root.get_final_transform() * at, true); await _frames(3)
	_touch(0, root.get_final_transform() * at, false); await _frames(1)


func _open(late: bool) -> void:
	sm.set("data", sm.call("create_default_save"))
	if late:
		var d: Dictionary = sm.get("data")
		d["roster"]["unlockedHeroes"].append("hero_althea_cineris"); d["roster"]["selectedHeroId"] = "hero_althea_cineris"
		var im: Node = root.get_node("InventoryManager")
		im.call("equip_item", str((im.call("add_equipment_instance", "eq_sword_sss", 30, false) as Dictionary)["instanceId"]))
	em.call("start_tutorial", TutorialCoach.node())
	await _battle(0)
	coach = hud.get_node("TutorialCoach") as TutorialCoach
	ended = []
	coach.finished.connect(func(skipped: bool) -> void: ended.append(skipped))
	ok(str(fsm.hero_data.get("id", "")) == "hero_aldric_veyr", "Aldric teaches (%s)" % fsm.hero_data.get("id"))
	ok(fsm.hero_data["skillIds"].size() == 3, "with three skills")


## `poor`: the player answers nothing in the lesson that runs at full speed until it halts for him.
func _learn(poor: bool) -> void:
	await _open(poor)
	var seen: Array[String] = []
	var stray: int = 0
	var breaks: Array = []
	for g: int in range(30000):
		await process_frame
		if not ended.is_empty(): break
		var s: Dictionary = coach.step()
		if fsm.player_hp <= 0: ok(false, "he fell"); return
		if s.is_empty(): continue
		var id: String = str(s["id"])
		if bool(s.get("alone", false)) and not coach.veil.visible:
			if poor: continue
			if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm._state_elapsed_ms >= int(((fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary)["impactTimeMs"]) - 40:
				ok(not coach.halted, "alone: no halt"); await _tap_at(hud.parry_btn.get_global_rect().get_center()); await _frames(12)
			continue
		if not coach.veil.visible: continue
		await _frames(6)
		if not seen.has(id):
			seen.append(id); breaks.append("%s %d/%d ap%d hp%d%%" % [id, fsm.enemy_break, fsm.enemy_max_break, fsm.player_ap, fsm.enemy_hp * 100 / fsm.enemy_max_hp])
			ok(coach.line.said() == str(s["text"]) or poor, "%s: its words are there (%s)" % [id, coach.line.said()])
			var before: int = fsm.current_state
			for b: Button in [hud.parry_btn, hud.dodge_btn] + hud._skill_btn_map.values().map(func(v: Dictionary) -> Button: return v["btn"]):   # every other button is dead
				if not b.is_visible_in_tree() or coach.veil.holes.any(func(r: Rect2) -> bool: return r.has_point(b.get_global_rect().get_center())): continue
				await _tap_at(b.get_global_rect().get_center()); stray += 1
			ok(fsm.current_state == before and coach.step() == s, "%s: another button changes nothing" % id)
		if coach.halted: ok(Engine.time_scale < 0.01, "%s: the fight stands still" % id)
		await _tap_at(coach.veil.holes[0].get_center())
		await _frames(10)
	print("  ", breaks)
	ok(seen.size() == (8 if poor else 7), "lessons seen: %s" % [seen])
	ok(stray > 6, "other buttons tried: %d" % stray)
	ok(ended == [false], "the fight ends by itself: %s" % [ended])
	ok(is_equal_approx(Engine.time_scale, 1.0), "the time runs again")
	ok(fsm == null or not is_instance_valid(fsm) or fsm.enemy_hp <= 0, "the Gargoyle fell")
	var d: Dictionary = sm.get("data")
	ok((d["archive"]["kills"] as Dictionary).is_empty() and (d["archive"]["stats"] as Dictionary).is_empty(), "nothing is counted")
	await _frames(30)


func _skip() -> void:
	await _open(false)
	for g: int in range(1200):
		if coach.veil.visible: break
		await process_frame
	await _frames(20)
	await _tap_at(coach.skip_btn.get_global_rect().get_center()); await _frames(10)
	ok(paused and hud._pause._confirm.visible, "SKIP asks first")
	await _tap_at((hud._pause._confirm.get_child(3) as Control).get_global_rect().get_center()); await _frames(6)
	ok(hud._pause._main.visible, "KEEP LEARNING goes back"); hud._pause.close()
	ok(coach.veil.visible and ended.is_empty(), "and the lesson waits")
	await _tap_at(coach.skip_btn.get_global_rect().get_center()); await _frames(10)
	await _tap_at((hud._pause._confirm.get_child(2) as Control).get_global_rect().get_center()); await _frames(10)
	ok(ended == [true] and not paused, "SKIP leaves: %s" % [ended])
