extends SceneTree
## Headless tests for the Welltaster (data/enemies.json "enemy_welltaster", approved 2026-12-26): a normal B enemy, the man who drank first from the village well. His data (stats from a sim, three
## attacks, every hit parried or dodged), clips, sheets and points, his Vietnamese, sounds, ARCHIVE page, his places (the normal nodes of chapters 2 and 3 and the modes' NORMAL pools), real enemy
## turns, and in a real battle scene: A Sip carries him to the hero, The Well Rope and The Bottom of the Well are done from where he hangs, his drawn tail takes the place of the rig's, and he goes home.
##   godot --headless --fixed-fps 60 --path . -s tests/test_welltaster.gd        (prints WELLTASTERTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_welltaster"
const SIP: String = "atk_welltaster_sip"
const ROPE: String = "atk_welltaster_rope"
const WELL: String = "atk_welltaster_well"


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
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 2, 3)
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
	root.get_node("SaveManager").set("save_path", "user://welltaster_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_words()
	test_pools()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_scene()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://welltaster_test_tmp.dat"))
	print("WELLTASTERTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 250 / 36 / 12 / Break 120", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 250
			and int(bs["attack"]) == 36 and int(bs["defense"]) == 12 and int(bs["maxBreakGauge"]) == 120)
	chk("three attacks", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [SIP, ROPE, WELL])
	var named: Dictionary = (load("res://autoload/EnemySfx.gd") as GDScript).get_script_constant_map()["PASSIVE_EVENTS"] as Dictionary   # by path: the autoloads are not there yet when a test is compiled
	var struck: Array = (e["attacks"] as Array).map(func(a: Variant) -> bool: return ((a as Dictionary)["hits"] as Array).all(func(h: Variant) -> bool:
		return ((h as Dictionary)["fx"] as Array).any(func(r: Variant) -> bool: return str((r as Dictionary).get("on", "")) == "HIT" and named.has(str((r as Dictionary).get("event", ""))))))
	chk("every blow that lands is heard on the hero (%s)" % str(struck), struck == [true, true, true])
	var rig: Dictionary = _json("res://assets/sprites/units/%s/rig/rig.json" % ID)
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var mults: Array = []
	var both: bool = true
	var parry: Array = []
	var slow: bool = true
	var clips_ok: bool = true
	var sheets_ok: bool = true
	var points_ok: bool = true
	for a: Variant in e["attacks"]:
		var before: int = 0
		for h: Variant in (a as Dictionary)["hits"]:
			var hit: Dictionary = h as Dictionary
			mults.append(float(hit["damageMultiplier"]))
			both = both and bool(hit["canDodge"]); parry.append(bool(hit["canParry"]))
			slow = slow and int(hit["impactTimeMs"]) - before >= (900 if before == 0 else 600)
			before = int(hit["impactTimeMs"])
			clips_ok = clips_ok and (anims.get(str(hit.get("clip", "")), {}) as Dictionary).has("hit")
			for f: Variant in hit["fx"]:
				var fx: Dictionary = f as Dictionary
				if fx.has("id"): sheets_ok = sheets_ok and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): points_ok = points_ok and (str(fx["at"]).begins_with("hero_") or str(fx["at"]) == "base" or pts.has(str(fx["at"])))
	chk("multipliers 0.7 + 0.9, 0.7 + 0.9, 0.55 + 0.55 + 1.0 %s" % str(mults), mults == [0.7, 0.9, 0.7, 0.9, 0.55, 0.55, 1.0])
	chk("every hit can be dodged", both)
	chk("the water out of the well under him can only be dodged, the rest parried too", parry == [true, true, true, true, true, true, false])
	chk("no first blow before 0.9 s, 0.6 s and more between two", slow)
	chk("every clip has a hit time", clips_ok)
	chk("every effect sheet and rig point exists", sheets_ok and points_ok)
	var raw: String = JSON.stringify(rig) + JSON.stringify(e) + FileAccess.get_file_as_string("res://data/karma_fx.json")
	var idle_sheets: Array = Array(DirAccess.get_directories_at("res://assets/sprites/vfx/" + ID)).filter(func(n: String) -> bool: return not raw.contains(n))
	chk("no sheet in its folder is unused (FxWarm opens them all) %s" % str(idle_sheets), idle_sheets.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated", "enter"].all(func(n: String) -> bool: return anims.has(n)))
	chk("the owner's 128 grid: display 0.8271, a 4 px grid, the whole figure on it", is_equal_approx(float(rig.get("display", 0.0)), 0.8271) and int(rig.get("grid", 0)) == 4 and bool(rig.get("snap", false)))
	chk("he climbs out of a well that stands there already, 1.6 s (approved)", absf(float((anims["enter"] as Dictionary)["duration"]) - 1.62) < 0.01 and (rig["enter"] as Dictionary).has("pit") and (rig["enter"] as Dictionary).has("still"))


func test_words() -> void:
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his name and moves have their Vietnamese", vi.has("A Sip") and vi.has("The Well Rope") and vi.has("The Bottom of the Well") and _json("res://data/i18n/vi_data_b.json").has("Welltaster"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	var clips: Dictionary = snd.get("clips", {}) as Dictionary
	chk("every clip but the still ones has sounds", ["enter", "atk_sip_1", "atk_sip_2", "atk_rope_1", "atk_rope_2", "atk_well_1", "atk_well_2", "atk_well_3", "hurt", "hurt_stunned", "stagger", "recover", "defeated"].all(func(n: String) -> bool: return clips.has(n)))
	var table: Dictionary = _json("res://data/i18n/vi_archive.json")
	var parts: Array = (ArchiveBook.monster(ID) as Dictionary).get("parts", []) as Array
	chk("his ARCHIVE page: three parts, all in Vietnamese, and a portrait", parts.size() == 3 and parts.all(func(p: Variant) -> bool:
		return table.has(str((p as Dictionary)["title"])) and table.has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_welltaster": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_pools() -> void:
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["2-1", "2-4", "3-2", "3-5", "4-3"])
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("the modes' normal pools draw it with the other twelve", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 13 and (l as Array).has(ID)))


func test_turns() -> void:
	var r: Array
	for id: String in [SIP, ROPE, WELL]:
		for how: String in ["DODGE"] if id == WELL else ["PARRY", "DODGE"]:
			r = turn(id, [how])
			chk("%s can be answered with %s (%s)" % [id, how, str(r[0])], (r[0] as Array).size() == (3 if id == WELL else 2) and int(r[1]) == 0)
		if id == WELL: chk("%s: parries alone do not hold it" % id, int(turn(id, ["PARRY"])[1]) > 0)
		chk("%s hurts when nothing is done" % id, int(turn(id, ["NONE"])[1]) > 0)


func test_scene() -> void:
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 2, 1)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = ID
	em.set("node_index", 0)
	em.set("contract_prompted_for_node", 0)
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	current_scene = sc
	for i: int in range(30): await process_frame
	var f: BattleFSM = sc.find_children("*", "BattleFSM", true, false)[0] as BattleFSM
	var foe: UnitActor = null
	var hero: UnitActor = null
	for n: Node in sc.find_children("*", "UnitActor", true, false):
		if (n as UnitActor).is_player: hero = n as UnitActor
		else: foe = n as UnitActor
	var g: int = 0
	while f.current_state != BattleFSM.State.PLAYER_DECISION and g < 3000:
		await process_frame
		g += 1
	while UnitEntrance.of(foe) != null or UnitEntrance.of(hero) != null: await process_frame
	f.player_max_hp = 9000; f.player_hp = 9000
	var home: float = foe.position.x
	for id: String in [ROPE, WELL]:
		var stay: Vector2 = await _watch(f, foe, id)
		chk("%s from his own place (%.0f to %.0f px)" % [id, stay.x - home, stay.y - home], stay.y - stay.x < 40.0)
	for how: String in ["NONE", "PARRY"]:
		var walk: Vector2 = await _watch(f, foe, SIP, how)
		chk("A Sip takes him to the hero (%.0f px) and stops in front of him (%.0f px short, %s)" % [home - walk.x, walk.x - hero.position.x, how], home - walk.x > 100.0 and walk.x - hero.position.x > 100.0)
		chk("and he is at home afterwards (%s)" % how, absf(foe.position.x - home) < 3.0)
	chk("his own tail is back after The Well Rope", _tail_gone("atk_rope_1", 0.0) == false and _tail_gone("atk_rope_1", 1.4) and not _tail_gone("atk_rope_2", 99.0))
	sc.queue_free()
	await process_frame


## Plays attack `id`, answered with `how` as the first blow lands; the smallest and the largest x it stood at.
func _watch(f: BattleFSM, foe: UnitActor, id: String, how: String = "NONE") -> Vector2:
	while f.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
	f.moves.pending = {}
	f.active_attack = f.moves.shaped(f, attack(f, id))
	f.skip_turn()
	var span: Vector2 = Vector2(foe.position.x, foe.position.x)
	for g: int in range(6000):
		await process_frame
		if how != "NONE" and f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and f._state_elapsed_ms >= int(((f.active_attack["hits"] as Array)[f.hit_index] as Dictionary)["impactTimeMs"]) - 20:
			f.submit_defense_tap(how); how = "NONE"
		span = Vector2(minf(span.x, foe.position.x), maxf(span.y, foe.position.x))
		if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
	for i: int in range(60): await process_frame
	return span


## The rig's tail is put away (scaled to almost nothing) in clip `clip` at t: a drawn film shows it longer meanwhile.
func _tail_gone(clip: String, t: float) -> bool:
	var rig: Dictionary = _json("res://assets/sprites/units/%s/rig/rig.json" % ID)
	var size: float = 1.0
	for tr: Variant in ((rig["anims"] as Dictionary)[clip] as Dictionary)["tracks"]:
		if str((tr as Dictionary)["part"]) != "tail_00": continue
		for k: Variant in (tr as Dictionary)["keys"]:
			if float((k as Array)[0]) <= t: size = float((k as Array)[4])
	return size < 0.1
