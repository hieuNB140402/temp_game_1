extends SceneTree
## Headless tests for the Eclipsed Knight (data/enemies.json "enemy_eclipsed_knight", approved 2026-12-24): a normal B enemy, the man who stood on Aldric's left, with a dead sun where his face
## was. His data (stats from a sim, three attacks, which hits can only be dodged), clips, sheets and points, his Vietnamese, his sounds, his ARCHIVE page, his place (the first
## normal fight of every stage of chapter 5, and one of the seven in every mode's NORMAL pool), real enemy turns, and in a real battle scene his Eclipse Fall: he throws from his place, leaps only for the last blow, the sky is dark
## without Veyrath's wings in it (no "skyWings"), his own sun is gone while the sword wears it, and he is home with it afterwards.
##   godot --headless --fixed-fps 60 --path . -s tests/test_eclipsed.gd        (prints ECLIPSEDTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_eclipsed_knight"
const CUTS: String = "atk_eclipsed_vanguard"
const CLAW: String = "atk_eclipsed_claw"
const FALL: String = "atk_eclipsed_fall"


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
	root.get_node("SaveManager").set("save_path", "user://eclipsed_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_pools()
	test_turns()
	if fsm != null: fsm.queue_free()
	await test_scene()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://eclipsed_test_tmp.dat"))
	print("ECLIPSEDTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _json(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal B enemy, 250 / 38 / 12 / Break 90", str(e.get("tier", "")) == "NORMAL" and str(e.get("rank", "")) == "B" and int(bs["maxHp"]) == 250
			and int(bs["attack"]) == 38 and int(bs["defense"]) == 12 and int(bs["maxBreakGauge"]) == 90)
	chk("three attacks", (e["attacks"] as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"])) == [CUTS, CLAW, FALL])
	var rig: Dictionary = _json("res://assets/sprites/units/enemy_eclipsed_knight/rig/rig.json")
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var mults: Array = []
	var parry: Array = []
	var ok_all: Array = [true, true, true]   # clips, sheets, points
	var used: Dictionary = {}
	for a: Variant in e["attacks"]:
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
	chk("multipliers 0.5 + 0.7, 0.6 + 0.7, 0.4 + 0.4 + 1.0", mults == [0.5, 0.7, 0.6, 0.7, 0.4, 0.4, 1.0])
	chk("the claw and the last blow can only be dodged, the rest parried too", parry == [true, true, false, true, true, true, false])
	chk("every hit has a clip with a hit time and can be dodged", ok_all[0])
	chk("every effect sheet and rig point exists", ok_all[1] and ok_all[2])
	var wounds: Array = ["van_gash", "van_through", "van_nails", "claw_rend", "claw_out", "fall_gash"]   # Task 20.183: torn into the hero, so never shown when he parries or dodges
	var only_hit: bool = wounds.all(func(n: String) -> bool: return used.has(n))
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			for f: Variant in (h as Dictionary)["fx"]:
				if str((f as Dictionary).get("id", "")).get_file() in wounds: only_hit = only_hit and str((f as Dictionary).get("on", "")) == "HIT"
	chk("his six wounds show on a hit only", only_hit)
	for l: Variant in (rig.get("loops", []) as Array) + (rig.get("fx_loops", []) as Array):
		if l is Dictionary: used[str((l as Dictionary).get("sheet", "")).get_file()] = true
	var raw: String = JSON.stringify(rig) + FileAccess.get_file_as_string("res://data/karma_fx.json")   # there: how he comes in
	var idle_sheets: Array = Array(DirAccess.get_directories_at("res://assets/sprites/vfx/enemy_eclipsed_knight")).filter(func(n: String) -> bool: return not used.has(n) and not raw.contains(n))
	chk("no sheet in his folder is unused (FxWarm opens them all) %s" % str(idle_sheets), idle_sheets.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("a tenth smaller than the other enemies: display 0.745", is_equal_approx(float(rig.get("display", 0.0)), 0.745))
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his name and moves have their Vietnamese", vi.has("Vanguard Cut and Pierce") and vi.has("Lightswallow Claw") and vi.has("Eclipse Fall") and _json("res://data/i18n/vi_data_b.json").has("Eclipsed Knight"))
	var snd: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	chk("every attack clip and the death have sounds, the stagger too", ["atk_vanguard_1", "atk_vanguard_2", "atk_claw_1", "atk_claw_2", "atk_eclipse_1", "atk_eclipse_2", "atk_eclipse_3", "defeated"].all(
			func(c: String) -> bool: return (snd.get("clips", {}) as Dictionary).has(c)) and (snd.get("clips", {}) as Dictionary).has("stagger"))
	var page: Dictionary = ArchiveBook.monster(ID)
	chk("his ARCHIVE page: three parts, all in Vietnamese, and a portrait", (page.get("parts", []) as Array).size() == 3 and (page["parts"] as Array).all(func(p: Variant) -> bool:
		return _json("res://data/i18n/vi_archive.json").has(str((p as Dictionary)["title"])) and _json("res://data/i18n/vi_archive.json").has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))


## The stages of the campaign he stands in (data/stages.json, written by tools/sim/stage_foes.py).
func _places() -> Array:
	var out: Array = []
	for st: Dictionary in root.get_node("DataManager").call("get_all_stages"):
		for n: Dictionary in st["nodes"]: if str(n.get("enemyId", "")) == "enemy_eclipsed_knight": out.append("%d-%d" % [int(st["chapter"]), int(st["stage"])])
	return out


func test_pools() -> void:
	var places: Array = _places()
	chk("the campaign fields him where the table says %s" % str(places), places == ["5-2", "5-5"])
	var modes: Dictionary = _json("res://data/modes.json")
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	chk("the modes' normal pools draw him with the other twelve", lists.size() == 5 and lists.all(func(l: Variant) -> bool: return (l as Array).size() == 13 and (l as Array).has(ID)))


func _all(r: Array, n: int, what: String) -> bool:
	return (r[0] as Array).size() == n and (r[0] as Array).all(func(x: Variant) -> bool: return str(x).ends_with(what))


func test_turns() -> void:
	var r: Array = turn(CUTS, ["PARRY"])
	chk("both cuts can be parried (%s)" % str(r[0]), _all(r, 2, "PARRY") and int(r[1]) == 0)
	r = turn(CUTS, ["DODGE"])
	chk("or dodged", _all(r, 2, "DODGE") and int(r[1]) == 0)
	r = turn(CLAW, ["DODGE", "PARRY"])
	chk("the claw dodged, the thrust parried (%s)" % str(r[0]), (r[0] as Array).size() == 2 and int(r[1]) == 0)
	chk("the claw cannot be parried", int(turn(CLAW, ["PARRY"])[1]) > 0)
	r = turn(FALL, ["PARRY", "PARRY", "DODGE"])
	chk("two blades of fire parried, the fall dodged (%s)" % str(r[0]), (r[0] as Array).size() == 3 and int(r[1]) == 0)
	chk("the fall cannot be parried", int(turn(FALL, ["PARRY"])[1]) > 0)
	var c: int = int(turn(CUTS, ["NONE"])[1])
	var f: int = int(turn(FALL, ["NONE"])[1])
	chk("undefended, the fall hurts more than the cuts (%d > %d)" % [f, c], c > 0 and f > c)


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
	while (f.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.of(him) != null) and g < 3000:   # he comes in first, and no turn is taken before that
		await process_frame
		g += 1
	f.player_max_hp = 9000; f.player_hp = 9000
	var home: float = him.position.x
	f.moves.pending = {}
	f.active_attack = f.moves.shaped(f, attack(f, FALL))
	f.skip_turn()
	var sky: Node = sc.find_children("*", "VeyrathNightfallHud", true, false)[0]
	var early: float = 0.0
	var far: float = 0.0
	var small: float = 9.0
	var big: float = 0.0
	var foreign: bool = false
	g = 0
	while g < 6000:
		await process_frame
		g += 1
		var off: float = absf(him.position.x - home)
		if f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and f.hit_index < 2: early = maxf(early, off)
		far = maxf(far, off)
		var sun: Node2D = him.rig_view().rig.joint("sun")
		if sun != null: small = minf(small, absf(sun.scale.x)); big = maxf(big, absf(sun.scale.x))
		foreign = foreign or is_instance_valid(sky.get("_sun"))
		if f.current_state == BattleFSM.State.PLAYER_DECISION and g > 10: break
	for i: int in range(60): await process_frame
	chk("he throws the two blades from his place (%.0f px)" % early, early < 40.0)
	chk("and leaps for the last blow (%.0f px)" % far, far > 150.0)
	chk("then stands at home again", absf(him.position.x - home) < 3.0)
	chk("his own sun swells, then goes into the sword (scale %.2f to %.2f)" % [small, big], big > 1.4 and small < 0.1)
	chk("his eyes node is in the tree though he has no head (left without a parent it leaked)", him.rig_view().rig.efx._eyes.is_inside_tree())
	chk("no sun of Veyrath in his dark sky", not foreign)
	sc.queue_free()
	await process_frame
