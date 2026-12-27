extends SceneTree
## Headless tests for Bloodmail (data/enemies.json "enemy_bloodmail", approved 2026-12-24): a normal B enemy, an armour nobody ever wore. Its data (stats from a sim, three attacks, which hits
## can only be dodged), clips, sheets and points, the one pixel grid it is drawn on, its Vietnamese, sounds, ARCHIVE page, its places (chapter 5's own normal fights, with the Eclipsed Knight
## and the Sunpiercer, and every mode's NORMAL pool), real enemy turns, and in a real battle scene Night of the Filling: it never leaves its place, what rises behind it
## does the walking; and The Loose Arm: the arm is gone while it flies and is back afterwards.
##   godot --headless --path . -s tests/test_bloodmail.gd        (prints BLOODMAILTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_bloodmail"
const KNIGHT: String = "enemy_eclipsed_knight"
const LOOSE: String = "atk_bloodmail_loose"
const FITTING: String = "atk_bloodmail_fitting"
const FILLED: String = "atk_bloodmail_filled"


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
	root.get_node("SaveManager").set("save_path", "user://bloodmail_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_words()
	test_pools()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_scene()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://bloodmail_test_tmp.dat"))
	print("BLOODMAILTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 230 / 38 / 12 / Break 90", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 230
			and int(bs["attack"]) == 38 and int(bs["defense"]) == 12 and int(bs["maxBreakGauge"]) == 90)
	chk("three attacks", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [LOOSE, FITTING, FILLED])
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
				if fx.has("at"): points_ok = points_ok and (str(fx["at"]).begins_with("hero_") or pts.has(str(fx["at"])))
	chk("multipliers 0.5 + 0.7, 1.1, 0.4 + 0.4 + 1.0 %s" % str(mults), mults == [0.5, 0.7, 1.1, 0.4, 0.4, 1.0])
	chk("the armour that shuts on him can only be dodged, the rest parried too", parry == [true, true, false, true, true, true])
	chk("every clip has a hit time, every hit can be dodged", clips_ok)
	chk("every effect sheet and rig point exists", sheets_ok and points_ok)
	var raw: String = JSON.stringify(rig) + JSON.stringify(e) + FileAccess.get_file_as_string("res://data/karma_fx.json")   # there: how it comes in
	var idle_sheets: Array = Array(DirAccess.get_directories_at("res://assets/sprites/vfx/" + ID)).filter(func(n: String) -> bool: return not raw.contains(n))
	var wounds: Array = []
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			wounds.append_array((h as Dictionary)["fx"].filter(func(r: Variant) -> bool: return str((r as Dictionary).get("id", "")).contains("wound")))
	chk("what bleeds out of the hero waits for the hit (%d)" % wounds.size(), wounds.size() == 6 and wounds.all(func(r: Variant) -> bool: return str((r as Dictionary).get("on", "")) == "HIT"))
	chk("no sheet in its folder is unused (FxWarm opens them all) %s" % str(idle_sheets), idle_sheets.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("the hero's pixel: display 0.8271, a 6 px grid, the whole figure on it", is_equal_approx(float(rig.get("display", 0.0)), 0.8271) and int(rig.get("grid", 0)) == 6 and bool(rig.get("snap", false)))


func test_words() -> void:
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("its name and moves have their Vietnamese", vi.has("The Loose Arm") and vi.has("A Fitting") and vi.has("Night of the Filling") and _json("res://data/i18n/vi_data_b.json").has("Bloodmail"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	var clips: Dictionary = snd.get("clips", {}) as Dictionary
	chk("every clip but the still ones has sounds", ["atk_loose_1", "atk_loose_2", "atk_fitting", "atk_filled_1", "atk_filled_2", "atk_filled_3", "hurt", "hurt_stunned", "stagger", "recover", "defeated"].all(func(c: String) -> bool: return clips.has(c)))
	var events: Dictionary = snd.get("events", {}) as Dictionary
	chk("so has each kind of blow it lands, and blood on a shield", ["bloodCut", "bloodTorn", "bloodThrough", "bloodGreat", "bloodChop", "bloodSpat"].all(func(k: String) -> bool: return events.has(k)))
	var table: Dictionary = _json("res://data/i18n/vi_archive.json")
	var parts: Array = (ArchiveBook.monster(ID) as Dictionary).get("parts", []) as Array
	chk("its ARCHIVE page: three parts, all in Vietnamese, and a portrait", parts.size() == 3 and parts.all(func(p: Variant) -> bool:
		return table.has(str((p as Dictionary)["title"])) and table.has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_bloodmail": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_pools() -> void:
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["1-4", "1-7", "1-9", "2-1", "2-4", "3-3", "4-2", "4-5", "5-3", "5-5"])
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("the modes' normal pools draw it with the other twelve", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 13 and (l as Array).has(ID)))


func test_turns() -> void:
	var r: Array
	for how: String in ["PARRY", "DODGE"]:
		r = turn(LOOSE, [how])
		chk("both cuts can be answered with %s (%s)" % [how, str(r[0])], (r[0] as Array).size() == 2 and int(r[1]) == 0)
	r = turn(FITTING, ["DODGE"])
	chk("the armour can be dodged (%s)" % str(r[0]), (r[0] as Array).size() == 1 and int(r[1]) == 0)
	chk("and cannot be parried", int(turn(FITTING, ["PARRY"])[1]) > 0)
	r = turn(FILLED, ["PARRY", "DODGE", "DODGE"])
	chk("two cuts parried or dodged, the chop dodged (%s)" % str(r[0]), (r[0] as Array).size() == 3 and int(r[1]) == 0)
	chk("the chop can be parried too", int(turn(FILLED, ["PARRY"])[1]) == 0)
	var one: int = int(turn(FITTING, ["NONE"])[1])
	var all: int = int(turn(FILLED, ["NONE"])[1])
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
	var foe: UnitActor = null
	for n: Node in sc.find_children("*", "UnitActor", true, false):
		if not (n as UnitActor).is_player: foe = n as UnitActor
	var g: int = 0
	while f.current_state != BattleFSM.State.PLAYER_DECISION and g < 3000:
		await process_frame
		g += 1
	f.player_max_hp = 9000; f.player_hp = 9000
	var home: float = foe.position.x
	var heard: Dictionary = {}
	root.get_node("EventBus").connect("enemy_passive", func(kind: String, _v: int) -> void: heard[kind] = int(heard.get(kind, 0)) + 1)
	var walk: Vector2 = await _watch(f, foe, FILLED)
	chk("it does not leave its place while the knight of blood fights (%.0f to %.0f px)" % [walk.x - home, walk.y - home], walk.y - walk.x < 40.0)
	chk("the giant cuts twice, then chops (%s)" % str(heard), int(heard.get("blood_great", 0)) == 2 and int(heard.get("blood_chop", 0)) == 1)
	walk = await _watch(f, foe, LOOSE)
	chk("it walks in to throw its arm (%.0f px)" % (home - walk.x), home - walk.x > 100.0)
	chk("and it stands at home afterwards, with both its arms", absf(foe.position.x - home) < 3.0 and _arm_scale(foe) > 0.9)
	sc.queue_free()
	await process_frame


## How large the near arm is drawn now (a part that is away is drawn at 0.001).
func _arm_scale(foe: UnitActor) -> float:
	return absf(foe.rig_view().rig.joint("near_upper").scale.x)


## Plays attack `id` undefended; the smallest and the largest x it stood at.
func _watch(f: BattleFSM, foe: UnitActor, id: String) -> Vector2:
	while f.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
	f.moves.pending = {}
	f.active_attack = f.moves.shaped(f, attack(f, id))
	f.skip_turn()
	var span: Vector2 = Vector2(foe.position.x, foe.position.x)
	for g: int in range(6000):
		await process_frame
		span = Vector2(minf(span.x, foe.position.x), maxf(span.y, foe.position.x))
		if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
	for i: int in range(60): await process_frame
	return span
