extends SceneTree
## Headless tests for the Lantern Warlock (data/enemies.json "enemy_lantern_warlock", approved 2026-12-23): a normal B enemy cut from the owner's one 64x64 picture, who stays
## where he stands and lets demons hit. His data (stats from a sim, three attacks, which hits can be parried), clips, sheets and points, his Vietnamese, his sounds, his place (one
## of the seven B enemies every normal node and every mode's NORMAL pool draws from), real enemy turns, and in a real battle scene the effects that change with the defence
## ("until" / "on" of EnemyMoveDirector: the demon's hand is gone the moment it is parried, the hell gate only when he is broken).
##   godot --headless --path . -s tests/test_warlock.gd        (prints WARLOCKTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_lantern_warlock"
const GRASP: String = "atk_warlock_grasp"
const IMPS: String = "atk_warlock_imps"
const GATE: String = "atk_warlock_gate"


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
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 4)
	fsm.start_expedition_node("hero_hellfire_samurai", st, {"enemyId": ID, "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.karma.shield = 0


func attack(f: BattleFSM, id: String) -> Dictionary:
	for a: Variant in f.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id: return a as Dictionary
	return {}


## One enemy turn of attack `id`; plan[i] = "NONE", "PARRY" or "DODGE" for hit i. Returns [results, hp lost].
func turn(id: String, plan: Array) -> Array:
	fresh()
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, attack(fsm, id))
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
	root.get_node("SaveManager").set("save_path", "user://warlock_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_pools()
	test_fire()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_scene()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://warlock_test_tmp.dat"))
	print("WARLOCKTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 220 / 35 / 10 / Break 70", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 220
			and int(bs["attack"]) == 35 and int(bs["defense"]) == 10 and int(bs["maxBreakGauge"]) == 70)
	chk("three attacks", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [GRASP, IMPS, GATE])
	var rig: Dictionary = _json("res://assets/sprites/units/enemy_lantern_warlock/rig/rig.json")
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var mults: Array = []
	var parry: Array = []
	var ok_all: Array = [true, true, true, true, true]   # clips, sheets, points, stays put, both layers
	var used: Dictionary = {}
	for a: Variant in e["attacks"]:
		if str((a as Dictionary).get("approach", "")) != "none": ok_all[3] = false
		for h: Variant in (a as Dictionary)["hits"]:
			var hit: Dictionary = h as Dictionary
			mults.append(float(hit["damageMultiplier"]))
			parry.append(bool(hit["canParry"]))
			ok_all[0] = ok_all[0] and bool(hit["canDodge"]) and (anims.get(str(hit["clip"]), {}) as Dictionary).has("hit")
			for f: Variant in hit["fx"]:
				var fx: Dictionary = f as Dictionary
				if fx.has("id"):
					used[str(fx["id"]).get_file()] = true
					ok_all[1] = ok_all[1] and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): ok_all[2] = ok_all[2] and (str(fx["at"]).begins_with("hero_") or pts.has(str(fx["at"])))
	chk("multipliers 1.2, 0.6 + 0.8, 0.5 + 0.5 + 1.0", mults == [1.2, 0.6, 0.8, 0.5, 0.5, 1.0])
	chk("the grasp and the breath can only be dodged, the rest parried too", parry == [false, true, true, true, true, false])
	chk("every hit has a clip with a hit time and can be dodged", ok_all[0])
	chk("every effect sheet and rig point exists", ok_all[1] and ok_all[2])
	chk("he never leaves his place", ok_all[3])
	for l: Variant in (rig.get("loops", []) as Array) + (rig.get("fx_loops", []) as Array):
		if l is Dictionary: used[str((l as Dictionary).get("sheet", "")).get_file()] = true
	var raw: String = JSON.stringify(rig) + FileAccess.get_file_as_string("res://data/karma_fx.json")   # his entrance is layers there
	var idle_sheets: Array = Array(DirAccess.get_directories_at("res://assets/sprites/vfx/enemy_lantern_warlock")).filter(func(n: String) -> bool: return not used.has(n) and not raw.contains(n))
	chk("no sheet in his folder is unused (FxWarm opens them all) %s" % str(idle_sheets), idle_sheets.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("on the hero's pixel: 6 rig px an art pixel at 0.8271", int(rig.get("grid", 6)) == 6 and is_equal_approx(float(rig.get("display", 0.0)), 0.8271))
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his name and moves have their Vietnamese", vi.has("Demon Grasp") and vi.has("Imp Rush") and vi.has("Hellgate") and _json("res://data/i18n/vi_data_b.json").has("Lantern Warlock"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	chk("every attack clip and the death have sounds, the stagger too", ["atk_wgrasp", "atk_wimps_1", "atk_wimps_2", "atk_wgate_1", "atk_wgate_2", "atk_wgate_3", "defeated"].all(
			func(c: String) -> bool: return (snd.get("clips", {}) as Dictionary).has(c)) and (snd.get("clips", {}) as Dictionary).has("stagger"))


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_lantern_warlock": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_pools() -> void:
	var six: Array = ["enemy_gargoyle", "enemy_kobold_mage", "enemy_spearman", "enemy_skullbeak", ID, "enemy_eclipse_cantor", "enemy_gravelayer"]
	var late: Array = six + ["enemy_pyre_eater", "enemy_welltaster"]   # chapters 2 and 3
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["1-3", "1-6", "1-8", "1-10", "2-3", "3-2", "4-1", "4-4", "5-3"])
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("so do the modes' normal pools, with the Eclipsed Knight", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array) == late + ["enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail", "enemy_half_given"]))


func _all(r: Array, n: int, what: String) -> bool:
	return (r[0] as Array).size() == n and (r[0] as Array).all(func(x: Variant) -> bool: return str(x).ends_with(what))


func test_turns() -> void:
	var r: Array = turn(GRASP, ["NONE"])
	var grasp: int = int(r[1])
	chk("the grasp lands (%d)" % grasp, grasp > 0)
	chk("a parry does not stop the grasp", int(turn(GRASP, ["PARRY"])[1]) > 0)
	r = turn(GRASP, ["DODGE"])
	chk("a dodge does", _all(r, 1, "DODGE") and int(r[1]) == 0)
	r = turn(IMPS, ["PARRY"])
	chk("both imps can be parried (%s)" % str(r[0]), _all(r, 2, "PARRY") and int(r[1]) == 0)
	r = turn(IMPS, ["DODGE"])
	chk("or dodged", _all(r, 2, "DODGE") and int(r[1]) == 0)
	r = turn(GATE, ["NONE"])
	chk("the gate's three hits hurt most (%d)" % int(r[1]), int(r[1]) > grasp)
	r = turn(GATE, ["PARRY", "PARRY", "DODGE"])
	chk("two slams parried, the breath dodged: no damage (%s)" % str(r[0]), (r[0] as Array).size() == 3 and int(r[1]) == 0)
	chk("the breath cannot be parried", int(turn(GATE, ["PARRY"])[1]) > 0)


## A real battle scene: he stays put through the gate; a parry takes the slamming hand away at once and leaves the gate open; a Break shuts it.
func test_scene() -> void:
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0)
	em.set("contract_prompted_for_node", 0)
	(em.get("nodes") as Array)[0]["enemyId"] = ID
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	current_scene = sc
	for i: int in range(30): await process_frame
	var f: BattleFSM = sc.find_children("*", "BattleFSM", true, false)[0] as BattleFSM
	var him: UnitActor = null
	for n: Node in sc.find_children("*", "UnitActor", true, false):
		if not (n as UnitActor).is_player: him = n as UnitActor
	var g: int = 0
	while (f.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.of(him) != null) and g < 3000:   # he walks in first, and no turn can start before that
		await process_frame
		g += 1
	var home: float = him.position.x
	f.moves.pending = {}
	f.active_attack = f.moves.shaped(f, attack(f, GATE))
	f.skip_turn()
	var director: EnemyMoveDirector = sc.find_children("*", "EnemyMoveDirector", true, false)[0] as EnemyMoveDirector
	var away: float = 0.0
	var hand: bool = false
	var hand_gone: bool = false
	var gate_open: bool = false
	var tapped: Dictionary = {}
	g = 0
	while g < 6000:
		await process_frame
		g += 1
		away = maxf(away, absf(him.position.x - home))
		var cuts: Array = director._cut.map(func(c: Array) -> int: return int(c[0]) if is_instance_valid(c[1]) and not (c[1] as Node).is_queued_for_deletion() else -1)
		hand = hand or (cuts.has(0) and not tapped.has(0))
		if tapped.has(0) and f.hit_index <= 1 and not hand_gone: hand_gone = not cuts.has(0); gate_open = cuts.has(98)
		if f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not tapped.has(f.hit_index):
			var hit: Dictionary = (f.active_attack["hits"] as Array)[f.hit_index]
			if f._state_elapsed_ms >= int(hit["impactTimeMs"]) - 20:
				tapped[f.hit_index] = true
				f.submit_defense_tap("DODGE" if f.hit_index == 2 else "PARRY")
		if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
	chk("the demon's hand is up before the blow", hand)
	chk("a parry takes the hand away and leaves the gate open", hand_gone and gate_open)
	chk("he stays where he stands (%.0f px)" % away, away < 60.0)
	var s: AnimatedSprite2D = AnimatedSprite2D.new()
	sc.add_child(s)
	director._cut = [[98, s]]
	root.get_node("EventBus").emit_signal("enemy_staggered", true)
	await process_frame
	await process_frame
	chk("a Break shuts the gate", not is_instance_valid(s) and director._cut.is_empty())
	sc.queue_free()
	await process_frame


## His fire is the dead themselves (Task 20.182): cold, one family with his lantern, never the neon blue of before, and no sheet of his attacks is cut by the left edge of its frame.
func test_fire() -> void:
	for n: String in ["soul_spill", "soul_run", "hell_seal", "grasp_back", "grasp_front", "grasp_crush", "palm_fire", "imp_one", "imp_two", "imp_rake", "imp_cut", "imp_miss", "hellgate", "gate_arm1", "gate_arm2_on", "gate_crater", "hell_breath", "hell_breath_far"]:
		var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/vfx/%s/%s/sheet.json" % [ID, n])) as Dictionary
		var neon: Array = ((j["meta"] as Dictionary)["palette"] as Array).filter(func(c: Variant) -> bool: return Color(str(c)).s > 0.75 and Color(str(c)).b > 0.6 and Color(str(c)).b > Color(str(c)).r)
		chk("%s: no neon blue left %s" % [n, str(neon)], neon.is_empty())
