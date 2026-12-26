extends SceneTree
## Headless tests for the Gargoyle Spearman, Crypt Lancer (data/enemies.json "enemy_spearman", approved 2026-12-20): a normal enemy from
## the owner's 64x64 kit at the hero's x1.5, the Gargoyle's equal with a longer reach. His data (stats, two attacks, multipliers, every hit
## parryable and dodgeable, each hit's clip in his rig with a hit time, the kit's states), his place (since the 2026-12-21 redesign every
## normal node draws one of the seven B enemies, him, the Gargoyle, the Kobold Mage the Skullbeak, the Lantern Warlock the Black Tide Caller or the Gravelayer; the modes' NORMAL pools the same six and the Eclipsed Knight; a 1-1
## expedition meets him about a sixth of the time) and real enemy turns (the thrust lands, the combo's two hits land, a parry and a dodge each take a hit away).
##   godot --headless --path . -s tests/test_spearman.gd        (prints SPEARTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func fresh() -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 1)
	fsm.start_expedition_node("hero_hellfire_samurai", st, {"enemyId": "enemy_spearman", "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.karma.shield = 0


func attack(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id: return a as Dictionary
	return {}


## One enemy turn of attack `id`; plan[i] = "NONE", "PARRY" or "DODGE" for hit i. Returns [results, hp lost].
func turn(id: String, plan: Array) -> Array:
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, attack(id))
	var hp0: int = fsm.player_hp
	fsm.skip_turn()
	var results: Array = []
	var tapped: Dictionary = {}
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 4000:
		guard += 1
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not tapped.has(fsm.hit_index):
			var hit: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index]
			var want: String = str(plan[mini(fsm.hit_index, plan.size() - 1)])
			if want != "NONE" and fsm._state_elapsed_ms >= int(hit["impactTimeMs"]) - 20:
				tapped[fsm.hit_index] = true
				results.append(str(fsm.submit_defense_tap(want).get("result", "")))
				continue
		fsm.step_combat(10)
	return [results, hp0 - fsm.player_hp]


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://spearman_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_placement()
	test_turns()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://spearman_test_tmp.dat"))
	print("SPEARTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal enemy, 250 / 40 / 12 / Break 105", str(e.get("tier", "")) == "NORMAL" and int(bs["maxHp"]) == 250 and int(bs["attack"]) == 40
			and int(bs["defense"]) == 12 and int(bs["maxBreakGauge"]) == 105)
	var ids: Array = (e.get("attacks", []) as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"]))
	chk("two attacks: the thrust and the combo", ids == ["atk_spearman_thrust", "atk_spearman_combo"])
	var mults: Array = []
	var all_open: bool = true
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			mults.append(float((h as Dictionary)["damageMultiplier"]))
			if not bool((h as Dictionary)["canParry"]) or not bool((h as Dictionary)["canDodge"]): all_open = false
	chk("multipliers 1.0 / 0.6 + 0.8", mults == [1.0, 0.6, 0.8])
	chk("every hit can be parried and dodged", all_open)
	var rig: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/enemy_spearman/rig/rig.json")) as Dictionary
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var clips_ok: bool = true
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			var c: String = str((h as Dictionary).get("clip", ""))
			if not anims.has(c) or not (anims[c] as Dictionary).has("hit"): clips_ok = false
	chk("every hit has its clip, with a hit time", clips_ok)
	var runs: bool = true
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			var m: Array = (h as Dictionary).get("march", []) as Array
			if str((h as Dictionary).get("approach", "")) != "march" or m.is_empty() or float((m.back() as Array)[1]) != 1.0 or float((m.back() as Array)[0]) > 0.0: runs = false
	chk("he runs in on his own feet and has arrived before every blow", runs)
	var sheets: Array = (rig.get("loops", []) as Array).map(func(l: Variant) -> String: return str((l as Dictionary)["sheet"]))
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			for f: Variant in (h as Dictionary).get("fx", []):
				if (f as Dictionary).has("id"): sheets.append(str((f as Dictionary)["id"]))
	chk("every effect sheet he names is there (%d)" % sheets.size(), sheets.all(func(s: String) -> bool: return FileAccess.file_exists(s + "/sheet.json") and ResourceLoader.exists(s + "/sheet.png")))
	var iron: Array = []   # the iron of his gate: the bars behind the hero only when a thrust lands, the gate comes down however the chop is answered
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			for f: Variant in (h as Dictionary).get("fx", []):
				var id: String = str((f as Dictionary).get("id", "")).get_file()
				if id == "iron_out": iron.append(str((f as Dictionary).get("on", "")) == "HIT" and bool((f as Dictionary).get("behind", false)))
				elif id == "iron_gate" or id == "iron_fence": iron.append(bool((f as Dictionary).get("stays", false)))
	chk("his blows are the iron of his gate %s" % str(iron), iron == [true, true, true, true])
	chk("the kit's states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("the hero's pixel size: 6 rig px an art pixel at 0.8271", int(rig.get("grid", 0)) == 6 and is_equal_approx(float(rig.get("display", 0.0)), 0.8271))
	var reach_ok: bool = (e["attacks"] as Array).all(func(a: Variant) -> bool: return int((a as Dictionary).get("reach", 0)) == 320)
	chk("the spear's reach: both attacks stand off 320 (the Gargoyle 250)", reach_ok and int(rig.get("reach", 0)) == 320)


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_spearman": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_placement() -> void:
	var six: Array = ["enemy_gargoyle", "enemy_kobold_mage", "enemy_spearman", "enemy_skullbeak", "enemy_lantern_warlock", "enemy_eclipse_cantor", "enemy_gravelayer"]
	var late: Array = six + ["enemy_pyre_eater", "enemy_welltaster"]   # chapters 2 and 3
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["1-2", "1-4", "1-6", "1-8", "2-2", "2-4", "3-1", "3-4", "4-1", "5-2"])
	var modes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/modes.json")) as Dictionary
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	var listed: int = lists.filter(func(l: Variant) -> bool: return (l as Array).has("enemy_spearman")).size()
	var same: int = lists.filter(func(l: Variant) -> bool: return (l as Array) == late + ["enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail", "enemy_half_given"]).size()
	chk("the modes' normal pools (Trial, Abyss, three Treasure tiers) are the thirteen B enemies, him among them (%d, %d lists)" % [listed, same], listed == 5 and same == 5)


func test_turns() -> void:
	fresh()
	var r: Array = turn("atk_spearman_thrust", ["NONE"])
	chk("the thrust lands (%d)" % int(r[1]), int(r[1]) > 0 and (r[0] as Array).is_empty())
	fresh()
	var lost_hit: int = 0
	var lost_one: int = 0
	r = turn("atk_spearman_combo", ["NONE", "NONE"]); lost_hit = int(r[1])
	fresh()
	r = turn("atk_spearman_combo", ["PARRY", "NONE"]); lost_one = int(r[1])
	chk("the combo's two hits land (%d), a parried first hit takes some away (%d)" % [lost_hit, lost_one], lost_hit > 0 and lost_one < lost_hit and str((r[0] as Array)[0]).ends_with("PARRY"))
	fresh()
	r = turn("atk_spearman_combo", ["DODGE", "DODGE"])
	chk("both dodged: no damage", int(r[1]) == 0 and (r[0] as Array).size() == 2 and (r[0] as Array).all(func(x: Variant) -> bool: return str(x).ends_with("DODGE")))
