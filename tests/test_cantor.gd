extends SceneTree
## Headless tests for the Black Tide Caller (data/enemies.json "enemy_eclipse_cantor", reworked 2026-12-24): a normal B enemy cut from the owner's two 64x64 pictures, who floats
## over his own pool and calls black water (Rising Tide, Undertow, Moontide). His data (stats from a sim, three attacks, which hits can be parried), clips, sheets and points, his Vietnamese, his page in the
## ARCHIVE, his sounds, his place (every normal node of chapters 1 to 3, the lead of chapter 4 and every mode's NORMAL pool), real enemy turns, and in a real battle scene the moon behind him.
##   godot --headless --path . -s tests/test_cantor.gd        (prints CANTORTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_eclipse_cantor"
const FALL: String = "atk_cantor_fall"
const VERSE: String = "atk_cantor_verse"
const ECLIPSE: String = "atk_cantor_eclipse"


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
	root.get_node("SaveManager").set("save_path", "user://cantor_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_pools()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_scene()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://cantor_test_tmp.dat"))
	print("CANTORTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 230 / 38 / 10 / Break 80", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 230
			and int(bs["attack"]) == 38 and int(bs["defense"]) == 10 and int(bs["maxBreakGauge"]) == 80)
	chk("three attacks", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [VERSE, FALL, ECLIPSE])
	var rig: Dictionary = _json("res://assets/sprites/units/enemy_eclipse_cantor/rig/rig.json")
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var mults: Array = []
	var parry: Array = []
	var ok_all: Array = [true, true, true, true, true]   # clips, sheets, points, stays put, both layers
	var used: Dictionary = {}
	var events: Dictionary = {}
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
					if fx.has("event"): events[str(fx["event"])] = true
					ok_all[1] = ok_all[1] and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): ok_all[2] = ok_all[2] and (str(fx["at"]).begins_with("hero_") or pts.has(str(fx["at"])))
	chk("multipliers 0.5 + 0.7, 1.1, 0.4 + 0.4 + 1.0", mults == [0.5, 0.7, 1.1, 0.4, 0.4, 1.0])
	chk("the undertow and the wall of water can only be dodged, the rest parried too", parry == [true, true, false, true, true, false])
	chk("every hit has a clip with a hit time and can be dodged", ok_all[0])
	chk("every effect sheet and rig point exists", ok_all[1] and ok_all[2])
	chk("he casts from afar: no approach", ok_all[3])
	for l: Variant in (rig.get("loops", []) as Array) + (rig.get("fx_loops", []) as Array):
		if l is Dictionary: used[str((l as Dictionary).get("sheet", "")).get_file()] = true
	var raw: String = JSON.stringify(rig) + FileAccess.get_file_as_string("res://data/karma_fx.json")
	var idle_sheets: Array = Array(DirAccess.get_directories_at("res://assets/sprites/vfx/enemy_eclipse_cantor")).filter(func(n: String) -> bool: return not used.has(n) and not raw.contains(n))
	chk("no sheet in his folder is unused (FxWarm opens them all) %s" % str(idle_sheets), idle_sheets.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("on the hero's pixel: 6 rig px an art pixel at 0.8271", int(rig.get("grid", 6)) == 6 and is_equal_approx(float(rig.get("display", 0.0)), 0.8271))
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his name and moves have their Vietnamese", vi.has("Rising Tide") and vi.has("Undertow") and vi.has("Moontide") and _json("res://data/i18n/vi_data_b.json").has("Black Tide Caller"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	chk("every attack clip and the death have sounds, the stagger too", ["atk_cunder", "atk_ctide_1", "atk_ctide_2", "atk_cmoon_1", "atk_cmoon_2", "atk_cmoon_3", "recover", "defeated"].all(
			func(c: String) -> bool: return (snd.get("clips", {}) as Dictionary).has(c)) and (snd.get("clips", {}) as Dictionary).has("stagger"))
	chk("a wave has its sound as it breaks (%s)" % str(events.keys()), events.size() == 2 and events.has("wave_break") and events.has("wave_break_big") and (snd.get("events", {}) as Dictionary).has_all(["waveBreak", "waveBreakBig"]))
	var page: Array = (_json("res://data/archive.json")["monsters"] as Array).filter(func(x: Variant) -> bool: return str((x as Dictionary)["id"]) == ID)
	var story: Dictionary = _json("res://data/i18n/vi_archive.json")
	var told: bool = page.size() == 1 and ((page[0] as Dictionary)["parts"] as Array).size() == 3
	if told: for part: Variant in (page[0] as Dictionary)["parts"]: told = told and story.has(str((part as Dictionary)["title"])) and story.has(str((part as Dictionary)["text"]))
	chk("his ARCHIVE page: three parts in both languages and a portrait", told and ResourceLoader.exists("res://assets/sprites/ui/archive/enemy_eclipse_cantor.png"))


func test_pools() -> void:
	var normals: int = 0
	var off: int = 0
	var others: int = 0
	var leads: int = 0
	for v: Variant in _json("res://data/stages.json")["stages"]:
		if int((v as Dictionary).get("chapter", 1)) == 4:
			var own: Array = ((v as Dictionary)["nodes"] as Array).filter(func(n: Variant) -> bool: return str((n as Dictionary).get("role", "")) == "NORMAL")
			if str((own[0] as Dictionary)["enemyId"]) == ID and not (own[0] as Dictionary).has("enemyPool"): leads += 1
		if int((v as Dictionary).get("chapter", 1)) > 3: continue   # chapters 4 and 5 have pools of their own
		for n: Variant in (v as Dictionary).get("nodes", []):
			var nd: Dictionary = n as Dictionary
			if str(nd.get("role", "")) == "NORMAL":
				normals += 1
				if not (nd.get("enemyPool", []) as Array).has(ID): off += 1
			elif EnemyPool.fields(nd, ID): others += 1
	chk("he is in the pool of all 42 normal nodes (%d, %d off)" % [normals, off], normals == 42 and off == 0)
	chk("he leads chapter 4: the first normal fight of all five stages is his (%d)" % leads, leads == 5)
	chk("no elite or boss node fields him", others == 0)
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("and in the modes' normal pools", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).has(ID)))
	var em: Node = root.get_node("ExpeditionManager")
	var seen: int = 0
	for i: int in range(200):
		em.call("start_stage_expedition", 1, 1)
		if str(((em.get("nodes") as Array)[0] as Dictionary).get("enemyId", "")) == ID: seen += 1
	em.set("active_run", false)
	chk("1-1's first node meets him about as often as the others (%d / 200)" % seen, seen >= 12 and seen <= 62)


func _all(r: Array, n: int, what: String) -> bool:
	return (r[0] as Array).size() == n and (r[0] as Array).all(func(x: Variant) -> bool: return str(x).ends_with(what))


func test_turns() -> void:
	var r: Array = turn(FALL, ["NONE"])
	var fall: int = int(r[1])
	chk("the wave falls on the hero (%d)" % fall, fall > 0)
	chk("a parry does not stop it", int(turn(FALL, ["PARRY"])[1]) > 0)
	r = turn(FALL, ["DODGE"])
	chk("a dodge does", _all(r, 1, "DODGE") and int(r[1]) == 0)
	r = turn(VERSE, ["PARRY"])
	chk("both waves can be parried (%s)" % str(r[0]), _all(r, 2, "PARRY") and int(r[1]) == 0)
	r = turn(VERSE, ["DODGE"])
	chk("or dodged", _all(r, 2, "DODGE") and int(r[1]) == 0)
	r = turn(ECLIPSE, ["NONE"])
	chk("the moontide's three hits hurt most (%d)" % int(r[1]), int(r[1]) > fall)
	r = turn(ECLIPSE, ["PARRY", "PARRY", "DODGE"])
	chk("two waves parried, the wall dodged: no damage (%s)" % str(r[0]), (r[0] as Array).size() == 3 and int(r[1]) == 0)
	chk("the wall cannot be parried", int(turn(ECLIPSE, ["PARRY"])[1]) > 0)


## A real battle scene: he glides a little and comes home; a parry takes the wave away at once and leaves the moon behind him; a Break puts it out.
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
	while (f.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.of(him) != null) and g < 3000:   # he comes in first, and no turn can start before that
		await process_frame
		g += 1
	var home: float = him.position.x
	f.moves.pending = {}
	f.active_attack = f.moves.shaped(f, attack(f, ECLIPSE))
	f.skip_turn()
	var director: EnemyMoveDirector = sc.find_children("*", "EnemyMoveDirector", true, false)[0] as EnemyMoveDirector
	var away: float = 0.0
	var shard: bool = false
	var shard_gone: bool = false
	var moon_up: bool = false
	var tapped: Dictionary = {}
	g = 0
	while g < 6000:
		await process_frame
		g += 1
		away = maxf(away, absf(him.position.x - home))
		var cuts: Array = director._cut.map(func(c: Array) -> int: return int(c[0]) if is_instance_valid(c[1]) and not (c[1] as Node).is_queued_for_deletion() else -1)
		shard = shard or (cuts.has(0) and not tapped.has(0))
		if tapped.has(0) and f.hit_index <= 1 and not shard_gone: shard_gone = not cuts.has(0); moon_up = cuts.has(98)
		if f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not tapped.has(f.hit_index):
			var hit: Dictionary = (f.active_attack["hits"] as Array)[f.hit_index]
			if f._state_elapsed_ms >= int(hit["impactTimeMs"]) - 20:
				tapped[f.hit_index] = true
				f.submit_defense_tap("DODGE" if f.hit_index == 2 else "PARRY")
		if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
	chk("the wave is on its way before the blow", shard)
	chk("a parry takes the wave away and leaves the moon standing", shard_gone and moon_up)
	for i: int in range(60): await process_frame
	chk("he keeps his distance and floats home (%.0f px, %.0f off)" % [away, absf(him.position.x - home)], away < 130.0 and absf(him.position.x - home) < 4.0)
	var s: AnimatedSprite2D = AnimatedSprite2D.new()
	sc.add_child(s)
	director._cut = [[98, s]]
	root.get_node("EventBus").emit_signal("enemy_staggered", true)
	await process_frame
	await process_frame
	chk("a Break puts the moon out", not is_instance_valid(s) and director._cut.is_empty())
	sc.queue_free()
	await process_frame
