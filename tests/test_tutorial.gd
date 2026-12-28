extends "res://tests/test_fight_flow.gd"
## The tutorial, played by finger. The teaching fight (TutorialCoach): every lesson in order, only the lesson's button answers, the halts before the blows, a player who
## answers nothing cannot lose, skipping, and a replay with another hero late in the game.
##   godot --headless --fixed-fps 60 --path . -s tests/test_tutorial.gd        (prints TUTORIALTEST pass=N fail=M)

var coach: TutorialCoach
var ended: Array = []


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	await _early()
	await _heard()
	await _learn(false)
	await _learn(true)
	await _strong()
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


## The finger comes before the lesson does: nothing may happen, by touch or by key, and the lesson still stops and says its words.
func _early() -> void:
	for lesson: String in ["parry", "dodge"]:
		await _open(false)
		var name_lbl: Label = hud.enemy_break_bar.get_parent().find_child("BreakName", true, false) as Label
		ok(name_lbl != null and not name_lbl.text.is_empty(), "the Break bar has its name")
		var taps: int = 0
		for g: int in range(4000):
			await process_frame
			var id: String = str(coach.step()["id"])
			if coach.halted and id == lesson:
				await _tap_at((hud.parry_btn if lesson == "parry" else hud.dodge_btn).get_global_rect().get_center()); await _frames(4)
				ok(coach.halted and str(coach.step()["id"]) == lesson, "%s: nor does a press in the moment it stops" % lesson)
				break
			if id == lesson and not coach.veil.visible and hud.parry_btn.is_visible_in_tree() and g % 7 == 0:
				var b: Button = hud.parry_btn if lesson == "parry" else hud.dodge_btn
				await _tap_at(b.get_global_rect().get_center()); taps += 1
				var key := InputEventAction.new()
				key.action = "ui_right" if lesson == "parry" else "ui_left"; key.pressed = true
				Input.parse_input_event(key); await process_frame
				ok(fsm.timing._lockout_until_ms < 0 and coach._answered == -1 or coach.halted, "%s: too soon, nothing happens" % lesson)
			elif coach.veil.visible and id != lesson: await _frames(26); await _tap_at(coach.veil.holes[0].get_center()); await _frames(10)
		ok(taps > 3 and coach.halted and coach.line.said() == str(coach.step()["text"]), "%s: %d early taps, and the lesson still stops (%s)" % [lesson, taps, coach.line.said()])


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
		await _frames(26)
		if not seen.has(id):
			seen.append(id); breaks.append("%s %d/%d ap%d hp%d%%" % [id, fsm.enemy_break, fsm.enemy_max_break, fsm.player_ap, fsm.enemy_hp * 100 / fsm.enemy_max_hp])
			ok(coach.line.said() == str(s["text"]) or poor, "%s: its words are there (%s)" % [id, coach.line.said()])
			var before: int = fsm.current_state
			for b: Button in [hud.parry_btn, hud.dodge_btn] + hud._skill_btn_map.values().map(func(v: Dictionary) -> Button: return v["btn"]):   # every other button is dead
				if not b.is_visible_in_tree() or coach.veil.holes.any(func(r: Rect2) -> bool: return r.has_point(b.get_global_rect().get_center())): continue
				await _tap_at(b.get_global_rect().get_center()); stray += 1
			ok(fsm.current_state == before and coach.step() == s, "%s: another button changes nothing" % id)
			if s.has("tell"):
				await _frames(50); await _tap_at(coach.size * 0.5); await _frames(2)
				ok(str(coach.step()["id"]) == "break" and is_equal_approx(hud.enemy_break_bar.value, fsm.enemy_break), "bar: a tap anywhere goes on, the bar tells the truth again")
				continue
		if coach.halted: ok(Engine.time_scale < 0.01, "%s: the fight stands still" % id)
		await _tap_at(coach.veil.holes[0].get_center())
		await _frames(10)
		if id == "skill": ok(_heard_now("ad_ram_").size() > 0, "the skill is Aldric's in sound too, whoever is chosen")
		if id == "execute": ok(_heard_now("callout_aldric").size() == 1, "the ultimate has its voice, whoever is chosen")
	print("  ", breaks)
	ok(seen.size() == (9 if poor else 8), "lessons seen: %s" % [seen])
	ok(stray > 6, "other buttons tried: %d" % stray)
	ok(ended == [false], "the fight ends by itself: %s" % [ended])
	ok(is_equal_approx(Engine.time_scale, 1.0), "the time runs again")
	ok(fsm == null or not is_instance_valid(fsm) or fsm.enemy_hp <= 0, "the Gargoyle fell")
	var d: Dictionary = sm.get("data")
	ok((d["archive"]["kills"] as Dictionary).is_empty() and (d["archive"]["stats"] as Dictionary).is_empty(), "nothing is counted")
	await _frames(30)


## The players that hold a sound of this name now.
func _heard_now(what: String) -> Array:
	return (root.get_node("AudioManager").get("_sfx_pool") as Array).filter(func(p: AudioStreamPlayer) -> bool: return p.stream != null and (p.playing or p.stream_paused) and p.stream.resource_path.get_file().begins_with(what))


## The blow that halts halts with its sound, and is heard to its end once it is answered; the parry itself sounds at once.
func _heard() -> void:
	await _open(false)
	for g: int in range(6000):
		await process_frame
		if coach.halted: break
		if coach.veil.visible and coach.veil.is_read() and g % 12 == 0: await _tap_at(coach.veil.holes[0].get_center())
	ok(coach.halted, "the first blow halts")
	for p: AudioStreamPlayer in root.get_node("AudioManager").get("_sfx_pool"): if not p.stream_paused: p.stop()   # the test runs faster than the sounds: the old ones still ring
	var stab: Array = _heard_now("garg_stab")
	ok(stab.size() == 1 and (stab[0] as AudioStreamPlayer).stream_paused, "his thrust stands still in sound too")
	if stab.is_empty(): return
	OS.delay_msec(100)   # the audio thread, which runs in real time, still mixes the buffer it was in
	var at: float = (stab[0] as AudioStreamPlayer).get_playback_position()
	await _frames(120); OS.delay_msec(300)
	ok(is_equal_approx((stab[0] as AudioStreamPlayer).get_playback_position(), at), "... however long the player reads")
	await _tap_at(hud.parry_btn.get_global_rect().get_center()); await _frames(2)
	ok(_heard_now("al_parry").size() == 1 and not (_heard_now("al_parry")[0] as AudioStreamPlayer).stream_paused, "the parry is heard")
	ok(not (stab[0] as AudioStreamPlayer).stream_paused and (stab[0] as AudioStreamPlayer).pitch_scale > 0.9 and (stab[0] as AudioStreamPlayer).stream.resource_path.ends_with("garg_stab.wav"), "and the thrust goes on from where it was")
	var am: Node = root.get_node("AudioManager")
	ok(((am.get("pace") as SfxPace)._own as Dictionary).is_empty() and is_equal_approx((am.get("pace") as SfxPace).speed, 1.0), "nothing stays slow")


## A player who fills the bar long before its lesson: the ultimate still comes.
func _strong() -> void:
	await _open(false)
	var last: String = ""
	for g: int in range(20000):
		await process_frame
		if not ended.is_empty(): break
		var id: String = str(coach.step().get("id", ""))
		if id != last:
			last = id
			if id in ["skill", "alone"]: fsm.enemy_break = fsm.enemy_max_break * 95 / 100
			if id == "stagger": fsm.mech.break_immune = 2
		if id == "alone" and not coach.veil.visible:
			if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm._state_elapsed_ms >= int(((fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary)["impactTimeMs"]) - 40: await _tap_at(hud.parry_btn.get_global_rect().get_center()); await _frames(12)
			continue
		if not coach.veil.visible: continue
		await _frames(50)
		await _tap_at(coach.size * 0.5 if coach.step().has("tell") or coach.veil.holes.is_empty() else coach.veil.holes[0].get_center()); await _frames(8)
	ok(ended == [false], "a strong player ends the fight too (stopped at %s)" % last)


func _skip() -> void:
	await _open(false)
	for g: int in range(1200):
		if coach.veil.visible: break
		await process_frame
	await _frames(20)
	await _tap_at(coach.skip_btn.get_global_rect().get_center()); await _frames(24)
	ok(paused and hud._pause._confirm.visible, "SKIP asks first")
	await _tap_at((hud._pause._confirm.get_child(3) as Control).get_global_rect().get_center()); await _frames(6)
	ok(hud._pause._main.visible, "KEEP LEARNING goes back"); hud._pause.close(); await _frames(24)
	ok(coach.veil.visible and ended.is_empty(), "and the lesson waits")
	await _tap_at(coach.skip_btn.get_global_rect().get_center()); await _frames(24)
	await _tap_at((hud._pause._confirm.get_child(2) as Control).get_global_rect().get_center()); await _frames(24)
	ok(ended == [true] and not paused, "SKIP leaves: %s" % [ended])
