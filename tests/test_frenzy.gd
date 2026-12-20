extends SceneTree
## Headless tests for Veyrath's Loạn Trảm Oan Hồn (VeyrathFrenzy, data/enemies.json "atk_veyrath_frenzy") on the chapter 1-10 BOSS node (he is the chapter-final boss since 2026-12-20):
## the five hits' data, Xé Giáp (the last hit ignores 35% of the hero's defence from 2 Tử Khí), Lá Chắn Hồn Cốt (4% of his max HP per landed
## hit, rebuilt by each cast, gone when his 2nd turn after it begins), the shield taking the hero's hit before HP.
##   godot --headless --path . -s tests/test_frenzy.gd        (prints FRENZYTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var events: Array[String] = []


func chk(name: String, cond: bool) -> void:
	if cond:
		ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func fresh() -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 10)
	var cfg: Dictionary = {}
	for n: Variant in st.get("nodes", []):
		if str((n as Dictionary).get("enemyId", "")) == "enemy_veyrath": cfg = n as Dictionary
	fsm.start_expedition_node("hero_hellfire_samurai", st, cfg, RunEffects.build([], {}, "NONE"), {})
	fsm.force_crit_override = 0
	fsm.player_hp = fsm.player_max_hp
	fsm.active_attack = atk()
	events.clear()


func atk() -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == "atk_veyrath_frenzy": return (a as Dictionary).duplicate(true)
	return {}


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://frenzy_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	root.get_node("EventBus").connect("enemy_passive", func(k: String, v: int) -> void: events.append("%s:%d" % [k, v]))
	test_data()
	test_rend()
	test_shield()
	test_absorb()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://frenzy_test_tmp.dat"))
	print("FRENZYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var hits: Array = atk().get("hits", [])
	chk("five hits", hits.size() == 5)
	var mults: Array = hits.map(func(h: Variant) -> float: return float((h as Dictionary)["damageMultiplier"]))
	chk("rising damage 0.3 / 0.34 / 0.4 / 0.44 / 0.72", mults == [0.3, 0.34, 0.4, 0.44, 0.72])
	chk("hits 1 to 4 parry and dodge, the leap dodge only", hits.slice(0, 4).all(func(h: Variant) -> bool: return bool((h as Dictionary)["canParry"]) and bool((h as Dictionary)["canDodge"])) \
			and not bool((hits[4] as Dictionary)["canParry"]) and bool((hits[4] as Dictionary)["canDodge"]))
	var gaps: Array[int] = []
	for i: int in range(1, 5): gaps.append(int((hits[i] as Dictionary)["impactTimeMs"]) - int((hits[i - 1] as Dictionary)["impactTimeMs"]))
	chk("at least 0.45 s between impacts", gaps.all(func(g: int) -> bool: return g >= 450))
	chk("each cue comes after the hit before it is over (impact + dodge window)", range(1, 5).all(func(i: int) -> bool:
		return int((hits[i] as Dictionary)["telegraphCueMs"]) > int((hits[i - 1] as Dictionary)["impactTimeMs"]) + 205))


func test_rend() -> void:
	fresh()
	var last: Dictionary = (atk()["hits"] as Array)[4]
	var plain: Dictionary = last.duplicate()
	plain.erase("rendDef")
	(fsm._statuses["player"] as Array).append({"type": "MIASMA", "stacks": 1, "damagePerTurn": 0, "duration": 5})
	var hp: int = fsm.player_hp
	fsm._apply_enemy_hit_to_player(last)
	var one: int = hp - fsm.player_hp
	chk("1 Tử Khí: no Xé Giáp", not events.has("frenzy_rend:1"))
	fsm.player_hp = fsm.player_max_hp
	fsm._statuses["player"] = [{"type": "MIASMA", "stacks": 2, "damagePerTurn": 0, "duration": 5}]
	hp = fsm.player_hp
	fsm._apply_enemy_hit_to_player(plain)
	var base2: int = hp - fsm.player_hp
	fsm.player_hp = fsm.player_max_hp
	hp = fsm.player_hp
	fsm._apply_enemy_hit_to_player(last)
	var torn: int = hp - fsm.player_hp
	chk("2 Tử Khí: Xé Giáp fires", events.has("frenzy_rend:2"))
	var want: float = float(base2) * 1.15
	chk("Xé Giáp deals 15%% more (%d -> %d, want %.1f)" % [base2, torn, want], absf(float(torn) - want) <= 1.0)
	print("  Xe Giap: hit 5 at 2 stacks %d -> %d (+%.1f%%); at 1 stack %d" % [base2, torn, (float(torn) / float(base2) - 1.0) * 100.0, one])


func test_shield() -> void:
	fresh()
	var hits: Array = atk()["hits"]
	fsm.moves.on_enemy_turn(fsm)
	for i: int in [0, 1, 3]: fsm._apply_enemy_hit_to_player(hits[i])
	fsm.passives.on_turn_end(fsm, false)
	var per: float = float(fsm.enemy_max_hp) * 0.04
	chk("3 landed hits: a shield of 3 x 4%% max HP (%d)" % VeyrathFrenzy.shield(fsm), VeyrathFrenzy.shield(fsm) == roundi(per * 3.0) and events.has("frenzy_shield:%d" % roundi(per * 3.0)))
	chk("it lasts 2 of his turns", VeyrathFrenzy.shield_turns(fsm) == 2)
	fsm.is_player_turn = true
	fsm._tick_active_statuses()
	chk("the hero's turn start leaves it", VeyrathFrenzy.shield_turns(fsm) == 2)
	fsm.is_player_turn = false
	fsm._tick_active_statuses()
	chk("his next turn: 1 left", VeyrathFrenzy.shield(fsm) > 0 and VeyrathFrenzy.shield_turns(fsm) == 1)
	fsm.moves.on_enemy_turn(fsm)
	fsm.passives.on_turn_end(fsm, false)
	chk("a cast with no hit landed drops it (rebuilt from its own hits)", VeyrathFrenzy.shield(fsm) == 0 and events.has("frenzy_denied:0"))
	fsm.moves.on_enemy_turn(fsm)
	fsm._apply_enemy_hit_to_player(hits[2])
	fsm.passives.on_turn_end(fsm, false)
	fsm.is_player_turn = false
	fsm._tick_active_statuses()
	fsm._tick_active_statuses()
	chk("gone when his 2nd turn after it begins", VeyrathFrenzy.shield(fsm) == 0)
	fsm.active_attack = (fsm.enemy_data["attacks"] as Array)[0]
	fsm.moves.on_enemy_turn(fsm)
	fsm._apply_enemy_hit_to_player((fsm.active_attack["hits"] as Array)[0])
	fsm.passives.on_turn_end(fsm, false)
	chk("another attack raises none", VeyrathFrenzy.shield(fsm) == 0)


func test_absorb() -> void:
	fresh()
	fsm.enemy_shield = 0   # the node's shield layers out of the way: the bone shield alone
	(fsm._statuses["enemy"] as Array).append({"type": "BONE_SHIELD", "amount": 30, "max": 30, "damagePerTurn": 0, "duration": 2})
	var res: Dictionary = VeyrathFrenzy.absorb(fsm, {"damage": 12, "isCrit": false, "hp": fsm.enemy_hp - 12, "phase": 1, "phaseChanged": false})
	chk("a 12 hit on 30: all absorbed, HP kept", int(res["damage"]) == 0 and int(res["hp"]) == fsm.enemy_hp and VeyrathFrenzy.shield(fsm) == 18 and events.has("frenzy_absorb:12"))
	res = VeyrathFrenzy.absorb(fsm, {"damage": 50, "isCrit": false, "hp": fsm.enemy_hp - 50, "phase": 1, "phaseChanged": false})
	chk("a 50 hit on 18: 32 goes through, the shield breaks", int(res["damage"]) == 32 and int(res["hp"]) == fsm.enemy_hp - 32 and VeyrathFrenzy.shield(fsm) == 0 \
			and events.has("frenzy_break:0"))
	(fsm._statuses["enemy"] as Array).append({"type": "BONE_SHIELD", "amount": 40, "max": 40, "damagePerTurn": 0, "duration": 2})
	fsm.enemy_hp = int(float(fsm.enemy_max_hp) * 0.5) + 20
	var near: int = fsm.enemy_hp
	res = VeyrathFrenzy.absorb(fsm, {"damage": 30, "isCrit": false, "hp": near - 30, "phase": 2, "phaseChanged": true})
	chk("an absorbed hit does not open phase 2", int(res["phase"]) == 1 and not bool(res["phaseChanged"]))
	fsm.enemy_hp = fsm.enemy_max_hp
	fsm._statuses["enemy"] = [{"type": "BONE_SHIELD", "amount": 500, "max": 500, "damagePerTurn": 0, "duration": 2}]
	var hp: int = fsm.enemy_hp
	fsm._active_skill = root.get_node("DataManager").call("get_skill", str(fsm.hero_data.get("basicAttackId", "")))
	PlayerActionResolver.resolve(fsm, fsm._active_skill, 0)
	chk("the hero's basic attack lands on the shield, not his HP (shield %d)" % VeyrathFrenzy.shield(fsm), fsm.enemy_hp == hp and VeyrathFrenzy.shield(fsm) < 500)
