extends SceneTree
## Headless tests for chapters 4 and 5: their stages (pools, rules, backgrounds, story), the moon's phases and the black flames (SkyRule), and old saves
## that had already cleared 3-5.
##   godot --headless --path . -s tests/test_sky.gd        (prints SKYTEST pass=N fail=M)
const HERO: String = "hero_aldric_veyr"
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var fsm: BattleFSM


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func fight(mutator: String) -> SkyRule:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(HERO, {"chapter": 4, "stage": 1, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": "enemy_gargoyle", "hpScale": 50.0, "atkScale": 0.2, "shieldLayers": 0}, RunEffects.build([], {}, mutator))
	fsm.force_crit_override = 0
	return fsm.run_fx.sky


## The hero passes; the enemy's hits are answered by `how` (NONE, PERFECT, PARRY) until it is his turn again.
func pass_turn(how: String) -> void:
	fsm.skip_turn()
	var tapped: int = -1
	for i: int in range(3000):
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION: return
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and how != "NONE" and fsm.hit_index < (fsm.active_attack["hits"] as Array).size() and tapped != fsm.hit_index:
			var h: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index]
			if fsm._state_elapsed_ms >= int(h["impactTimeMs"]) - 8:
				tapped = fsm.hit_index
				fsm.submit_defense_tap("PARRY" if bool(h.get("canParry", true)) else "DODGE")
				continue
		fsm.step_combat(8)


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager")
	sm.save_path = "user://test_sky_tmp.dat"
	sm.reset_save()
	test_stages(); test_moon(); test_fire(); test_elsewhere(); test_old_save()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_sky_tmp.dat"))
	print("SKYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_stages() -> void:
	var told: Array = ((JSON.parse_string(FileAccess.get_file_as_string("res://data/archive.json")) as Dictionary)["chronicle"] as Array).map(func(p: Variant) -> String: return str((p as Dictionary).get("stage", "")))
	for ch: int in [4, 5]:
		for st: int in range(1, 6):
			var s: Dictionary = dm.call("get_stage", ch, st) as Dictionary
			var key: String = "%d-%d" % [ch, st]
			chk(key + " exists, a boss stage only at the end", not s.is_empty() and bool(s["isBoss"]) == (st == 5))
			chk(key + " has its chapter's rule and background", str(s["mutator"]) == ("HOLLOW_MOON" if ch == 4 else "BLACK_FLAME") and ResourceLoader.exists("res://assets/sprites/backgrounds/%s.png" % str(s["background"])))
			chk(key + " has its passage in the chronicle", told.has(key))
			for n: Dictionary in s["nodes"]:
				for e: Variant in n.get("enemyPool", [n["enemyId"]] if n.has("enemyId") else []) as Array:
					chk("%s: %s exists and is not Veyrath" % [key, str(e)], not (dm.call("get_enemy", str(e)) as Dictionary).is_empty() and str(e) != "enemy_veyrath")


func test_moon() -> void:
	var sky: SkyRule = fight("HOLLOW_MOON")
	chk("a fight starts under a waning moon, dark in two", sky != null and sky.phase() == "wane" and sky.until("dark") == 2)
	var seen: Array[String] = []
	var basic: Dictionary = dm.call("get_skill", str(fsm.hero_data["basicAttackId"])) as Dictionary
	var est: Dictionary = {}
	for i: int in range(8):
		seen.append(sky.phase())
		est[sky.phase()] = float(RunRules.shape_skill(fsm, basic, 0)["damageMultiplier"])
		chk("the dark moon alone makes the enemy hit harder (%s)" % sky.phase(), is_equal_approx(fsm.run_fx.foe_mult(), 1.25 if sky.phase() == "dark" else 1.0))
		var kinds: Array = (StatusBook.hero(fsm) + StatusBook.enemy(fsm)).map(func(r: Dictionary) -> String: return str(r["kind"]))
		chk("the phase shows among the statuses (%s)" % sky.phase(), kinds.has("moon_" + sky.phase()))
		fsm.player_hp = fsm.player_max_hp
		pass_turn("PARRY")
	chk("two wane, one dark, one bright, again and again (%s)" % ",".join(seen), ",".join(seen) == "wane,wane,dark,bright,wane,wane,dark,bright")
	chk("every blow is a quarter stronger in moonlight, not otherwise", is_equal_approx(float(est["bright"]), float(est["wane"]) * 1.25) and is_equal_approx(float(est["dark"]), float(est["wane"])))


func test_fire() -> void:
	var sky: SkyRule = fight("BLACK_FLAME")
	chk("no flame at first", sky.flames == 0 and sky.phase() == "" and is_equal_approx(sky.hero_mult(), 1.0))
	for want: int in [1, 2, 3, 3]:
		fsm.player_hp = fsm.player_max_hp
		pass_turn("NONE")
		chk("an enemy turn leaves a flame, up to three (%d)" % want, sky.flames == want)
		chk("each burns 1%% of Max HP (%d)" % sky.burned, sky.burned == roundi(float(fsm.player_max_hp) * 0.01 * float(want)))
	pass_turn("PERFECT")
	chk("a Perfect puts them all out, and that turn leaves none", sky.flames == 0 and sky.burned == 0)
	pass_turn("NONE")
	sky.flames = 3; fsm.player_hp = 2; sky._foe_acted = true
	sky.on_turn_start(fsm, true)
	chk("the flames never kill", fsm.player_hp == 1)
	sky.on_turn_start(fsm, true)
	chk("at 1 HP they take nothing", fsm.player_hp == 1 and sky.burned == 0)
	sky.flames = 0; fsm._stunned["enemy"] = true
	sky.on_turn_start(fsm, false); sky.on_turn_start(fsm, true)
	chk("a staggered enemy leaves no flame", sky.flames == 0)
	fsm._stunned["enemy"] = false


func test_elsewhere() -> void:
	chk("no sky under the other rules", fight("NONE") == null and fight("POISON_MIASMA") == null and is_equal_approx(fsm.run_fx.foe_mult(), 1.0))


func test_old_save() -> void:
	sm.reset_save()
	var prog: Dictionary = sm.data["progression"]
	for s: Dictionary in dm.call("get_all_stages"):
		if int(s["chapter"]) <= 3: prog["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	prog["highestChapter"] = 3; prog["highestStage"] = 5
	sm.call("save_game"); sm.call("load_game")
	prog = sm.data["progression"]
	chk("a save that had cleared 3-5 goes on to 4-1 (%s-%s)" % [str(prog["highestChapter"]), str(prog["highestStage"])], int(prog["highestChapter"]) == 4 and int(prog["highestStage"]) == 1)
	prog["clearedStages"].erase("3:5"); prog["highestChapter"] = 3; prog["highestStage"] = 5
	sm.call("save_game"); sm.call("load_game")
	chk("one that had only reached 3-5 stays there", int(sm.data["progression"]["highestChapter"]) == 3)
