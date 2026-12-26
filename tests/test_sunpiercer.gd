extends SceneTree
## Headless tests for the Sunpiercer (data/enemies.json "enemy_sunpiercer", approved 2026-12-24): a normal B archer born of a drop of the dead sun. His data (stats from a sim, three attacks,
## which hits can only be dodged), clips, sheets and points, his Vietnamese, sounds, ARCHIVE page, his places (chapter 5's own normal fights, shared with the Eclipsed Knight, and every
## mode's NORMAL pool), real enemy turns, and in a real battle scene Shoot Down the Sun: he shoots from his place, every blow says how it ended (its sound) and he is home afterwards.
##   godot --headless --path . -s tests/test_sunpiercer.gd        (prints SUNPIERCERTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_sunpiercer"
const KNIGHT: String = "enemy_eclipsed_knight"
const SHOT: String = "atk_sunpiercer_shot"
const HOMING: String = "atk_sunpiercer_homing"
const SKY: String = "atk_sunpiercer_sky"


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
	root.get_node("SaveManager").set("save_path", "user://sunpiercer_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_words()
	test_pools()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_scene()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://sunpiercer_test_tmp.dat"))
	print("SUNPIERCERTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 250 / 38 / 10 / Break 100", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 250
			and int(bs["attack"]) == 38 and int(bs["defense"]) == 10 and int(bs["maxBreakGauge"]) == 100)
	chk("three attacks", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [SHOT, HOMING, SKY])
	var rig: Dictionary = _json("res://assets/sprites/units/%s/rig/rig.json" % ID)
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var mults: Array = []
	var parry: Array = []
	var clips_ok: bool = true
	var sheets_ok: bool = true
	var points_ok: bool = true
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			var hit: Dictionary = h as Dictionary
			mults.append(float(hit["damageMultiplier"]))
			parry.append(bool(hit["canParry"]))
			clips_ok = clips_ok and bool(hit["canDodge"]) and (not hit.has("clip") or (anims.get(str(hit["clip"]), {}) as Dictionary).has("hit"))
			for f: Variant in hit["fx"]:
				var fx: Dictionary = f as Dictionary
				if fx.has("id"): sheets_ok = sheets_ok and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): points_ok = points_ok and (str(fx["at"]).begins_with("hero_") or str(fx["at"]) == "cut" or pts.has(str(fx["at"])))
	chk("multipliers 1.0, 0.5 + 0.7, 3 x 0.3 + 1.0 %s" % str(mults), mults == [1.0, 0.5, 0.7, 0.3, 0.3, 0.3, 1.0])
	chk("the returning arrow and the black sun can only be dodged", parry == [true, true, false, true, true, true, false])
	chk("every clip has a hit time, every hit can be dodged", clips_ok)
	chk("every effect sheet and rig point exists", sheets_ok and points_ok)
	# one arrow from the bow to its end: past the hero, and taken over where the blow was settled, it keeps its way, its speed and its angle
	var opts: Dictionary = {"to": Vector2(-100, 20), "travel": 0.2, "rot": 7.0}
	HeroEdge.past({"past": 0.1}, Vector2.ZERO, opts)
	chk("a throw flies on as fast as it came", (opts["to"] as Vector2).is_equal_approx(Vector2(-150, 30)) and is_equal_approx(float(opts["travel"]), 0.3))
	var arrow: Node2D = Node2D.new()
	root.add_child(arrow)
	var edge: HeroEdge = HeroEdge.new()
	HeroEdge.mark(arrow, Vector2.ZERO, opts)
	arrow.global_position = Vector2(-120, 24)
	edge.cut(arrow)
	var on: Dictionary = {}
	edge.carry({"go": 0.4}, edge.cut_at, on)
	chk("and what takes it over starts there, same speed, same angle", edge.cut_at.is_equal_approx(Vector2(-120, 24)) and (on["to"] as Vector2).is_equal_approx(Vector2(-320, 64)) and is_equal_approx(float(on["rot"]), 7.0))
	arrow.free()
	var raw: String = JSON.stringify(rig) + FileAccess.get_file_as_string("res://data/karma_fx.json") + JSON.stringify(e)
	var idle_sheets: Array = Array(DirAccess.get_directories_at("res://assets/sprites/vfx/" + ID)).filter(func(n: String) -> bool: return not raw.contains(n))
	chk("no sheet in his folder is unused (FxWarm opens them all) %s" % str(idle_sheets), idle_sheets.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("a little taller than the Samurai: display 0.70", is_equal_approx(float(rig.get("display", 0.0)), 0.70))


func test_words() -> void:
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his name and moves have their Vietnamese", vi.has("Emberstring Shot") and vi.has("Homing Shaft") and vi.has("Shoot Down the Sun") and _json("res://data/i18n/vi_data_b.json").has("Sunpiercer"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	var clips: Dictionary = snd.get("clips", {}) as Dictionary
	chk("every clip but the still ones has sounds", ["atk_sshot", "atk_shome_1", "atk_shome_2", "atk_ssky_1", "atk_ssky_2", "hurt", "hurt_stunned", "stagger", "recover", "defeated"].all(func(c: String) -> bool: return clips.has(c)))
	var events: Dictionary = snd.get("events", {}) as Dictionary
	chk("so has an arrow that burns in him, one in the stone, and the black sun", ["arrowBurst", "arrowStone", "arrowThrough", "arrowDrawn", "sunBurst"].all(func(k: String) -> bool: return events.has(k)))
	var table: Dictionary = _json("res://data/i18n/vi_archive.json")
	var parts: Array = (ArchiveBook.monster(ID) as Dictionary).get("parts", []) as Array
	chk("his ARCHIVE page: three parts, all in Vietnamese, and a portrait", parts.size() == 3 and parts.all(func(p: Variant) -> bool:
		return table.has(str((p as Dictionary)["title"])) and table.has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_sunpiercer": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_pools() -> void:
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["5-1", "5-5"])
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("the modes' normal pools draw him with the other twelve", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 13 and (l as Array).has(ID)))


func test_turns() -> void:
	for how: String in ["PARRY", "DODGE"]:
		var s: Array = turn(SHOT, [how])
		chk("the shot can be answered with %s (%s)" % [how, str(s[0])], (s[0] as Array).size() == 1 and int(s[1]) == 0)
	var r: Array = turn(HOMING, ["PARRY", "DODGE"])
	chk("the arrow parried, its return dodged (%s)" % str(r[0]), (r[0] as Array).size() == 2 and int(r[1]) == 0)
	chk("its return cannot be parried", int(turn(HOMING, ["PARRY"])[1]) > 0)
	r = turn(SKY, ["PARRY", "DODGE", "PARRY", "DODGE"])
	chk("three falling arrows parried or dodged, the black sun dodged (%s)" % str(r[0]), (r[0] as Array).size() == 4 and int(r[1]) == 0)
	chk("the black sun cannot be parried", int(turn(SKY, ["PARRY"])[1]) > 0)
	var one: int = int(turn(SHOT, ["NONE"])[1])
	var all: int = int(turn(SKY, ["NONE"])[1])
	chk("undefended, the last move hurts the most (%d > %d)" % [all, one], one > 0 and all > one)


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
	f.player_max_hp = 9000; f.player_hp = 9000
	var home: float = him.position.x
	var heard: Dictionary = {}
	root.get_node("EventBus").connect("enemy_passive", func(kind: String, _v: int) -> void: heard[kind] = int(heard.get(kind, 0)) + 1)
	f.moves.pending = {}
	f.active_attack = f.moves.shaped(f, attack(f, SKY))
	f.skip_turn()
	var far: float = 0.0
	g = 0
	while g < 6000:
		await process_frame
		g += 1
		far = maxf(far, absf(him.position.x - home))
		if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
	for i: int in range(60): await process_frame
	chk("an archer: he never walks up to the hero (%.0f px)" % far, far < 40.0)
	chk("and stands at home afterwards", absf(him.position.x - home) < 3.0)
	chk("three arrows burn in the hero, then the black sun (%s)" % str(heard), int(heard.get("arrow_burst", 0)) == 3 and int(heard.get("sun_burst", 0)) == 1 and not heard.has("arrow_stone"))
	sc.queue_free()
	await process_frame
