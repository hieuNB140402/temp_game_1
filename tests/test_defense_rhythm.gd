extends SceneTree
## The defence rhythm (TimingController.RECOVERY_MS) and the breather between turns (TurnPlate): a missed press costs a recovery, mashing never defends,
## one early slip still lets the next hit be parried, and the skills stay off the screen for a second after the enemy's turn.

var fails: int = 0

func ok(cond: bool, what: String) -> void:
	print(("ok   " if cond else "FAIL ") + what)
	if not cond: fails += 1

func _mash(action: String, every: int, n: int) -> float:
	var good: int = 0
	var all: int = 0
	for i: int in range(n):
		var tc := TimingController.new(); tc.begin_enemy_combo(140, 205, 0)
		var hits: Array = [{"impactTimeMs": 1100}, {"impactTimeMs": 1580}, {"impactTimeMs": 2500}]
		var t: int = randi() % every
		var k: int = 0
		while k < hits.size():
			if t > int(hits[k]["impactTimeMs"]) + 205: k += 1; all += 1; continue
			var r: String = str(tc.submit_defense_tap(action, hits[k], t)["result"])
			if not r in ["MISS_WINDOW", "LOCKED_OUT"]: good += 1; k += 1; all += 1
			t += every
	return float(good) / float(all)

func _initialize() -> void:
	await process_frame
	var tc := TimingController.new(); tc.begin_enemy_combo(140, 200, 0)
	var hit: Dictionary = {"impactTimeMs": 1000}
	ok(str(tc.submit_defense_tap("PARRY", hit, 700)["result"]) == "MISS_WINDOW", "a press 300 ms early misses")
	ok(is_equal_approx(tc.recovery_left(700), 1.0) and tc.recovery_left(1300) == 0.0, "the recovery runs 600 ms")
	ok(str(tc.submit_defense_tap("PARRY", hit, 1000)["result"]) == "LOCKED_OUT", "no defence while recovering, even on the beat")
	ok(tc.recovery_left(1300) > 0.0, "a press while recovering starts it again")
	tc.begin_enemy_combo(140, 200, 0)
	tc.submit_defense_tap("PARRY", hit, 750)
	ok(str(tc.submit_defense_tap("PARRY", {"impactTimeMs": 1450}, 1450)["result"]) == "PERFECT_PARRY", "one slip, then the next hit can be parried")
	for every: int in [80, 100, 150, 250, 400, 550]:
		ok(_mash("PARRY", every, 200) == 0.0 and _mash("DODGE", every, 200) == 0.0, "mashing every %d ms never defends" % every)
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://rhythm_tmp.dat"; sm.reset_save()
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	await process_frame
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var fsm: BattleFSM = hud.fsm
	ok(fsm.current_state == BattleFSM.State.PLAYER_DECISION and not hud.decision_box.visible and hud._turn_plate.visible, "the plate covers the skills as the fight begins")
	ok(hud.parry_btn.action_mode == BaseButton.ACTION_MODE_BUTTON_PRESS and hud.dodge_btn.action_mode == BaseButton.ACTION_MODE_BUTTON_PRESS, "PARRY and DODGE count the touch, not the release")
	await create_timer(1.25).timeout
	ok(hud.decision_box.visible and not hud._turn_plate.visible, "then the skills show")
	fsm.auto_process = false
	fsm.skip_turn()
	ok(not hud.decision_box.visible, "no skills on the enemy's turn")
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 4000: fsm.step_combat(16); g += 1
	ok(fsm.current_state == BattleFSM.State.PLAYER_DECISION and not hud.decision_box.visible and hud._turn_plate.visible, "the enemy done, the plate again")
	await create_timer(0.6).timeout
	ok(not hud.decision_box.visible, "still no skills at 0.6 s")
	await create_timer(0.7).timeout
	ok(hud.decision_box.visible, "the skills after a second")
	fsm.change_state(BattleFSM.State.PLAYER_ACTION); fsm.change_state(BattleFSM.State.PLAYER_DECISION)
	ok(hud.decision_box.visible, "an extra action has no plate")
	print("RHYTHM: ", "PASS" if fails == 0 else "FAILURES %d" % fails)
	quit(1 if fails > 0 else 0)
