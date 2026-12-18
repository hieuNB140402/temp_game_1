extends SceneTree
## Headless tests for the Trial Tower (17.4): the Monday week, this week's record, the weekly tower (rule tiers, no repeats, no
## clashing pair, roles and enemies), tries and ad tries, clears and rewards, the new rules (No Skills, Dodge / Parry Only, Glass
## Cannon) in the FSM, ExpeditionManager's Trial floor, the strip, the Modes card and the sheet.
##   godot --headless --path . -s tests/test_trial.gd        (prints TRIALTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var em: Node
var t0: int   # Monday 2026-12-14 00:00 at UTC+7


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func fresh_save(open: bool = true) -> void:
	sm.reset_save()
	if open:
		for i: int in range(1, 11): sm.data["progression"]["clearedStages"]["1:%d" % i] = true


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_trial_tmp.dat"
	GameClock.tz_override = 420
	t0 = Time.get_unix_time_from_datetime_string("2026-12-13T17:00:00")
	test_week(); test_tower(); test_tries(); test_rewards(); test_rules(); test_run(); await test_card(); await test_sheet()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_trial_tmp.dat"))
	print("TRIALTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_week() -> void:
	fresh_save()
	chk("the week turns at Monday 00:00 local", TrialRun.week_index(t0) == TrialRun.week_index(t0 - 1) + 1 and TrialRun.week_index(t0 + 604799) == TrialRun.week_index(t0))
	chk("... which is a Monday", int(Time.get_datetime_dict_from_unix_time(TrialRun.local_now(t0)).get("weekday", -1)) == 1)
	chk("reset countdown: a whole week at the turn, 1 s before it", TrialRun.reset_in(t0) == 604800 and TrialRun.reset_in(t0 - 1) == 1)
	chk("countdown text", TrialRun.reset_text(t0 - 2 * 86400 - 3 * 3600) == "2D 3H" and TrialRun.reset_text(t0 - 125 * 60) == "2H 5M")
	var s: Dictionary = TrialRun.store(t0)
	s["cleared"] = [1, 2]; s["claimed"] = [1, 2]; s["losses"] = 3; s["best"] = 7
	chk("the same week keeps its record", (TrialRun.store(t0 + 3600)["cleared"] as Array).size() == 2)
	var n: Dictionary = TrialRun.store(t0 + 604800)
	chk("a new week starts over, the best week is kept", (n["cleared"] as Array).is_empty() and int(n["losses"]) == 0 and int(n["best"]) == 7)


func test_tower() -> void:
	var w: int = TrialRun.week_index(t0)
	var a: Array[Dictionary] = TrialRun.tower(w)
	TrialRun._cache_week = -100000
	var b: Array[Dictionary] = TrialRun.tower(w)
	chk("10 floors", a.size() == 10)
	chk("the same week, the same tower", JSON.stringify(a) == JSON.stringify(b))
	var differs: bool = false
	for k: int in range(1, 4): differs = differs or JSON.stringify(TrialRun.tower(w + k)) != JSON.stringify(a)
	chk("another week, another tower", differs)
	var tiers_ok: bool = true; var no_repeat: bool = true; var no_clash: bool = true; var roles_ok: bool = true; var no_twice: bool = true
	var slots: Array = TrialRun.cfg()["slots"] as Array
	for wk: int in range(w, w + 52):
		var t: Array[Dictionary] = TrialRun.tower(wk)
		var used: Array[String] = []
		var last: String = ""
		for d: Dictionary in t:
			var f: int = int(d["floor"])
			var rs: Array = d["rules"] as Array
			var want: Array = slots[f - 1] as Array
			if rs.size() != want.size(): tiers_ok = false
			for i: int in range(rs.size()):
				var r: Dictionary = rs[i] as Dictionary
				if int(r.get("tier", 0)) != int(want[i]): tiers_ok = false
				if used.has(str(r["id"])): no_repeat = false
				used.append(str(r["id"]))
			if rs.size() == 2 and TrialRun._clash(rs[0] as Dictionary, rs[1] as Dictionary): no_clash = false
			var role: String = str(d["role"])
			if (f == 5) != (role == "ELITE") or (f == 10) != (role == "BOSS"): roles_ok = false
			if role == "NORMAL" and str(d["enemyId"]) == last: no_twice = false
			if role == "NORMAL": last = str(d["enemyId"])
	chk("each floor takes rules of its slot's tiers (a year of towers)", tiers_ok)
	chk("no rule twice in a week", no_repeat)
	chk("no clashing pair on one floor", no_clash)
	chk("floor 5 Elite, floor 10 Boss", roles_ok)
	chk("no enemy twice in a row", no_twice)
	chk("the bosses take turns by week", str(TrialRun.tower(w)[9]["enemyId"]) != str(TrialRun.tower(w + 1)[9]["enemyId"]))
	chk("each floor's stat scale comes from the data", float(a[0]["statScale"]) == float((TrialRun.cfg()["statScale"] as Array)[0]) and float(a[9]["statScale"]) == float((TrialRun.cfg()["statScale"] as Array)[9]))
	chk("the normal floors grow", float(a[8]["statScale"]) > float(a[5]["statScale"]) and float(a[5]["statScale"]) > float(a[0]["statScale"]))
	var fx: RunEffects = RunEffects.build([], {}, "NONE", TrialRun.effects(1, w))
	chk("a floor's rules reach the fight (source TRIAL)", fx.effects.size() == 1 and str(fx.effects[0].get("source", "")) == "TRIAL")
	var glass: Dictionary = {}
	for r: Dictionary in TrialRun.library(): if str(r["id"]) == "tr_glass_cannon": glass = r
	var gm: Dictionary = RunEffects.build([], {}, "NONE", [glass]).mods()
	chk("Glass Cannon: half Max HP, +50% attack", is_equal_approx(float(gm["maxHpPct"]), -0.5) and is_equal_approx(float(gm["atkPct"]), 0.5))


func test_tries() -> void:
	fresh_save(false)
	chk("shut before 1-10", not TrialRun.can_start(1))
	fresh_save()
	chk("open after: floor 1", TrialRun.can_start(1) and not TrialRun.can_start(2) and TrialRun.next_floor() == 1)
	chk("5 tries a week", TrialRun.tries_left() == 5)
	for i: int in range(5): TrialRun.begin(1)
	chk("no try left: no fight, an ad try is offered", TrialRun.tries_left() == 0 and not TrialRun.can_start(1) and TrialRun.ad_available())
	TrialRun.add_ad_retry()
	chk("an ad gives one more", TrialRun.tries_left() == 1 and not TrialRun.ad_available() and TrialRun.can_start(1))
	for i: int in range(20): TrialRun.add_ad_retry()
	chk("at most 10 ad tries a week", int(TrialRun.store()["ads"]) == 10 and TrialRun.ads_left() == 0)


func test_rewards() -> void:
	fresh_save()
	var g0: int = int(sm.call("get_currency", "gold")); var s0: int = int(sm.call("get_currency", "upgradeStones"))
	TrialRun.begin(1)
	var c: Dictionary = TrialRun.on_clear(1)
	chk("a win gives the try back", TrialRun.tries_left() == 5)
	chk("first clear pays the floor's reward", bool(c["first"]) and int(sm.call("get_currency", "gold")) == g0 + 300 and int(sm.call("get_currency", "upgradeStones")) == s0 + 12)
	chk("floor 2 opens, floor 1 can be replayed", TrialRun.next_floor() == 2 and TrialRun.can_start(1) and TrialRun.can_start(2) and not TrialRun.can_start(3))
	var g1: int = int(sm.call("get_currency", "gold"))
	TrialRun.begin(1)
	var r: Dictionary = TrialRun.on_clear(1)
	chk("a replay pays 20% of the gold, nothing else", not bool(r["first"]) and int(sm.call("get_currency", "gold")) == g1 + 60 and int((r["reward"] as Dictionary).get("upgradeStones", 0)) == 0)
	TrialRun.begin(1)
	chk("a replay lost costs a try", TrialRun.tries_left() == 4)
	chk("floor 5: gems", int(TrialRun.reward(5).get("gems", 0)) == 40)
	var top: Dictionary = TrialRun.reward(10)
	chk("floor 10: gems, a Golden Key, a Relic", int(top.get("gems", 0)) == 100 and int(top.get("goldenKeys", 0)) == 1 and bool(top.get("relic", false)))
	for f: int in range(2, 10): TrialRun.begin(f); TrialRun.on_clear(f)
	var k0: int = int(sm.call("get_currency", "goldenKeys"))
	TrialRun.begin(10)
	var t: Dictionary = TrialRun.on_clear(10)
	chk("the top floor pays its key and rolls a Relic", int(sm.call("get_currency", "goldenKeys")) == k0 + 1 and (t["reward"] as Dictionary).has("relicId"))
	chk("the Relic is owned", RelicVault.level(str((t["reward"] as Dictionary)["relicId"])) >= 1)
	chk("the tower is cleared; the best week counts it", TrialRun.next_floor() == 11 and int(TrialRun.store()["best"]) == 10)
	chk("the week's earnings add up", int(TrialRun.earned()["gems"]) == 140)
	chk("reward text", TrialRun.reward_text({"gold": 300, "upgradeStones": 12, "gems": 40}) == "+300 GOLD  •  +12 STONES  •  +40 GEMS")


func _fsm_with(rule_id: String) -> BattleFSM:
	var fsm := BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle("hero_hellfire_samurai", 1, 1)
	var rule: Dictionary = {}
	for r: Dictionary in TrialRun.library(): if str(r["id"]) == rule_id: rule = r
	fsm.run_fx = RunEffects.build([], {}, "NONE", [rule])
	return fsm


func test_rules() -> void:
	fresh_save()
	var fsm: BattleFSM = _fsm_with("tr_no_skills")
	var basic: Dictionary = dm.call("get_skill", str(fsm.hero_data.get("basicAttackId", "")))
	var skill: Dictionary = {}
	for sid: Variant in fsm.hero_data.get("skillIds", []):
		var sd: Dictionary = dm.call("get_skill", str(sid))
		if int(sd.get("apCost", 0)) > 0: skill = sd; break
	chk("No Skills seals an AP skill, never the basic attack", RunRules.skill_locked(fsm, skill) and not RunRules.skill_locked(fsm, basic))
	fsm.player_ap = fsm.player_max_ap
	if fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.change_state(BattleFSM.State.PLAYER_DECISION)
	chk("... and the FSM refuses it", not fsm.submit_player_action(str(skill.get("id", ""))))
	chk("... the basic attack still goes", fsm.submit_player_action(str(basic.get("id", ""))))
	fsm.queue_free()
	var d: BattleFSM = _fsm_with("tr_dodge_only")
	chk("Dodge Only seals PARRY", not RunRules.defense_allowed(d, "PARRY") and RunRules.defense_allowed(d, "DODGE"))
	d.queue_free()
	var p: BattleFSM = _fsm_with("tr_parry_only")
	chk("Parry Only seals DODGE", RunRules.defense_allowed(p, "PARRY") and not RunRules.defense_allowed(p, "DODGE"))
	p.queue_free()
	var n: BattleFSM = _fsm_with("cu_wrath")
	chk("other rules seal nothing", RunRules.defense_allowed(n, "PARRY") and RunRules.defense_allowed(n, "DODGE") and not RunRules.skill_locked(n, skill))
	n.queue_free()


func test_run() -> void:
	fresh_save()
	em.call("start_trial", 1)
	chk("a Trial floor: mode, floor, no Second Wind", str(em.get("mode")) == "TRIAL" and int(em.get("stage")) == 1 and bool(em.get("second_wind_used")))
	chk("its try is taken at the start", TrialRun.tries_left() == 4)
	var fx: RunEffects = em.call("run_effects")
	chk("the floor's rules are in the fight", fx.effects.size() == (TrialRun.effects(1) as Array).size())
	chk("the node is the floor's", str((em.call("get_current_node") as Dictionary).get("enemyId", "")) == str(TrialRun.floor_def(1)["enemyId"]))
	chk("the big number reads FLOOR 1", ExpeditionModalBuilder.format_floor(em) == "FLOOR 1")
	chk("the strip names the rules", ExpeditionModalBuilder.format_strip_text(em) == "TRIAL: " + TrialRun.rule_names(1).to_upper())
	em.call("record_battle_clear", 500, 3, {})
	var lc: Dictionary = em.get("last_clear")
	chk("a win: first clear, the try back", bool(lc.get("first", false)) and TrialRun.tries_left() == 5)
	chk("the bag shows the week's earnings", int((em.call("bag_totals") as Dictionary).get("gold", 0)) == 300)
	em.call("start_trial", 2)
	chk("the next floor starts with full HP (no carry)", (em.call("carry_for_next_node") as Dictionary).is_empty())
	em.set("active_run", false)


func test_card() -> void:
	fresh_save(false)
	var tab := ModesTab.new()
	tab.size = Vector2(1080, 1600)
	root.add_child(tab)
	await process_frame
	chk("the card is locked before 1-10", tab.trial_card.button_label.text == "CLEAR 1-10" and not tab.trial_info.visible)
	fresh_save()
	tab.refresh()
	chk("open after: CLIMB, floor and tries", tab.trial_card.button_label.text == "CLIMB" and tab.trial_info.text.begins_with("FLOOR 1/10  •  5 TRIES\nNEW TOWER IN "))
	tab.queue_free()


func test_sheet() -> void:
	fresh_save()
	var sh := TrialSheet.new()
	root.add_child(sh)
	sh.open()
	await process_frame
	chk("10 floors listed, the top first", sh._list.get_child_count() == 10 and sh._list.get_child(0).name == &"Floor_10")
	chk("FIGHT on floor 1, the rest locked", sh.find_child("TrialFight_1", true, false) != null and sh.find_child("TrialFight_2", true, false) == null)
	var hs: Array = []
	for c: Node in sh._list.get_children(): hs.append((c as Control).size.y)
	chk("every floor's row has the same height", hs.max() == hs.min() and float(hs[0]) >= TrialSheet.ROW_H)
	var row: Button = sh._list.get_node("Floor_5") as Button
	row.button_down.emit()
	await create_timer(SkillDeck.HOLD_SEC + 0.15).timeout
	await process_frame
	chk("holding a row opens its card", sh._card.shown_floor == 5 and sh._card.visible)
	chk("... with the rules in full and the reward", _card_text(sh._card).contains(str((TrialRun.effects(5)[0] as Dictionary)["desc"])) and _card_text(sh._card).contains("FIRST CLEAR"))
	row.button_up.emit()
	chk("release closes it", sh._card.shown_floor == 0)
	row.button_down.emit(); row.button_up.emit()
	await create_timer(SkillDeck.HOLD_SEC + 0.15).timeout
	chk("a short tap opens nothing", sh._card.shown_floor == 0)
	var got: Array = []
	sh.started.connect(func(f: int) -> void: got.append(f))
	(sh.find_child("TrialFight_1", true, false) as Button).pressed.emit()
	chk("FIGHT hands over its floor", got == [1])
	TrialRun.begin(1); TrialRun.on_clear(1)
	sh._refresh()
	await process_frame
	chk("a cleared floor has REPLAY, the next FIGHT", sh.find_child("TrialReplay_1", true, false) != null and sh.find_child("TrialFight_2", true, false) != null)
	chk("no ad button while tries are left", not sh._ad.visible)
	for i: int in range(5): TrialRun.begin(2)
	sh._refresh()
	await process_frame
	chk("no tries: FIGHT shut, the ad button shows", (sh.find_child("TrialFight_2", true, false) as Button).disabled and sh._ad.visible and not sh._ad.disabled)
	sh._on_ad("trial_retry")
	await process_frame
	chk("an ad try opens FIGHT again", TrialRun.tries_left() == 1 and not (sh.find_child("TrialFight_2", true, false) as Button).disabled)
	sh.queue_free()


func _card_text(c: Control) -> String:
	var t: String = ""
	for l: Node in c.find_children("*", "Label", true, false): t += (l as Label).text + "\n"
	return t
