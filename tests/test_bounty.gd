extends SceneTree
## Headless tests for Bounty Hunt (17.6): today's record and the day turn, today's three bounties (tiers, targets, traits, conditions
## drawn without clashes), strength and reward by the highest stage cleared, claims and the all-three bonus, BountyWatch (turns, hits,
## Perfects, the kill), ExpeditionManager's bounty, the HUD's name, the Modes card, the board and its card, and the fight itself in the
## battle scene (a broken condition stops it at once; RETRY; a claim).
##   godot --headless --path . -s tests/test_bounty.gd        (prints BOUNTYTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var em: Node
var bus: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## A fresh save, every stage up to chapter `ch` stage `st` cleared (none with 0).
func fresh_save(ch: int = 1, st: int = 10) -> void:
	sm.reset_save()
	BountyRun._cache_key = ""
	for v: Variant in dm.call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager"); bus = root.get_node("EventBus")
	sm.save_path = "user://test_bounty_tmp.dat"
	GameClock.tz_override = 420
	test_today(); test_strength(); test_claims(); test_watch(); test_run(); await test_card(); await test_sheet(); await test_fight(); test_day()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_bounty_tmp.dat"))
	print("BOUNTYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_today() -> void:
	fresh_save()
	var a: Array[Dictionary] = BountyRun.today()
	BountyRun._cache_key = ""
	var b: Array[Dictionary] = BountyRun.today()
	chk("three bounties: Easy, Medium, Hard", a.size() == 3 and str(a[0]["tier"]) == "EASY" and str(a[1]["tier"]) == "MEDIUM" and str(a[2]["tier"]) == "HARD")
	chk("the same day, the same bounties", JSON.stringify(a) == JSON.stringify(b))
	var targets: Array = []; var traits: Array = []
	for x: Dictionary in a: targets.append(x["enemyId"]); traits.append((x["trait"] as Dictionary)["id"])
	chk("three targets, three traits, no repeat", targets.size() == 3 and _unique(targets) and _unique(traits))
	chk("Hard has two conditions, the others one", (a[0]["conditions"] as Array).size() == 1 and (a[1]["conditions"] as Array).size() == 1 and (a[2]["conditions"] as Array).size() == 2)
	var ok_tiers: bool = true; var no_clash: bool = true; var one_rule: bool = true; var numbers: bool = true; var differs: bool = false
	for d: int in 60:   # sixty days' boards
		var t: Array[Dictionary] = BountyRun.board("2027-%02d-%02d" % [1 + d / 28, 1 + d % 28], BountyRun.level())
		if JSON.stringify(t) != JSON.stringify(a): differs = true
		for x: Dictionary in t:
			var cs: Array = x["conditions"] as Array
			var rules: int = 0
			for v: Variant in cs:
				var c: Dictionary = v as Dictionary
				var src: Dictionary = _cond_def(str(c["id"]))
				if src.has("tiers") and not (src["tiers"] as Array).has(str(x["tier"])): ok_tiers = false
				if c.has("rule"): rules += 1
				if str(c["desc"]).contains("%d"): numbers = false
			if rules > 1: one_rule = false
			if cs.size() == 2 and BountyRun._clash(cs[0] as Dictionary, cs[1] as Dictionary): no_clash = false
	chk("another day, another board", differs)
	chk("a tier draws only its conditions", ok_tiers)
	chk("never a clashing pair, at most one sealed rule", no_clash and one_rule)
	chk("each condition's number is in its text", numbers)
	var easy: Dictionary = a[0]
	chk("the target's name carries the trait's epithet", str(easy["name"]).begins_with(str(easy["baseName"]) + " ") and str(easy["name"]).ends_with(str((easy["trait"] as Dictionary)["epithet"])))


func _cond_def(id: String) -> Dictionary:
	for v: Variant in BountyRun.cfg()["conditions"] as Array:
		if str((v as Dictionary)["id"]) == id: return v as Dictionary
	return {}


func _unique(a: Array) -> bool:
	var seen: Dictionary = {}
	for x: Variant in a: seen[x] = true
	return seen.size() == a.size()


func test_strength() -> void:
	fresh_save(1, 5)
	chk("the level is the highest stage cleared", BountyRun.level_name() == "1-5")
	var lv: Dictionary = BountyRun.level()
	var fin15: Dictionary = _finale(1, 5)
	fin15 = fin15.merged(fin15.get("guard", {}) as Dictionary, true)   # the campaign hits softer there, the modes do not (Task 20.189)
	var tn15: Dictionary = BountyRun.target_node("enemy_malvok", lv)
	chk("Malvok at 1-5: his strongest node so far, 1-5's stronger A finale (role BOSS) over its mid Elite, with its HP and attack scales", is_equal_approx(float(tn15["statScale"]), float(fin15["statScale"])) and is_equal_approx(float(tn15["hpScale"]), float(fin15["hpScale"])) and is_equal_approx(float(tn15["atkScale"]), float(fin15["atkScale"])) and str(tn15["role"]) == "BOSS" and float(fin15["statScale"]) > float(ModeScale.pack(_elite(1, 5))["statScale"]))
	chk("Vaelor is fielded by the same nodes, so he stands as strong", JSON.stringify(BountyRun.target_node("enemy_vaelor", lv)) == JSON.stringify(BountyRun.target_node("enemy_malvok", lv)))
	chk("Veyrath not met by 1-5: his first appearance (1-10's finale)", is_equal_approx(float(BountyRun.target_node("enemy_veyrath", lv)["statScale"]), float(_finale(1, 10)["statScale"])) and str(BountyRun.target_node("enemy_veyrath", lv)["role"]) == "BOSS")
	fresh_save(1, 10)
	chk("Malvok at 1-10: the strongest so far (1-9's finale), not 1-10's own Elite", float(_finale(1, 9)["statScale"]) > float(ModeScale.pack(_elite(1, 10))["statScale"]) and is_equal_approx(float(BountyRun.target_node("enemy_malvok", BountyRun.level())["statScale"]), float(_finale(1, 9)["statScale"])))
	fresh_save(2, 5)
	chk("Veyrath at 2-5: the strongest so far, not 3-5's", float(_finale(3, 5)["statScale"]) > float(_finale(2, 5)["statScale"]) and is_equal_approx(float(BountyRun.target_node("enemy_veyrath", BountyRun.level())["statScale"]), float(_finale(2, 5)["statScale"])))
	fresh_save(1, 10)
	chk("the targets are the A and S enemies only", (BountyRun.cfg()["targets"] as Array) == ["enemy_malvok", "enemy_vaelor", "enemy_veyrath"])
	var tiers: Array = BountyRun.cfg()["tiers"] as Array
	var good: bool = true
	for b: Dictionary in BountyRun.today():
		var base: float = float(BountyRun.target_node(str(b["enemyId"]), BountyRun.level())["statScale"])
		if not is_equal_approx(float(b["statScale"]), snappedf(base * float((tiers[int(b["index"])] as Dictionary)["statScale"]), 0.01)): good = false
	chk("each bounty: the target's strength times its tier's", good)
	var r: Array[Dictionary] = BountyRun.today()
	var rw: Dictionary = BountyRun.level().get("rewards", {}) as Dictionary   # the stage 1-10's table, times the tier's multiplier, then the modes' payout multiplier
	var rew_ok: bool = true
	for i: int in 3:
		var m: float = float((tiers[i] as Dictionary)["rewardMult"])
		var got: Dictionary = r[i]["reward"] as Dictionary
		if int(got["gold"]) != ModePay.amount("gold", float(roundi(float(rw["gold"]) * m / 10.0) * 10)) or int(got["upgradeStones"]) != ModePay.amount("upgradeStones", float(roundi(float(rw["upgradeStones"]) * m))): rew_ok = false
		if (i == 2) != got.has("gems") or (i == 2 and int(got["gems"]) != ModePay.amount("gems", float((tiers[2] as Dictionary)["gems"]))): rew_ok = false
	chk("rewards follow 1-10's table: x1, x1.5, x2 (+ gems on Hard), through the payout multiplier", rew_ok and int(r[2]["reward"]["gold"]) >= int(r[1]["reward"]["gold"]) and int(r[1]["reward"]["gold"]) >= int(r[0]["reward"]["gold"]))
	var warded: Dictionary = {}
	for t: Variant in BountyRun.cfg()["traits"] as Array: if str((t as Dictionary)["id"]) == "bt_warded": warded = t as Dictionary
	chk("a trait as fought: the Curse's rule, its name and icon", BountyRun.trait_of(BountyRun.cfg()["traits"][0] as Dictionary).has("effect") and not BountyRun.trait_of(warded).has("effect") and str(BountyRun.trait_of(warded)["name"]) == "Warded")


func test_claims() -> void:
	fresh_save()
	var g0: int = int(sm.call("get_currency", "gold")); var k0: int = int(sm.call("get_currency", "goldenKeys")); var e0: int = int(sm.call("get_currency", "gems"))
	var rw: Array = [BountyRun.bounty(0)["reward"], BountyRun.bounty(1)["reward"], BountyRun.bounty(2)["reward"]]   # what the posters show
	chk("all three open", BountyRun.can_start(0) and BountyRun.can_start(1) and BountyRun.can_start(2) and BountyRun.claimed_count() == 0)
	var c1: Dictionary = BountyRun.on_clear(1)
	chk("a claim pays its reward at once", bool(c1["first"]) and int(sm.call("get_currency", "gold")) == g0 + int(rw[1]["gold"]) and (c1["reward"] as Dictionary) == (rw[1] as Dictionary) and (c1["bonus"] as Dictionary).is_empty())
	chk("... and shuts that bounty for the day", not BountyRun.can_start(1) and BountyRun.is_claimed(1) and BountyRun.next_open(0) == 2 and BountyRun.next_open(2) == 0)
	var again: Dictionary = BountyRun.on_clear(1)
	chk("a bounty pays once a day", not bool(again["first"]) and (again["reward"] as Dictionary).is_empty() and int(sm.call("get_currency", "gold")) == g0 + int(rw[1]["gold"]))
	BountyRun.on_clear(0)
	var c3: Dictionary = BountyRun.on_clear(2)
	chk("the third claim pays the all-three bonus (its Golden Key as it is, its gems through the payout multiplier)", int((c3["bonus"] as Dictionary).get("goldenKeys", 0)) == 1 and int(sm.call("get_currency", "goldenKeys")) == k0 + 1 and bool(BountyRun.store()["bonus"]) and (c3["bonus"] as Dictionary) == BountyRun.all_clear() and int(BountyRun.all_clear()["gems"]) == ModePay.amount("gems", float((BountyRun.cfg()["allClear"] as Dictionary)["gems"])))
	var gems_paid: int = int(rw[2]["gems"]) + int(BountyRun.all_clear()["gems"])
	chk("today's earnings add up", int(BountyRun.earned()["gold"]) == int(rw[0]["gold"]) + int(rw[1]["gold"]) + int(rw[2]["gold"]) and int(BountyRun.earned()["gems"]) == gems_paid and int(sm.call("get_currency", "gems")) == e0 + gems_paid)
	chk("all claimed: none open", BountyRun.next_open(0) == -1 and int(BountyRun.store()["total"]) == 3)
	fresh_save(1, 4)
	chk("shut before 1-5", not BountyRun.can_start(0))


func _fsm() -> BattleFSM:
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle("hero_hellfire_samurai", 1, 1)
	return fsm


func test_watch() -> void:
	fresh_save()
	var fsm: BattleFSM = _fsm()
	var w := BountyWatch.new([{"id": "turns", "n": 2}, {"id": "hits", "n": 1}, {"id": "perfects", "n": 2}, {"id": "execution"}], fsm)
	w.attach(bus)
	var why: Array[String] = []
	w.broken.connect(func(r: String) -> void: why.append(r))
	fsm.is_player_turn = true
	bus.emit_signal("battle_state_changed", BattleFSM.State.TURN_START)
	bus.emit_signal("battle_state_changed", BattleFSM.State.PLAYER_DECISION)
	chk("the hero's turn is counted", w.turns == 1 and why.is_empty())
	fsm.is_player_turn = false
	bus.emit_signal("battle_state_changed", BattleFSM.State.TURN_START)
	chk("the enemy's is not", w.turns == 1)
	bus.emit_signal("defense_resolved", "PARRY", 0); bus.emit_signal("defense_resolved", "PERFECT_DODGE", 0)
	chk("a parry is no hit; a Perfect counts", w.hits == 0 and w.perfects == 1)
	bus.emit_signal("defense_resolved", "HIT", 30)
	chk("one hit allowed: still on", w.hits == 1 and why.is_empty() and w.left("hits") == 0)
	chk("the strip's line", w.status_text() == "TURN 1/2  •  HITS 1/1  •  PERFECT 1/2  •  FINISH: EXECUTE")
	chk("a kill without EXECUTE fails", w.kill_failure(0) == "The target fell, but not to EXECUTE.")
	w.failed = ""
	chk("EXECUTE but too few Perfects fails", w.kill_failure(1).begins_with("Only 1 of 2 Perfects"))
	w.failed = ""
	bus.emit_signal("defense_resolved", "PERFECT_PARRY", 0)
	chk("EXECUTE and enough Perfects: won", w.kill_failure(1) == "")
	bus.emit_signal("defense_resolved", "HIT", 30)
	chk("a hit past the limit breaks it at once", why.size() == 1 and why[0].begins_with("Hit 2 times"))
	bus.emit_signal("defense_resolved", "HIT", 30)
	chk("broken once only", why.size() == 1)
	var t := BountyWatch.new([{"id": "turns", "n": 2}], fsm)
	t.attach(bus)
	fsm.is_player_turn = true
	for k: int in 2:
		bus.emit_signal("battle_state_changed", BattleFSM.State.TURN_START); bus.emit_signal("battle_state_changed", BattleFSM.State.PLAYER_DECISION)
	chk("the last allowed turn plays", t.failed.is_empty() and t.left("turns") == 0)
	bus.emit_signal("battle_state_changed", BattleFSM.State.TURN_START); bus.emit_signal("battle_state_changed", BattleFSM.State.PLAYER_DECISION)
	chk("the turn past it breaks the bounty before it begins", t.failed.begins_with("Out of time"))
	w.detach(); t.detach()
	chk("detached: deaf", not bus.is_connected("defense_resolved", w._on_defense))
	fsm.queue_free()


func test_run() -> void:
	fresh_save()
	var b: Dictionary = BountyRun.bounty(2)
	em.call("start_bounty", 2)
	chk("a bounty: mode, index, no Second Wind", str(em.get("mode")) == "BOUNTY" and int(em.get("stage")) == 2 and bool(em.get("second_wind_used")))
	var node: Dictionary = em.call("get_current_node")
	chk("its node: the target, its strength, name and title", str(node["enemyId"]) == str(b["enemyId"]) and is_equal_approx(float(node["statScale"]), float(b["statScale"])) and str(node["name"]) == str(b["baseName"]) and str(node["title"]) == str((b["trait"] as Dictionary)["epithet"]))
	var fx: RunEffects = em.call("run_effects")
	chk("the trait's and the sealed rules are in the fight", fx.effects.size() == BountyRun.effects(2).size())
	chk("the big label reads the tier", ExpeditionModalBuilder.format_floor(em) == "HARD")
	chk("the strip before the fight names the target", ExpeditionModalBuilder.format_strip_text(em) == "WANTED: " + str(b["name"]).to_upper())
	var fsm := BattleFSM.new(); fsm.auto_process = false; root.add_child(fsm)
	fsm.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), node, fx, {}, true)
	chk("the HUD: the target's name, its epithet in the title", str(fsm.enemy_data["name"]) == str(b["baseName"]) and str(fsm.enemy_data["title"]) == str(node["title"]))
	chk("... the data's own enemy untouched", str((dm.call("get_enemy", str(b["enemyId"])) as Dictionary).get("title", "")) != str(node["title"]))
	fsm.queue_free()
	em.call("record_battle_clear", 500, 3, {})
	chk("a win claims it", bool((em.get("last_clear") as Dictionary).get("first", false)) and BountyRun.is_claimed(2))
	chk("the bag shows today's earnings", int((em.call("bag_totals") as Dictionary).get("gold", 0)) == int(b["reward"]["gold"]))
	em.set("active_run", false)


func test_card() -> void:
	fresh_save(1, 4)
	var tab := ModesTab.new()
	tab.size = Vector2(1080, 1600)
	root.add_child(tab)
	await process_frame
	chk("the card is locked before 1-5", not tab.tiles["BOUNTY"].can_start and tab.tiles["BOUNTY"].lock_label.text == "CLEAR 1-5" and tab.tiles["BOUNTY"].marks().is_empty())
	chk("no Daily Boss card any more", not _texts(tab).contains("DAILY BOSS"))
	fresh_save(1, 5)
	tab.refresh()
	chk("open after: its count and the time left on the group's line", tab.tiles["BOUNTY"].can_start and tab.tiles["BOUNTY"].marks() == ["0/3"] and tab.day_left.text == BountyRun.reset_text())
	tab.queue_free()


func test_sheet() -> void:
	fresh_save()
	var sh := BountySheet.new()
	root.add_child(sh)
	sh.open()
	await process_frame
	chk("three papers, Easy first, apart from each other", sh.papers.size() == 3 and sh.papers[0].name == &"Bounty_0" and not sh.papers[0].get_global_rect().intersects(sh.papers[1].get_global_rect()) and not sh.papers[2].get_global_rect().intersects(sh.papers[0].get_global_rect()))
	chk("FIGHT on each", sh.find_child("BountyFight_0", true, false) != null and sh.find_child("BountyFight_2", true, false) != null)
	var b: Dictionary = BountyRun.bounty(2)
	chk("the conditions stand on the paper in words", (b["conditions"] as Array).all(func(c: Dictionary) -> bool: return _texts(sh.papers[2]).contains(str(c["name"] if c.has("rule") else c.get("short", c["desc"])))))
	chk("the scrap shows the bonus for all three", _texts(sh.scrap).contains(str(int(BountyRun.all_clear()["gems"]))))
	sh.papers[2].pressed.emit()
	await process_frame
	chk("a tap on a paper tells the trait and the conditions in full", _texts(sh.note).contains(str((b["trait"] as Dictionary)["desc"])) and _texts(sh.note).contains(str((b["conditions"] as Array)[0]["desc"])))
	sh.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await process_frame
	chk("Back closes the note, not the board", not is_instance_valid(sh.note) and not sh.is_queued_for_deletion())
	var got: Array = []
	sh.started.connect(func(i: int) -> void: got.append(i))
	(sh.find_child("BountyFight_1", true, false) as Button).pressed.emit()
	chk("FIGHT hands over its bounty", got == [1])
	BountyRun.on_clear(1)
	sh.refresh()
	await process_frame
	chk("a claimed bounty: no FIGHT, a mark over it", sh.find_child("BountyFight_1", true, false) == null and sh.papers[1].modulate.r < 0.8)
	sh.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("Back closes the board", sh.is_queued_for_deletion())
	sh.queue_free()


## The fight in the battle scene: the watch, a broken condition (the fight stops, BOUNTY FAILED, RETRY), a claim.
func test_fight() -> void:
	fresh_save()
	em.call("start_bounty", 0)
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(bs)
	for i: int in 20: await process_frame
	var ov: ExpeditionOverlay = bs.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
	var w: BountyWatch = BountyOverlay.watch(ov)
	chk("the fight has its watch, on the hero's first turn", w != null and w.turns == 1)
	chk("the strip shows the conditions", ov._strip_lbl.text == w.status_text())
	var fsm: BattleFSM = ov._fsm
	w._break("Hit 9 times: only 1 hits were allowed.")
	chk("a broken condition stops the fight at once", not fsm.auto_process)
	await process_frame
	fsm.change_state(BattleFSM.State.PLAYER_DECISION)   # a counter that was still landing brings the turn back
	await process_frame
	var hud: BattleHUD = ov._hud as BattleHUD
	chk("... no YOUR TURN plate and no skills over BOUNTY FAILED", not hud._turn_plate.visible and not hud.decision_box.visible)
	await create_timer(1.4).timeout
	var es: EndScreen = hud.end_screen
	chk("BOUNTY FAILED, with RETRY", es.is_visible_in_tree() and es.title_lbl.text == "BOUNTY FAILED" and es.note_lbl.text.begins_with("Hit 9 times") and _texts(es.btn_box).contains("RETRY"))
	(es.find_child("RetryBtn", true, false) as Button).pressed.emit()
	for i: int in 4: await process_frame
	var w2: BountyWatch = BountyOverlay.watch(ov)
	chk("RETRY: the fight runs again with a new watch", fsm.auto_process and w2 != w and w2.turns == 1 and not es.is_visible_in_tree())
	var frames: int = 0
	while UnitEntrance.busy(hud) and frames < 3000:   # the enemy comes in again first
		await process_frame
		frames += 1
	await create_timer(TurnPlate.SECS + 0.5).timeout
	chk("... and the skills come back", hud.decision_box.visible)
	w2.conds.clear()   # no condition left to break: the kill claims it
	fsm.enemy_hp = 0
	fsm.change_state(BattleFSM.State.BATTLE_VICTORY)
	await create_timer(1.5).timeout
	chk("the kill claims the bounty", BountyRun.is_claimed(0) and es.title_lbl.text == "BOUNTY CLAIMED")
	chk("... and offers the next one", es.find_child("NextBtn", true, false) != null and _texts(es.btn_box).contains(str(BountyRun.bounty(1)["name"])))
	em.set("active_run", false)
	bs.queue_free()
	for i: int in 3: await process_frame


func test_day() -> void:
	fresh_save()
	var now: int = int(Time.get_unix_time_from_system())
	var s: Dictionary = BountyRun.store(now)
	s["claimed"] = [0, 2]; s["total"] = 7
	chk("the same day keeps its claims", (BountyRun.store(now)["claimed"] as Array).size() == 2)
	var n: Dictionary = BountyRun.store(now + 86400)
	chk("a new day starts over, the total is kept", (n["claimed"] as Array).is_empty() and not bool(n["bonus"]) and int(n["total"]) == 7)
	chk("the countdown to the new day", BountyRun.reset_text(now).length() > 0)


func _texts(n: Node) -> String:
	var t: String = ""
	for l: Node in n.find_children("*", "Label", true, false): t += (l as Label).text + "\n"
	for b: Node in n.find_children("*", "Button", true, false): t += (b as Button).text + "\n"
	return t


## The last battle node of campaign stage ch-st, and its (first) Elite node, straight from data/stages.json.
func _finale(ch: int, st: int) -> Dictionary:
	var out: Dictionary = {}
	for n: Variant in (root.get_node("DataManager").call("get_stage", ch, st) as Dictionary)["nodes"] as Array:
		if str((n as Dictionary).get("type", "")) == "BATTLE": out = n as Dictionary
	return out


func _elite(ch: int, st: int) -> Dictionary:
	for n: Variant in (root.get_node("DataManager").call("get_stage", ch, st) as Dictionary)["nodes"] as Array:
		if str((n as Dictionary).get("role", "")) == "ELITE": return n as Dictionary
	return {}
