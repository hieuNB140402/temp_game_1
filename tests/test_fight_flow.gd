extends SceneTree
## Between the blows (2026-12-25): YOUR TURN waits until both fighters stand in their places; the card of a held skill goes when another skill is pressed or the skills go away;
## a Second Wind turned down leaves the enemy as large as he was; a won stage leads straight on to the next one, and Home stands there. Needs --fixed-fps 60.

var fails: int = 0
var checks: int = 0
var hud: BattleHUD
var fsm: BattleFSM
var em: Node
var sm: Node


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL ", what)


func _frames(n: int) -> void:
	for i: int in range(n): await process_frame


func _touch(i: int, p: Vector2, on: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i; e.position = p; e.pressed = on
	Input.parse_input_event(e)


func _battle(node: int) -> void:
	if current_scene != null: current_scene.queue_free(); current_scene = null; await _frames(3)
	em.set("node_index", node); em.set("contract_prompted_for_node", node)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	await _frames(20)
	_take(sc)


func _take(sc: Node) -> void:
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm


func _ready_to_act() -> bool:
	for g: int in range(1200):
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and hud.decision_box.visible: return true
		await process_frame
	return false


func _turns() -> void:
	for eid: String in ["enemy_malvok", "enemy_gargoyle", "enemy_azkarn", "enemy_syzareth", "enemy_auremont", "enemy_skullbeak"]:
		fsm.start_expedition_node("hero_aldric_veyr", {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": eid}, RunEffects.build([], {}, "NONE"), {})
		hud.sync_combat_actors()
		ok(await _ready_to_act(), "%s: the first turn comes" % eid)
		for atk: Dictionary in (root.get_node("DataManager").call("get_enemy", eid) as Dictionary)["attacks"] as Array:
			if atk.has("reactTo"): continue
			for parried: bool in [false, true]:
				fsm.player_max_hp = 9000000; fsm.player_hp = 9000000; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000; fsm.enemy_break = 0
				fsm.active_attack = atk.duplicate(true)
				fsm.skip_turn()
				var up: bool = false
				var seen: bool = false   # it may glide over a debuff that takes its share first (StageToll)
				for g: int in range(4000):
					await process_frame
					if fsm.is_player_turn and hud._turn_plate._plate.visible and hud._turn_plate.visible and fsm.current_state in [BattleFSM.State.TURN_START, BattleFSM.State.PLAYER_DECISION]: seen = true
					if parried and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index == (atk["hits"] as Array).size() - 1 \
						and fsm._state_elapsed_ms >= int(((fsm.active_attack["hits"] as Array)[-1] as Dictionary)["impactTimeMs"]): hud._submit_defense("PARRY")   # the last one only: no counter
					if fsm.current_state == BattleFSM.State.PLAYER_DECISION and seen: up = true; break
				ok(up, "%s: YOUR TURN comes" % atk["id"])
				var off: float = absf(hud.enemy_actor.position.x - hud.enemy_actor._home_pos.x)
				ok(off <= 3.0, "%s: YOUR TURN with the enemy %d px from his place" % [atk["id"], roundi(off)])
				ok(await _ready_to_act(), "%s: the skills come" % atk["id"])


func _card() -> bool:
	var c: Control = hud.get_node_or_null("SkillDetail") as Control
	return c != null and c.visible and c.modulate.a > 0.5


func _hold() -> void:
	fsm.player_ap = fsm.player_max_ap
	hud._refresh_skill_buttons(fsm.player_ap)
	var at: Array[Vector2] = []
	for v: Dictionary in hud._skill_btn_map.values(): at.append((v["btn"] as Button).get_global_rect().get_center())
	_touch(0, at[1], true); await _frames(50)
	ok(_card(), "holding a skill opens its card")
	_touch(1, at[2], true); await _frames(15)
	ok(_card() and hud.find_children("SkillDetail*", "", false, false).size() == 1, "a second finger on another skill changes nothing: one card, the held one's (UiTap)")
	_touch(1, at[2], false); await _frames(15)
	ok(_card() and fsm.current_state == BattleFSM.State.PLAYER_DECISION, "... and casts nothing")
	_touch(0, at[1], false); await _frames(20)
	ok(fsm.current_state == BattleFSM.State.PLAYER_DECISION, "nothing is cast by letting go of a held skill")
	ok(not _card(), "all fingers up: no card")
	if fsm.current_state != BattleFSM.State.PLAYER_DECISION: ok(false, "a held skill was cast"); return
	_touch(0, at[1], true); await _frames(50)
	fsm.skip_turn(); await _frames(20)
	ok(not _card(), "the skills go away: so does the card")
	_touch(0, at[1], false); await _frames(5)
	ok(await _ready_to_act(), "the fight goes on")


## Leaving while the plate waits for the enemy: the wait ends with the fight.
func _leave() -> void:
	fsm.active_attack = (fsm.enemy_data["attacks"] as Array)[0] as Dictionary
	fsm.skip_turn()
	for g: int in range(2000):
		await process_frame
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and hud._turn_plate.visible: break
	var plate: TurnPlate = hud._turn_plate
	ok(plate.visible and not plate._plate.visible, "the plate waits for the enemy")
	var sc: Node = current_scene
	root.remove_child(sc)
	for i: int in range(4): await process_frame
	ok(not plate._plate.visible, "the fight left: no plate comes")
	sc.free(); current_scene = null
	em.call("start_stage_expedition", 1, 1)
	await _battle(0)
	await _ready_to_act()


func _fall() -> void:
	fsm.enemy_hp = maxi(1, fsm.enemy_hp); fsm.player_hp = 0
	fsm._enter_post_action_check()
	await _frames(90)
	var big: float = hud.enemy_actor.scale.x
	ok(big > 1.2, "the Second Wind: the enemy looms (%.2f)" % big)
	(hud.end_screen.find_child("GiveUpBtn", true, false) as Button).pressed.emit()
	var least: float = big
	for i: int in range(240):
		await process_frame
		least = minf(least, hud.enemy_actor.scale.x)
	ok(least > big - 0.01, "turned down: he stays as large (down to %.2f)" % least)
	ok(hud.end_screen.is_visible_in_tree() and str(hud.end_screen.spec["title"]) == "DEFEAT", "DEFEAT is up")
	hud._on_retry_pressed(); await _frames(5)
	ok(is_equal_approx(hud.enemy_actor.scale.x, 1.0), "tried again: his own size")


func _prog() -> Dictionary: return (sm.get("data") as Dictionary)["progression"] as Dictionary


func _win(ch: int, st: int, curse: Array = []) -> void:
	em.call("start_stage_expedition", ch, st, curse)
	await _battle((em.get("nodes") as Array).size() - 1)
	fsm.enemy_hp = 0; fsm._enter_post_action_check()
	if not SecondLife.next(fsm).is_empty(): await _king()
	await _frames(40)


## 5-5: Syzareth has fallen, the scene plays (KingReveal), the king stands there and falls in his turn (KingDawn), the ending of the campaign (Ending): only then the result.
func _king() -> void:
	ok(not hud.end_screen.is_visible_in_tree(), "Syzareth falls: no result yet")
	var g: int = 0
	while (str(fsm.enemy_data["id"]) != "enemy_auremont" or not hud.decision_box.visible) and g < 900: await process_frame; g += 1
	ok(g > 380 and g < 700, "the king comes out of him, then the hero has the turn (%d frames)" % g)
	ok(hud.enemy_actor.unit_id == "enemy_auremont" and hud.enemy_actor.visual_root.modulate.a == 1.0 and FxWarm._held == "enemy_auremont", "he is seen, and only his art is held")
	fsm.enemy_hp = 0; fsm._enter_post_action_check()
	await _frames(60)
	ok(not hud.end_screen.is_visible_in_tree(), "his end is a scene of its own")
	g = 0
	while not hud.end_screen.is_visible_in_tree() and not hud.has_node("Ending") and g < 900: await process_frame; g += 1
	if hud.has_node("Ending"):      # the first win of the campaign's last stage: its ending comes between (test_ending), skipped here
		ok(not hud.end_screen.is_visible_in_tree(), "the ending first, the result after it")
		var e: Ending = hud.get_node("Ending") as Ending
		while e.scene == null or e.scene.beat < 0: await process_frame
		e.scene.skip_pressed.emit(); await _frames(3)
		e.board.buttons[1].pressed.emit(); await _frames(60)
	ok(g < 700 and hud.end_screen.is_visible_in_tree(), "then the result (%d frames)" % (g + 60))


func _on() -> void:
	sm.call("reset_save")
	await _win(1, 1)
	var b: Button = hud.end_screen.find_child("NextStageBtn", true, false) as Button
	ok(b != null, "a won stage offers the next one")
	if b == null: return
	b.pressed.emit()
	for g: int in range(1500):
		await process_frame
		if current_scene != null and current_scene.name == "BattleScene" and not current_scene.find_children("*", "BattleHUD", true, false).is_empty() \
			and current_scene.find_children("*", "BattleHUD", true, false)[0] != hud and not bool(root.get_node("UiRouter").get("_busy")): break
	ok(_prog()["clearedStages"].has("1:1") and int(_prog()["highestStage"]) == 2, "1-1 is banked and 1-2 open")
	ok(int(em.get("stage")) == 2 and bool(em.get("active_run")) and int(em.get("node_index")) == 0, "stage 1-2 is being played")
	var huds: Array = current_scene.find_children("*", "BattleHUD", true, false) if current_scene != null else []
	ok(huds.size() == 1 and huds[0] != hud and int((huds[0] as BattleHUD).fsm.stage_data.get("stage", 0)) == 2, "in a new battle")
	await _win(1, 2)
	hud._on_victory_continue(); await _frames(30)
	ok(int(_prog()["selectedStage"]) == 3, "Home stands at 1-3 after 1-2 (at %s)" % _prog()["selectedStage"])
	_prog()["selectedStage"] = 1
	await _win(1, 1)
	hud._on_victory_continue(); await _frames(30)
	ok(int(_prog()["selectedStage"]) == 1 and int(_prog()["highestStage"]) == 3, "an old stage played again leaves Home where it was")
	await _win(1, 10)
	ok(RunEnd.next_of(hud) == Vector2i(2, 1), "after 1-10 comes 2-1")
	var won: int = ArchiveBook.wins("hero_aldric_veyr")
	await _win(5, 5)
	hud._on_victory_continue(); await _frames(30)
	ok(ArchiveBook.kills("enemy_syzareth") == 1 and ArchiveBook.kills("enemy_auremont") == 1 and ArchiveBook.wins("hero_aldric_veyr") == won + 1, "one fight, two fallen in the ARCHIVE, one win for the hero")
	await _win(5, 5)
	ok(hud.end_screen.find_child("NextStageBtn", true, false) == null and hud.end_screen.find_child("ContinueBtn", true, false) != null, "nothing after 5-5")


func _initialize() -> void:
	await process_frame
	sm = root.get_node("SaveManager"); sm.set("save_path", "user://flow_tmp.dat"); sm.call("reset_save")
	em = root.get_node("ExpeditionManager")
	root.size = Vector2i(1080, 2160)
	em.call("start_stage_expedition", 1, 1)
	await _battle(0)
	await _turns()
	await _hold()
	await _leave()
	await _fall()
	await _on()
	print("FLOWTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
