extends SceneTree
## Headless tests for the run rules in a fight (RunRules.gd, data/expedition.json mutators, data/modes.json Curses and Abyss rules):
## tempo, feints, echoes, Infernal Ground's eruption, enemy HP and healing rules, Blood Sacrifice, Frozen Soul.
##   godot --headless --path . -s tests/test_run_rules.gd        (prints RUNRULESTEST pass=N fail=M)
const HERO: String = "hero_hellfire_samurai"
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var fsm: BattleFSM


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func fresh_save(cleared_1_10: bool = true) -> void:
	sm.reset_save()
	if cleared_1_10: sm.data["progression"]["clearedStages"]["1:10"] = true


## A fight on one Abyss-style node with these extra rules (RunEffects `extra`).
func fight(extra: Array, enemy: String = "enemy_gargoyle") -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var node: Dictionary = {"type": "BATTLE", "role": "NORMAL", "enemyId": enemy, "statScale": 1.0, "shieldLayers": 0}
	fsm.start_expedition_node(HERO, {"chapter": 0, "stage": 0, "rewards": {}}, node, RunEffects.build([], {}, "NONE", extra))
	fsm.force_crit_override = 0


func run_action() -> void:
	var g: int = 0
	while fsm.current_state in [BattleFSM.State.PLAYER_ACTION, BattleFSM.State.PLAYER_COUNTERATTACK] and g < 100: fsm.step_combat(50); g += 1


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	dm = root.get_node("DataManager")
	sm.save_path = "user://test_run_rules_tmp.dat"
	test_tempo_and_variants(); test_eruption(); test_hp_and_heal_rules(); test_blood_and_frost()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_run_rules_tmp.dat"))
	print("RUNRULESTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_tempo_and_variants() -> void:
	fresh_save()
	var atk: Dictionary = {"id": "t", "hits": [{"telegraphCueMs": 500, "impactTimeMs": 1200, "damageMultiplier": 1.0, "canParry": true, "canDodge": true},
		{"telegraphCueMs": 1500, "impactTimeMs": 2200, "damageMultiplier": 0.8, "canParry": true, "canDodge": true}]}
	fight([{"source": "CURSE", "enemyTempo": 1.25}])
	var sh: Dictionary = fsm.moves.shaped(fsm, atk)
	chk("tempo brings every hit sooner (1200 -> 960 at full pace)", int((sh["hits"] as Array)[0]["impactTimeMs"]) == roundi(960.0 / EnemyMoves.PACE) and is_equal_approx(float(sh["speed"]), 1.25 * EnemyMoves.PACE))
	chk("the first attack of a fight is shaped too", is_equal_approx(float(fsm.active_attack.get("speed", 1.0)), 1.25 * EnemyMoves.PACE))
	fight([])
	var plain: Dictionary = fsm.moves.shaped(fsm, atk)
	chk("no rule: only the pace of every enemy, and never twice", is_equal_approx(float(plain["speed"]), EnemyMoves.PACE) and int((plain["hits"] as Array)[1]["impactTimeMs"]) == roundi(2200.0 / EnemyMoves.PACE) and fsm.moves.shaped(fsm, plain) == plain and RunRules.vary(fsm, atk, 3) == atk)
	fight([{"source": "CURSE", "variants": {"feintChance": 1.0}}])
	var r := RandomNumberGenerator.new(); r.seed = 3
	var varied: int = 0
	var one_each: bool = true
	for i: int in range(200):
		var fe: Dictionary = RunRules.vary(fsm, atk, 1, r)
		var feints: int = 0
		for h: Variant in fe["hits"] as Array: if (h as Dictionary).has("feintOffsetMs"): feints += 1
		if bool(fe.get("varied", false)): varied += 1
		if feints != (1 if bool(fe.get("varied", false)) else 0): one_each = false
	chk("a feint goes on one hit of a varied attack", one_each)
	var r1 := RandomNumberGenerator.new(); r1.seed = 1
	var f1: Dictionary = {}
	for i: int in range(50):
		f1 = RunRules.vary(fsm, atk, 1, r1)
		if ((f1["hits"] as Array)[0] as Dictionary).has("feintOffsetMs"): break
	var h0: Dictionary = (f1["hits"] as Array)[0] as Dictionary
	var h1: Dictionary = (f1["hits"] as Array)[1] as Dictionary
	chk("a feint on the first hit: the fake when it was due (1200), the real hit 550 ms later, the next hit moved too",
		int(h0["impactTimeMs"]) - int(h0["feintOffsetMs"]) == 1200 and int(h0["impactTimeMs"]) == 1750 and int(h1["telegraphCueMs"]) == 2050 and int(h1["impactTimeMs"]) == 2750)
	chk("at most 60%% of attacks are varied, however many rules stack (%d/200)" % varied, varied > 95 and varied < 145)
	chk("... the data itself is untouched", not ((atk["hits"] as Array)[0] as Dictionary).has("feintOffsetMs"))
	fight([{"source": "CURSE", "variants": {"echoChance": 1.0}}])
	var ec: Dictionary = {}
	for i: int in range(50):
		ec = RunRules.vary(fsm, atk, 1, r)
		if bool(ec.get("varied", false)): break
	var last: Dictionary = (ec["hits"] as Array)[(ec["hits"] as Array).size() - 1] as Dictionary
	chk("an echo repeats the last hit once more, later and weaker", (ec["hits"] as Array).size() == 3 and bool(last.get("echo", false)) and int(last["telegraphCueMs"]) == 2200 + RunRules.ECHO_GAP_MS and is_equal_approx(float(last["damageMultiplier"]), 0.56))
	chk("an opener is never varied", RunRules.vary(fsm, {"id": "o", "opener": 2, "hits": atk["hits"]}, 1, r).get("hits", []).size() == 2)


func test_eruption() -> void:
	fresh_save()
	var hz: Array = [ModeCatalog.curse("cu_burning_floor").merged({"source": "CURSE"})]
	fight(hz)
	var atk: Dictionary = {"id": "t", "hits": [{"telegraphCueMs": 500, "impactTimeMs": 1200, "damageMultiplier": 1.0, "canParry": true, "canDodge": true}]}
	chk("no eruption on turns 1 and 2", (RunRules.vary(fsm, atk, 1)["hits"] as Array).size() == 1 and (RunRules.vary(fsm, atk, 2)["hits"] as Array).size() == 1)
	var e3: Dictionary = RunRules.vary(fsm, atk, 3)
	var hz_hit: Dictionary = (e3["hits"] as Array)[1] as Dictionary
	chk("the eruption has its sheets", TrapFx.GROUND.all(func(n: String) -> bool: return FxFlip.available(TrapFx.DIR + n)))
	chk("turn 3: the ground erupts after the enemy's hits", (e3["hits"] as Array).size() == 2 and bool(hz_hit.get("hazard", false)) and bool(e3.get("erupts", false)))
	chk("... only a dodge escapes it", not bool(hz_hit["canParry"]) and bool(hz_hit["canDodge"]) and int(hz_hit["telegraphCueMs"]) > 1200)
	chk("turn 6 again", (RunRules.vary(fsm, atk, 6)["hits"] as Array).size() == 2)
	var g: int = 0
	fsm.skip_turn()
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 2000: fsm.step_combat(20); g += 1
	chk("the enemy counts its turns", fsm.moves.turns >= 1)


func test_hp_and_heal_rules() -> void:
	fresh_save()
	fight([])
	var hp0: int = fsm.enemy_max_hp
	fight([{"source": "CURSE", "enemyHpMult": 1.25}])
	chk("Iron Hide: enemy HP x1.25 (%d -> %d)" % [hp0, fsm.enemy_max_hp], fsm.enemy_max_hp == roundi(float(hp0) * 1.25) or absi(fsm.enemy_max_hp - roundi(float(hp0) * 1.25)) <= 1)
	fight([{"source": "CURSE", "healMult": 0.5}])
	fsm.player_hp = 10
	fsm._heal_player(100)
	chk("No Respite halves a heal", fsm.player_hp == 60)


func test_blood_and_frost() -> void:
	fresh_save()
	var blood: Dictionary = (dm.call("get_mutator", "BLOOD_SACRIFICE") as Dictionary).merged({"source": "ABYSS"})
	fight([blood])
	fsm.player_ap = 5
	var skill_id: String = ""
	for sid: Variant in fsm.hero_data.get("skillIds", []):
		if fsm.skill_cost(dm.call("get_skill", str(sid))) > 0 and skill_id.is_empty(): skill_id = str(sid)
	var hp0: int = fsm.player_hp
	if not skill_id.is_empty():
		fsm.submit_player_action(skill_id)
		chk("Blood Sacrifice: a skill costing AP costs 4%% max HP (%d -> %d)" % [hp0, fsm.player_hp], fsm.player_hp == hp0 - roundi(float(fsm.player_max_hp) * 0.04))
	else:
		chk("the hero has an AP skill to test with", false)
	var sk: Dictionary = {"damageMultiplier": 1.0}
	chk("... and hits 30% harder", is_equal_approx(float(RunRules.shape_skill(fsm, sk, 2)["damageMultiplier"]), 1.3) and is_equal_approx(float(RunRules.shape_skill(fsm, sk, 0)["damageMultiplier"]), 1.0))
	var frost: Dictionary = (dm.call("get_mutator", "FROZEN_SOUL") as Dictionary).merged({"source": "ABYSS"})
	fight([frost])
	chk("Frozen Soul: a parry gives 0 AP, a Perfect Parry 3", RunRules.parry_ap(fsm, false) == 0 and RunRules.parry_ap(fsm, true) == 3)
	chk("... a skill gives 1 AP less, never below 0", RunRules.skill_ap_gain(fsm, 2) == 1 and RunRules.skill_ap_gain(fsm, 1) == 0 and RunRules.skill_ap_gain(fsm, 0) == 0)
	fight([])
	chk("without the rule: 1 and 2 as before", RunRules.parry_ap(fsm, false) == 1 and RunRules.parry_ap(fsm, true) == 2)
