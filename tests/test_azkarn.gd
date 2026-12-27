extends SceneTree
## Headless tests for Azkarn, Keeper of the Dead Hour (data/enemies.json "enemy_azkarn", approved 2026-12-25), the boss of 4-5: his data (stats from a sim, five attacks, the last blow of
## four of them only dodged), clips, sheets and points, his Vietnamese, sounds, ARCHIVE page and place, his turns, the Ninetieth Beat at half his life, and the Bounty that fields him after 4-5.
##   godot --headless --path . -s tests/test_azkarn.gd        (prints AZKARNTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_azkarn"
const RIG: String = "res://assets/sprites/units/enemy_azkarn/rig/rig.json"
const FX: String = "res://assets/sprites/vfx/enemy_azkarn"


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func _json(path: String) -> Dictionary: return JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary


func fresh() -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node("hero_hellfire_samurai", root.get_node("DataManager").call("get_stage", 1, 4), {"enemyId": ID, "role": "BOSS"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.karma.shield = 0
	fsm.player_max_hp = 9000; fsm.player_hp = 9000


func attack(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary)["id"]) == "atk_azkarn_" + id: return a as Dictionary
	return {}


## One enemy turn of attack `id`; plan[i] = "NONE", "PARRY" or "DODGE" for hit i. Returns [results, hp lost].
func turn(id: String, plan: Array) -> Array:
	fresh()
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, attack(id))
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
	root.get_node("SaveManager").set("save_path", "user://azkarn_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_words()
	test_place()
	test_turns()
	test_phase()
	if fsm != null: fsm.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://azkarn_test_tmp.dat"))
	print("AZKARNTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("an S boss, 816 / 52 / 24 / Break 200, two phases", str(e["tier"]) == "BOSS" and str(e["rank"]) == "S" and int(bs["maxHp"]) == 816 and int(bs["attack"]) == 52
			and int(bs["defense"]) == 24 and int(bs["maxBreakGauge"]) == 200 and is_equal_approx(float(e["phase2ThresholdHpRatio"]), 0.5))
	var mults: Dictionary = {"miss": [0.55, 0.68], "wind": [0.42, 0.48, 0.72], "frost": [0.34, 0.34, 0.36, 0.7], "lamps": [0.36, 0.36, 0.38, 0.75], "ninety": [0.28, 0.28, 0.3, 0.3, 0.32, 0.85]}
	chk("five attacks", (e["attacks"] as Array).size() == 5)
	chk("their multipliers", mults.keys().all(func(k: String) -> bool: return (attack(k)["hits"] as Array).map(func(h: Variant) -> float: return float((h as Dictionary)["damageMultiplier"])) == mults[k]))
	var answers: Dictionary = {"miss": "BB", "wind": "BDD", "frost": "BBBB", "lamps": "BBBB", "ninety": "BBBBBB"}   # B both, D dodge only
	for k: String in answers:
		var got: String = ""
		for h: Variant in attack(k)["hits"]: got += "B" if bool((h as Dictionary)["canParry"]) and bool((h as Dictionary)["canDodge"]) else "D"
		chk("%s is answered %s" % [k, answers[k]], got == str(answers[k]))
	var rig: Dictionary = _json(RIG)
	var anims: Dictionary = rig["anims"] as Dictionary
	var pts: Dictionary = rig.get("fx_points", {}) as Dictionary
	var good: Array = [true, true, true]
	var used: Dictionary = {}
	for a: Variant in e["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			good[0] = good[0] and (anims.get(str((h as Dictionary)["clip"]), {}) as Dictionary).has("hit")
			for f: Variant in (h as Dictionary)["fx"]:
				var fx: Dictionary = f as Dictionary
				if fx.has("id"):
					used[str(fx["id"]).get_file()] = true
					good[1] = good[1] and FileAccess.file_exists(str(fx["id"]) + "/sheet.json")
				if fx.has("at"): good[2] = good[2] and (str(fx["at"]).begins_with("hero_") or pts.has(str(fx["at"])))
	chk("every hit has a clip with a hit time, every sheet and point exists", good[0] and good[1] and good[2])
	var raw: String = JSON.stringify(rig) + FileAccess.get_file_as_string("res://data/karma_fx.json")   # his entrance is drawn by the layers "state_<id>_enter"
	var idle: Array = Array(DirAccess.get_directories_at(FX)).filter(func(n: String) -> bool: return not used.has(n) and not raw.contains("/" + n))
	chk("no sheet in his folder is unused %s" % str(idle), idle.is_empty())
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))


func test_words() -> void:
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his moves and title have their Vietnamese", (fsm.enemy_data["attacks"] as Array).all(func(a: Variant) -> bool: return vi.has(str((a as Dictionary)["name"])))
			and str(_json("res://data/i18n/vi_data_b.json").get("Keeper of the Dead Hour", "")) == "Người Giữ Giờ Chết")
	var entry: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	var clips: Dictionary = entry.get("clips", {}) as Dictionary
	var silent: Array = []
	for a: Variant in fsm.enemy_data["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]: if not clips.has(str((h as Dictionary)["clip"])): silent.append((h as Dictionary)["clip"])
	chk("every blow, a hit on him, the stagger and the end have sounds %s" % str(silent), silent.is_empty() and ["hurt", "stagger", "recover", "defeated"].all(func(c: String) -> bool: return clips.has(c)))
	chk("his own blows, never the shared knock on the hero", (entry.get("silences", []) as Array).has("hurt"))
	var page: Dictionary = ArchiveBook.monster(ID)
	var va: Dictionary = _json("res://data/i18n/vi_archive.json")
	chk("his ARCHIVE page: three parts in both languages, and a portrait", (page.get("parts", []) as Array).size() == 3 and (page["parts"] as Array).all(func(p: Variant) -> bool:
		return va.has(str((p as Dictionary)["title"])) and va.has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))
	for c: Variant in _json("res://data/archive.json")["chronicle"]:
		if str((c as Dictionary).get("stage", "")) == "4-5": chk("the passage of 4-5 has him in it, in both languages", str((c as Dictionary)["text"]).contains("Azkarn") and str(va.get(str((c as Dictionary)["text"]), "")).contains("Azkarn"))


func test_place() -> void:
	var where: Array = []
	for v: Variant in _json("res://data/stages.json")["stages"]:
		for n: Variant in (v as Dictionary)["nodes"]:
			var nd: Dictionary = n as Dictionary
			if str((n as Dictionary)["enemyId"] if (n as Dictionary).has("enemyId") else "") == ID: where.append([int((v as Dictionary)["chapter"]), int((v as Dictionary)["stage"]), str(nd["role"]), float(nd["hpScale"]), float(nd["atkScale"])])
	chk("he ends 4-5 and stands nowhere else, x44 / x9.35 %s" % str(where), where == [[4, 5, "BOSS", 44.0, 9.35]])
	var dm: Node = root.get_node("DataManager")
	var mult: float = 0.0
	for l: Variant in BountyRun.cfg()["late"]: if str((l as Dictionary)["enemyId"]) == ID: mult = float((l as Dictionary)["statScale"])
	var met: int = 0; var early: int = 0; var wrong: int = 0; var both: int = 0
	for d: int in 120:
		for b: Dictionary in BountyRun.board("az%d" % d, dm.call("get_stage", 4, 4)): if str(b["enemyId"]) == ID: early += 1
		var last: Array = BountyRun.board("az%d" % d, dm.call("get_stage", 5, 5)).filter(func(b: Dictionary) -> bool: return str(b["enemyId"]) in [ID, "enemy_syzareth"])
		if last.size() > 1: both += 1
		for b: Dictionary in BountyRun.board("az%d" % d, dm.call("get_stage", 4, 5)):
			if str(b["enemyId"]) != ID: continue
			met += 1
			if str(b["tier"]) != "HARD" or not is_equal_approx(float(b["hpScale"]), snappedf(44.0 * mult, 0.01)) or (b["conditions"] as Array).size() != 2: wrong += 1
			for c: Variant in b["conditions"]: if str((c as Dictionary)["id"]) in ["parry_only", "turns", "hits"]: wrong += 1
	chk("Bounty: about a quarter of the days, only after 4-5 (%d of 120)" % met, met > 15 and met < 48 and early == 0)
	chk("Bounty: the Hard one, at his strength there, with two conditions he leaves room for", wrong == 0)
	chk("Bounty: never he and Syzareth on one day", both == 0)


func test_turns() -> void:
	for k: String in ["miss", "wind", "frost", "lamps", "ninety"]:
		var n: int = (attack(k)["hits"] as Array).size()
		var plan: Array = []
		for h: Variant in attack(k)["hits"]: plan.append("PARRY" if bool((h as Dictionary)["canParry"]) else "DODGE")
		var r: Array = turn(k, plan)
		chk("%s answered right costs nothing %s" % [k, str(r)], int(r[1]) == 0 and (r[0] as Array).size() == n)
		chk("%s: parries hold what comes at the hero, not the threads that hold him" % k, (int(turn(k, ["PARRY"])[1]) > 0) == ("DODGE" in plan))
	chk("the Ninetieth Beat undefended hurts", int(turn("ninety", ["NONE"])[1]) > int(turn("miss", ["NONE"])[1]))


func test_phase() -> void:
	fresh()
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	var seen: Dictionary = {}
	for i: int in 200: seen[str(CombatFormula.roll_weighted_attack(fsm.enemy_data["attacks"], 1)["id"]).trim_prefix("atk_azkarn_")] = true
	chk("above half his life he rolls four moves, never the Ninetieth Beat", seen.size() == 4 and not seen.has("ninety"))
	fsm.enemy_hp = int(fsm.enemy_max_hp * 0.5) + 1
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH and guard < 2000: fsm.step_combat(10); guard += 1
	chk("half his life: the Ninetieth Beat comes next", fsm.enemy_phase == 2 and str(fsm.active_attack["id"]) == "atk_azkarn_ninety")
