extends "res://tests/test_fight_flow.gd"
## What the fight answers (2026-12-25): SKIP TURN always shows something, also when the staggered enemy has no turn; thorns name the gear they come from; a fight that is
## left takes its sounds with it, also those still waiting for their moment.
##   godot --headless --fixed-fps 60 --path . -s tests/test_fight_answers.gd        (prints ANSWERTEST pass=N fail=M)

const WARPLATE: String = "eq_warplate_s"


func _initialize() -> void: _go.call_deferred()


func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	await _skips()
	await _reach()
	await _fingers()
	await _thorns()
	for eid: String in ["enemy_malvok", "enemy_veyrath", "enemy_vaelor", "enemy_syzareth"]: await _leaves(eid)
	print("ANSWERTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _fresh(eid: String, gear: String = "") -> void:
	sm.set("data", sm.call("create_default_save"))
	var im: Node = root.get_node("InventoryManager")
	if not gear.is_empty(): im.call("equip_item", str((im.call("add_equipment_instance", gear, 1, false) as Dictionary)["instanceId"]))
	em.call("start_stage_expedition", 1, 1)
	await _battle(0)
	fsm.start_expedition_node("hero_aldric_veyr", {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": eid}, RunEffects.build([], {}, "NONE"), {})
	hud.sync_combat_actors()
	fsm.player_max_hp = 900000; fsm.player_hp = 900000; fsm.enemy_max_hp = 900000; fsm.enemy_hp = 900000
	ok(await _ready_to_act(), "%s: the first turn comes" % eid)


## A finger on the middle of `b`: what lies over it would swallow the tap, a signal sent by hand never shows that.
func _tap(b: Button) -> void:
	var at: Vector2 = root.get_final_transform() * b.get_global_rect().get_center()
	_touch(0, at, true); await _frames(3)
	_touch(0, at, false); await _frames(1)


## One finger at a time (UiTap): a skill held while another is tapped is the only one cast; a double tap on the pause leaves the pause open; both thumbs work on DODGE and PARRY.
func _fingers() -> void:
	await _fresh("enemy_gargoyle"); await _frames(30)
	fsm.player_ap = 9; hud._refresh_skill_buttons(9); await _frames(4)
	var two: Array = (hud._skill_btn_map.values() as Array).map(func(v: Dictionary) -> Button: return v["btn"] as Button)
	var hits: Array[int] = [0, 0]
	for i: int in 2: (two[i] as Button).pressed.connect(func() -> void: hits[i] += 1)
	var at: Array = [0, 1].map(func(i: int) -> Vector2: return root.get_final_transform() * (two[i] as Button).get_global_rect().get_center())
	_touch(0, at[0], true); await _frames(3); _touch(1, at[1], true); await _frames(3); _touch(1, at[1], false); await _frames(3)
	ok(hits == ([0, 0] as Array[int]), "a second finger casts nothing while one holds a skill")
	_touch(0, at[0], false); await _frames(3)
	ok(hits == ([1, 0] as Array[int]), "... and the held one is cast")
	await _fresh("enemy_gargoyle"); await _frames(30)
	await _tap(hud._pause.button); await _frames(4); await _tap(hud._pause.button); await _frames(30)
	ok(hud._pause._overlay.visible and paused, "a double tap on the pause leaves it open")
	hud._pause.close(); fsm.skip_turn()
	for g: int in range(600):
		if hud.parry_btn.is_visible_in_tree(): break
		await process_frame
	await _frames(4)
	var said: Array[String] = []
	hud.parry_btn.button_down.connect(func() -> void: said.append("P")); hud.dodge_btn.button_down.connect(func() -> void: said.append("D"))
	var p: Vector2 = root.get_final_transform() * hud.parry_btn.get_global_rect().get_center()
	var d: Vector2 = root.get_final_transform() * hud.dodge_btn.get_global_rect().get_center()
	_touch(0, d, true); await _frames(3); _touch(1, p, true); await _frames(3); _touch(1, p, false); _touch(0, d, false); await _frames(3)
	ok(said == (["D", "P"] as Array[String]), "both thumbs answer: DODGE held, PARRY pressed")


## Every button of the fight that can be seen gets a tap of its own middle, on four shapes of screen.
func _reach() -> void:
	for sz: Vector2i in [Vector2i(540, 960), Vector2i(540, 1080), Vector2i(540, 1260), Vector2i(800, 1000)]:
		root.size = sz
		await _fresh("enemy_gargoyle")
		await _frames(20)
		await _sweep("%s, his turn" % sz)
		fsm.enemy_break = fsm.enemy_max_break; fsm.mech.stagger(fsm); fsm.change_state(BattleFSM.State.PLAYER_DECISION)
		ok(await _ready_to_act(), "%s: he can act" % sz)
		await _frames(40)
		await _sweep("%s, EXECUTE up" % sz)
		fsm._stunned["enemy"] = false; fsm.skip_turn()
		for g: int in range(600):
			if hud.parry_btn.is_visible_in_tree(): break
			await process_frame
		await _frames(4)
		await _sweep("%s, the enemy's turn" % sz)
		hud._pause.open(); await _frames(20)
		await _sweep("%s, paused" % sz, hud._pause)
		hud._pause.close()
	root.size = Vector2i(540, 960)
	em.call("start_practice", PracticeCoach.node("enemy_gargoyle", ""))
	await _battle(0)
	for g: int in range(600):
		if hud.parry_btn.is_visible_in_tree(): break
		await process_frame
	await _frames(4)
	await _sweep("practice")


func _sweep(when: String, from: Node = null) -> void:
	var n: int = 0
	for b: Node in (from if from != null else hud as Node).find_children("*", "Button", true, false):
		var btn: Button = b as Button
		if not btn.is_visible_in_tree() or btn.disabled or btn.mouse_filter == Control.MOUSE_FILTER_IGNORE or btn.get_global_rect().size.x < 8.0: continue
		if from != null and btn.name == &"PauseBtn": continue   # under its own menu
		if from == null and hud._pause.is_ancestor_of(btn): continue
		n += 1
		var mv := InputEventMouseMotion.new()
		mv.position = root.get_final_transform() * btn.get_global_rect().get_center(); mv.global_position = mv.position
		root.push_input(mv); await process_frame
		var got: Control = root.gui_get_hovered_control()
		ok(got != null and (got == btn or btn.is_ancestor_of(got)), "%s: %s is covered by %s" % [when, btn.name, got.get_path().get_concatenated_names().right(70) if got != null else "nothing"])
	ok(n > 0, "%s: buttons to reach" % when)


func _tag() -> ActTag: return hud.floating_layer.get_node_or_null("ActTag") as ActTag


## The word of the first plate within `n` frames, "" when none.
func _plate(n: int) -> String:
	for i: int in range(n):
		if hud._turn_plate.visible and hud._turn_plate._plate.visible: return hud._turn_plate._word.text
		await process_frame
	return ""


func _skips() -> void:
	await _fresh("enemy_gargoyle")
	var btn: Button = hud.decision_box.find_child("SkipTurnBtn", true, false) as Button
	await _tap(btn)
	ok(_tag() != null, "skip: the hourglass is over the hero")
	ok(await _plate(20) == "ENEMY TURN", "skip: ENEMY TURN comes")
	ok(await _ready_to_act(), "skip: the next turn comes")
	ok(_tag() == null, "the tag is gone by then")
	fsm.enemy_break = fsm.enemy_max_break; fsm.mech.stagger(fsm)
	await _tap(btn)
	ok(_tag() != null, "skip before a staggered enemy: the hourglass")
	ok(not hud.decision_box.visible, "skip before a staggered enemy: the skills go")
	ok(await _plate(20) == "YOUR TURN", "skip before a staggered enemy: YOUR TURN")
	await _frames(20)
	ok(hud._turn_plate._word.text == "YOUR TURN", "no ENEMY TURN over it")
	ok(await _ready_to_act(), "and the skills come back")
	await _tap(btn)   # he gets up now
	ok(await _plate(20) == "ENEMY TURN", "skip again: he is up and it is his turn")
	await _ready_to_act()
	fsm.change_state(BattleFSM.State.ENEMY_TELEGRAPH)
	ok(not ActTag.skip(hud), "no skip outside the hero's turn")


func _thorns() -> void:
	for gear: String in ["", WARPLATE]:
		await _fresh("enemy_gargoyle", gear)
		fsm.skip_turn()
		var seen: bool = false
		for g: int in range(1500):
			await process_frame
			if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index < (fsm.active_attack["hits"] as Array).size() \
				and fsm._state_elapsed_ms >= int(((fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary)["impactTimeMs"]): hud._submit_defense("PARRY")
			if _tag() != null: seen = true; break
			if g > 60 and fsm.current_state == BattleFSM.State.PLAYER_DECISION: break
		ok(seen != gear.is_empty(), "a parry %s the thorns' tag" % ("without the armour shows no" if gear.is_empty() else "in the armour shows"))
		if seen: ok(_tag()._key == "DEMON_THORNS", "it names the passive")
		ok(not GearHud.SHEETS.has("DEMON_THORNS"), "and draws no red thorns")


func _leaves(eid: String) -> void:
	await _fresh(eid)
	fsm.skip_turn()
	for g: int in range(1500):
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: break
		await process_frame
	var am: Node = root.get_node("AudioManager")
	var was: Callable = am._enemy_sfx.play
	var heard: Array[String] = []
	am.play_key("sfx_hit_heavy", 0.4)   # a late layer of a skill
	hud._pause.open(); await _frames(3)
	hud._pause.close(); hud._pause.exit_confirmed.emit()
	am._enemy_sfx.play = func(k: String, _d: float = 0.0, _v: float = 0.0) -> void: heard.append(k)
	await _frames(30)
	var on: Array[String] = []
	for i: int in range(150):
		for p: Node in am.get_children():
			if p is AudioStreamPlayer and (p as AudioStreamPlayer).playing: on.append((p as AudioStreamPlayer).stream.resource_path.get_file())
		await process_frame
	ok(current_scene != null and current_scene.name == "MainHome", "%s: Home is open" % eid)
	ok(heard.is_empty(), "%s: no blow is heard at Home %s" % [eid, heard])
	ok(on.is_empty(), "%s: nothing of the fight plays on %s" % [eid, on.slice(0, 3)])
	ok((am._sfx_pool as Array).size() == int(am.SFX_POOL_SIZE) and (am._sfx_pool as Array).all(func(p: Node) -> bool: return is_instance_valid(p) and p.is_inside_tree()), "%s: the players are whole" % eid)
	am._enemy_sfx.play = was
