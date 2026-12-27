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
			var r: String = str(tc.submit_defense_tap(action, hits[k], t, int(hits[k + 1]["impactTimeMs"]) if k + 1 < hits.size() else -1, int(hits[k - 1]["impactTimeMs"]) if k > 0 else -1)["result"])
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
	# the Kobold Mage's volley, 450 ms apart: one slip at any moment before a hit costs that hit only (either button, every hero's windows)
	for w: Array in [[140, 185], [125, 205], [130, 200]]:
		var bad: int = 0
		for gap: int in [400, 450, 480, 540, 700, 950]:
			for early: int in range(210, 601, 10):
				for act: String in ["PARRY", "DODGE"]:
					var c := TimingController.new(); c.begin_enemy_combo(int(w[0]), int(w[1]), 0)
					c.submit_defense_tap(act, {"impactTimeMs": 1500}, 1500 - early, 1500 + gap)
					if not str(c.submit_defense_tap(act, {"impactTimeMs": 1500 + gap}, 1500 + gap - 80, -1)["result"]) in ["PARRY", "PERFECT_PARRY", "DODGE", "PERFECT_DODGE"]: bad += 1
		ok(bad == 0, "one slip never costs the next hit, windows %s (%d bad)" % [w, bad])
	tc.begin_enemy_combo(140, 200, 0)
	tc.submit_defense_tap("PARRY", {"impactTimeMs": 1500}, 1200, 1950)
	ok(not str(tc.submit_defense_tap("DODGE", {"impactTimeMs": 1500}, 1660, 1950)["result"]).contains("PARRY") and tc.is_locked_out(1700), "the hit a slip gave away is not defended late")
	tc.begin_enemy_combo(140, 200, 0)
	tc.submit_defense_tap("PARRY", {"impactTimeMs": 1500}, 1490, 1950); tc.submit_defense_tap("PARRY", {"impactTimeMs": 1950}, 1600, 2450)
	ok(str(tc.submit_defense_tap("PARRY", {"impactTimeMs": 1950}, 1950, 2450)["result"]) == "PERFECT_PARRY", "a double tap after a good parry costs nothing")
	for hz: int in [30, 60, 90, 120, 144]:   # the hits are judged on the same clock as the clips, whatever the screen's rate
		var f := BattleFSM.new(); f.current_state = BattleFSM.State.PLAYER_DECISION
		for i: int in range(hz * 6): f._process(1.0 / float(hz))
		ok(absi(f._state_elapsed_ms - 6000) <= 2, "6 s of fight at %d Hz are 6 s (%d ms)" % [hz, f._state_elapsed_ms]); f.free()
	# a dodge is the easy answer: every hit of every enemy takes one, from earlier than a parry; a late press gains nothing, a fast combo keeps the plain window
	tc.begin_enemy_combo(140, 200, 0)
	for row: Array in [[320, "DODGE", -1], [330, "MISS_WINDOW", -1], [-60, "PERFECT_DODGE", -1], [-70, "MISS_WINDOW", -1], [280, "DODGE", 1000], [240, "DODGE", 1520], [250, "MISS_WINDOW", 1520], [200, "DODGE", 1660], [210, "MISS_WINDOW", 1660]]:
		tc.begin_enemy_combo(140, 200, 0)
		ok(str(tc.submit_defense_tap("DODGE", {"impactTimeMs": 2000}, 2000 - int(row[0]), -1, int(row[2]))["result"]) == str(row[1]), "a dodge so long before the blow, its answer, the impact before it: %s" % [row])
	for row: Array in [[220, "PARRY"], [230, "MISS_WINDOW"], [60, "PERFECT_PARRY"], [70, "PARRY"], [-60, "PERFECT_PARRY"], [-70, "MISS_WINDOW"]]:   # as wide as before, over as the blow counts
		tc.begin_enemy_combo(140, 200, 0)
		ok(str(tc.submit_defense_tap("PARRY", {"impactTimeMs": 2000}, 2000 - int(row[0]))["result"]) == str(row[1]), "a parry so long before the blow, its answer: %s" % [row])
	var from := Vector2(800, 700)   # what is thrown meets the edge of his body, not his middle
	for id: String in HeroEdge.EDGE:
		var who := UnitActor.new(); who.unit_id = id
		var end: Vector2 = HeroEdge.stop(who, from, Vector2(260, 765))
		ok(end.x > 300.0 and end.x < 360.0, "a throw stops at the edge of %s (%d)" % [id, roundi(end.x)]); who.free()
	var shut: Array[String] = []
	for e: Dictionary in (root.get_node("DataManager").get("_enemies") as Dictionary).values():
		for a: Dictionary in e.get("attacks", []):
			for h: Dictionary in a.get("hits", []): if not bool(h.get("canDodge", true)): shut.append(str(a["id"]))
	ok(shut.is_empty(), "every hit of every enemy can be dodged %s" % [shut])
	for every: int in [80, 100, 120, 150, 200, 250]:
		ok(_mash("PARRY", every, 200) == 0.0 and _mash("DODGE", every, 200) == 0.0, "mashing every %d ms never defends" % every)
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://rhythm_tmp.dat"; sm.reset_save()
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	await process_frame
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var fsm: BattleFSM = hud.fsm
	ok(fsm.current_state == BattleFSM.State.PLAYER_DECISION and not hud.decision_box.visible and hud._turn_plate.visible, "the plate covers the skills as the fight begins")
	ok(hud.parry_btn.action_mode == BaseButton.ACTION_MODE_BUTTON_PRESS and hud.dodge_btn.action_mode == BaseButton.ACTION_MODE_BUTTON_PRESS, "PARRY and DODGE count the touch, not the release")
	var early: bool = false
	var frames: int = 0
	while UnitEntrance.busy(hud) and frames < 3000:   # both come in first (UnitEntrance), and the second runs from there
		early = early or hud.decision_box.visible
		await process_frame
		frames += 1
	ok(not UnitEntrance.busy(hud) and not early, "no skills while the fighters come in")
	await create_timer(0.6).timeout
	ok(not hud.decision_box.visible, "nor 0.6 s after")
	await create_timer(0.65).timeout
	ok(hud.decision_box.visible and not hud._turn_plate.visible, "then the skills show")
	fsm.auto_process = false
	fsm.skip_turn()
	ok(not hud.decision_box.visible, "no skills on the enemy's turn")
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 4000: fsm.step_combat(16); g += 1
	ok(fsm.current_state == BattleFSM.State.PLAYER_DECISION and not hud.decision_box.visible and hud._turn_plate.visible, "the enemy done, the plate again")
	await create_timer(0.6).timeout
	ok(not hud.decision_box.visible, "still no skills at 0.6 s")
	await create_timer(TurnPlate.SECS - 0.3).timeout
	ok(hud.decision_box.visible, "the skills once the plate has gone")
	fsm.change_state(BattleFSM.State.PLAYER_ACTION); fsm.change_state(BattleFSM.State.PLAYER_DECISION)
	ok(hud.decision_box.visible, "an extra action has no plate")
	print("RHYTHM: ", "PASS" if fails == 0 else "FAILURES %d" % fails)
	quit(1 if fails > 0 else 0)
