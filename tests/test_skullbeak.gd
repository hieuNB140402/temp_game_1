extends SceneTree
## Headless tests for the Skullbeak (data/enemies.json "enemy_skullbeak", approved 2026-12-23): a normal enemy, a giant crow with a skull for
## a head, cut from the owner's one flat picture. Its data (stats from a sim, approved 2026-12-23, two attacks, multipliers, every hit parried or dodged, the clips
## with hit times, the effects of each outcome, the way across written out), its Vietnamese, its sounds, its place (one of the seven B enemies every normal
## node and every mode's NORMAL pool draws from, since the owner's word of 2026-12-23) and real enemy turns, the "path" approach of EnemyMoveDirector among them (a real battle scene).
##   godot --headless --path . -s tests/test_skullbeak.gd        (prints SKULLBEAKTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_skullbeak"
const FAN: String = "atk_skullbeak_fan"
const DIVE: String = "atk_skullbeak_dive"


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
	root.get_node("SaveManager").set("save_path", "user://skullbeak_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_pools()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_dive()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://skullbeak_test_tmp.dat"))
	print("SKULLBEAKTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 250 / 36 / 10 / Break 130", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 250
			and int(bs["attack"]) == 36 and int(bs["defense"]) == 10 and int(bs["maxBreakGauge"]) == 130)
	chk("two attacks: the fan and the dive", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [FAN, DIVE])
	var rig: Dictionary = _json("res://assets/sprites/units/enemy_skullbeak/rig/rig.json")
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var mults: Array = []
	var open_all: bool = true
	var clips_ok: bool = true
	var sheets_ok: bool = true
	var points_ok: bool = true
	var chain_ok: bool = true
	var outcomes: bool = true
	for a: Variant in e["attacks"]:
		var end_at: float = -1.0   # the clips of an attack leave no gap
		for h: Variant in (a as Dictionary)["hits"]:
			var hit: Dictionary = h as Dictionary
			mults.append(float(hit["damageMultiplier"]))
			open_all = open_all and bool(hit["canParry"]) and bool(hit["canDodge"])
			var clip: Dictionary = anims.get(str(hit["clip"]), {}) as Dictionary
			clips_ok = clips_ok and clip.has("hit")
			var start: float = float(hit["impactTimeMs"]) / 1000.0 - float(clip.get("hit", 0.0))
			if end_at > -1.0 and start - end_at > 0.011: chain_ok = false
			end_at = start + float(clip.get("duration", 0.0))
			var on: Array = []
			for f: Variant in hit["fx"]:
				var fx: Dictionary = f as Dictionary
				if fx.has("id"): sheets_ok = sheets_ok and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): points_ok = points_ok and (str(fx["at"]).begins_with("hero_") or pts.has(str(fx["at"])))
				if fx.has("on"): on.append(str(fx["on"]))
			outcomes = outcomes and on.has("HIT") and on.has("PARRY")
	chk("multipliers 0.6 + 0.8 and 0.6 + 0.6 + 1.0", mults == [0.6, 0.8, 0.6, 0.6, 1.0])
	chk("every hit can be parried and dodged (the owner's choice)", open_all)
	chk("every hit has its own clip with a hit time", clips_ok)
	chk("the clips of a combo follow each other without a gap", chain_ok)
	chk("every effect sheet and rig point exists", sheets_ok and points_ok)
	var far: Array = []   # Feather Fan is thrown from the air, far off, so that he sees the feather come (Task 20.182): the bird's place as it leaves, and how long it flies
	var seen: Array = []
	for at: Variant in (e["attacks"] as Array):
		if str((at as Dictionary)["id"]) != "atk_skullbeak_fan": continue
		for h: Variant in (at as Dictionary)["hits"]:
			for f: Variant in (h as Dictionary)["fx"]:
				if not str((f as Dictionary).get("id", "")).ends_with("_front"): continue
				seen.append(-float((f as Dictionary)["t"]))
				for q: Variant in (h as Dictionary).get("path", []):
					if float((q as Array)[0]) >= float((f as Dictionary)["t"]): far.append(float((q as Array)[1])); break
	chk("the feather leaves from far off %s and is seen coming %s" % [far, seen], far.size() == 2 and far.min() > 640.0 and seen.min() > 0.4)
	chk("a blow that lands and a blow that is parried look different on every hit", outcomes)
	test_path(attack(fsm, DIVE)["hits"] as Array)
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("18 parts on the 128 grid's pixel: 4 rig px an art pixel at 0.8271", (rig["parts"] as Array).size() == 18 and int(rig.get("grid", 0)) == 4 and is_equal_approx(float(rig.get("display", 0.0)), 0.8271))
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("its name and moves have their Vietnamese", vi.has("Feather Fan") and vi.has("Skyfall Dive") and _json("res://data/i18n/vi_data_b.json").has("Skullbeak"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	chk("every attack clip and the death have sounds", ["atk_fan_1", "atk_fan_2", "atk_dive_1", "atk_dive_2", "atk_dive_3", "hurt", "stagger", "recover", "defeated"].all(
			func(c: String) -> bool: return (snd.get("clips", {}) as Dictionary).has(c)))


## The dive's way across: every hit takes the line up where the one before it is at that moment; it strikes from close by and stabs from the corner.
func test_path(hits: Array) -> void:
	var joined: bool = true
	var close: bool = true
	for i: int in range(hits.size()):
		var way: Array = hits[i]["path"] as Array
		close = close and absf(_on(way, 0.0) - [146.0, 144.0, 206.0][i]) < 8.0
		if i == 0: continue
		var t: float = float(way[0][0]) + (float(hits[i]["impactTimeMs"]) - float(hits[i - 1]["impactTimeMs"])) / 1000.0
		joined = joined and absf(_on(hits[i - 1]["path"] as Array, t) - float(way[0][1])) < 12.0
	chk("the dive's three paths join into one flight", joined)
	chk("claw, claws and beak strike from their own distance", close)
	chk("it stabs from the right corner of the screen", _on(hits[2]["path"] as Array, -0.25) > 600.0)


func _on(way: Array, t: float) -> float:
	for i: int in range(1, way.size()):
		if t <= float(way[i][0]): return lerpf(float(way[i - 1][1]), float(way[i][1]), inverse_lerp(float(way[i - 1][0]), float(way[i][0]), t))
	return float(way[-1][1])


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_skullbeak": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_pools() -> void:
	var six: Array = ["enemy_gargoyle", "enemy_kobold_mage", "enemy_spearman", ID, "enemy_lantern_warlock", "enemy_eclipse_cantor", "enemy_gravelayer"]
	var late: Array = six + ["enemy_pyre_eater", "enemy_welltaster"]   # chapters 2 and 3
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["1-3", "1-5", "1-9", "2-3", "3-1", "3-3", "4-3", "5-2"])
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("so do the modes' normal pools, with the Eclipsed Knight", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array) == late + ["enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail", "enemy_half_given"]))


func test_turns() -> void:
	var r: Array = turn(FAN, ["NONE"])
	var fan: int = int(r[1])
	chk("both flicks of the fan land (%d)" % fan, fan > 0)
	r = turn(FAN, ["PARRY"])
	chk("both can be parried (%s)" % str(r[0]), (r[0] as Array).size() == 2 and (r[0] as Array).all(func(x: Variant) -> bool: return str(x).ends_with("PARRY")) and int(r[1]) == 0)
	r = turn(DIVE, ["NONE"])
	chk("the dive's three hits land, harder than the fan (%d)" % int(r[1]), int(r[1]) > fan)
	r = turn(DIVE, ["DODGE", "DODGE", "PARRY"])
	chk("the plunge can be parried (%s)" % str(r[0]), (r[0] as Array).size() == 3 and str((r[0] as Array)[2]).ends_with("PARRY") and int(r[1]) == 0)
	r = turn(DIVE, ["DODGE"])
	chk("all three dodged: no damage", int(r[1]) == 0 and (r[0] as Array).size() == 3)


## A real battle scene: it rakes, rakes again, backs off to the corner, stabs, and goes home; a parry (`first`) rocks it, yet the next blow comes from its place.
func test_dive() -> void:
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
	var bird: UnitActor = null
	var hero: UnitActor = null
	for n: Node in sc.find_children("*", "UnitActor", true, false):
		if (n as UnitActor).is_player: hero = n as UnitActor
		else: bird = n as UnitActor
	for first: String in ["NONE", "PARRY"]:
		var g: int = 0
		while f.current_state != BattleFSM.State.PLAYER_DECISION and g < 9000:
			await process_frame
			g += 1
		for i: int in range(120): await process_frame
		var home: float = bird.position.x
		f.moves.pending = {}
		f.active_attack = f.moves.shaped(f, attack(f, DIVE))
		f.skip_turn()
		g = 0
		var tapped: bool = false
		var corner: float = 0.0
		var at: Array = [9999.0, 9999.0, 9999.0]
		while g < 9000:
			await process_frame
			g += 1
			var dist: float = bird.position.x - hero._home_pos.x
			if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
			if f.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
			var i: int = f.hit_index
			var late: int = f._state_elapsed_ms - int((f.active_attack["hits"] as Array)[i]["impactTimeMs"])
			if late >= 0 and at[i] > 9000.0: at[i] = dist
			if i == 2 and late < 0: corner = maxf(corner, dist)
			if i == 0 and late >= 0 and first == "PARRY" and not tapped:
				tapped = true
				chk("the first rake is parried", str(f.submit_defense_tap("PARRY").get("result", "")).ends_with("PARRY"))
		chk("%s: the second rake comes from its distance, the stab too (%s)" % [first, str(at)], absf(at[1] - 144.0) < 40.0 and absf(at[2] - 200.0) < 80.0)
		chk("%s: between them it hangs in the right corner (%.0f)" % [first, corner], corner > 600.0)
		for i: int in range(240): await process_frame
		chk("%s: it is home again (%.0f px off)" % [first, absf(bird.position.x - home)], absf(bird.position.x - home) < 4.0)
	var mover: EnemyMoveDirector = (sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD).moves   # a parry after the whole line is flown
	var stab: Dictionary = (attack(f, DIVE)["hits"] as Array)[2]
	mover._path(stab, 99.0)
	chk("a flight with nothing left starts no empty tween", not bird._action_tween.is_valid())
	mover._path(stab, -0.25)
	chk("a flight with a way to go still runs", bird._action_tween.is_valid())
	sc.queue_free()
	await process_frame
