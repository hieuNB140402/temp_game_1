extends SceneTree
## Headless tests for King Auremont, The Sleepless King (data/enemies.json "enemy_auremont", approved 2026-12-26), who comes out of Syzareth at the end of 5-5 (SecondLife): his data (six moves,
## an early blow for each, "lateMs"), clips, sheets and points, his Vietnamese, sounds, ARCHIVE page, his turns, the ultimate only under half his life, and the change itself.
##   godot --headless --path . -s tests/test_auremont.gd        (prints AUREMONTTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_auremont"
const RIG: String = "res://assets/sprites/units/enemy_auremont/rig/rig.json"
const FX: String = "res://assets/sprites/vfx/enemy_auremont"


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
		if str((a as Dictionary)["id"]) == "atk_auremont_" + id: return a as Dictionary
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
	root.get_node("SaveManager").set("save_path", "user://auremont_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_words()
	test_place()
	test_turns()
	test_phase()
	test_second_life()
	await test_daylight()
	if fsm != null: fsm.queue_free()
	await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://auremont_test_tmp.dat"))
	print("AUREMONTTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


## His daylight reaches every edge of the field, on a long phone and on a wide screen, in whole pixels.
func test_daylight() -> void:
	var was: Vector2i = root.size
	for s: Vector2i in [Vector2i(1080, 1920), Vector2i(1080, 2520), Vector2i(1800, 1920), Vector2i(2160, 1920)]:
		root.size = s
		await process_frame
		var day := ColorRect.new()
		root.add_child(day)
		FalseDawn.lay(day)
		var cells: Vector2 = (day.material as ShaderMaterial).get_shader_parameter("cells")
		chk("the daylight covers all of %s" % s, Rect2(day.position, day.size).encloses(root.get_visible_rect()) and cells == cells.round() and day.size.is_equal_approx(cells * FalseDawn.PX))
		day.free()
	root.size = was
	await process_frame


func _scenes() -> String:
	var out: String = ""
	for f: String in ["KingReveal", "KingDawn", "FalseDawn"]: out += FileAccess.get_file_as_string("res://scenes/battle/%s.gd" % f)
	return out


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	chk("an SS boss, two phases", str(e["tier"]) == "BOSS" and str(e["rank"]) == "SS" and is_equal_approx(float(e["phase2ThresholdHpRatio"]), 0.5))
	var answers: Dictionary = {"decree": "BBB", "grasp": "BBBB", "tribute": "DDDD", "throne": "DDDDB", "nights": "BDBDDD", "noon": "BBBBBBBBD"}   # B both, D dodge only
	chk("six moves", (e["attacks"] as Array).size() == 6)
	for k: String in answers:
		var got: String = ""
		for h: Variant in attack(k)["hits"]: got += "B" if bool((h as Dictionary)["canParry"]) and bool((h as Dictionary)["canDodge"]) else "D"
		chk("%s is answered %s (%s)" % [k, answers[k], got], got == str(answers[k]))
		chk("%s: a blow not answered is paid 0.1 s after the touch" % k, (attack(k)["hits"] as Array).all(func(h: Variant) -> bool: return int((h as Dictionary).get("lateMs", 0)) == 100))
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
	var raw: String = JSON.stringify(rig) + _scenes() + FileAccess.get_file_as_string("res://data/karma_fx.json")   # his entrance is drawn by the layers "state_<id>_enter"
	var idle: Array = Array(DirAccess.get_directories_at(FX)).filter(func(n: String) -> bool: return not used.has(n) and not raw.contains("/" + n) and not raw.contains("\"" + n + "\""))
	chk("no sheet in his folder is unused %s" % str(idle), idle.is_empty())
	var gold: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary)[ID]["events"] as Dictionary
	var heard: Dictionary = (load("res://autoload/EnemySfx.gd") as GDScript).get_script_constant_map()["PASSIVE_EVENTS"] as Dictionary
	var mute: Array = []
	var bright: Array = []
	for v: Variant in e["attacks"]:   # his molten gold (Task 20.187)
		var hits: Array = (v as Dictionary)["hits"]
		if not (hits[0]["fx"] as Array).any(func(f: Variant) -> bool: return bool((f as Dictionary).get("sky", false))): bright.append(v["id"])
		for h: Variant in hits:
			for f: Variant in (h as Dictionary)["fx"]:
				var ev: String = str((f as Dictionary).get("event", ""))
				if ev != "" and not gold.has(str(heard.get(ev, ""))): mute.append(ev)
	chk("the chapter's black sun leaves the sky for each of his moves %s" % str(bright), bright.is_empty())
	chk("the gold that lands on the hero is heard %s" % str(mute), mute.is_empty())
	var shell: Array = (attack("nights")["hits"][5]["fx"] as Array).filter(func(f: Variant) -> bool: return str((f as Dictionary).get("id", "")).ends_with("nights_shell"))
	chk("only a blow that lands shuts the hero in the two metals", shell.size() == 1 and str(shell[0].get("on", "")) == "HIT")
	chk("the states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))


func test_words() -> void:
	var vi: Dictionary = _json("res://data/i18n/vi_battle.json")
	chk("his moves and title have their Vietnamese", (fsm.enemy_data["attacks"] as Array).all(func(a: Variant) -> bool: return vi.has(str((a as Dictionary)["name"])))
			and str(_json("res://data/i18n/vi_data_b.json").get("The Sleepless King", "")) == "Vị Vua Không Ngủ")
	var entry: Dictionary = (_json("res://data/audio.json")["enemies"] as Dictionary).get(ID, {}) as Dictionary
	var clips: Dictionary = entry.get("clips", {}) as Dictionary
	var silent: Array = []
	for a: Variant in fsm.enemy_data["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]: if not clips.has(str((h as Dictionary)["clip"])): silent.append((h as Dictionary)["clip"])
	chk("every blow, a hit on him, the stagger and the end have sounds %s" % str(silent), silent.is_empty() and ["hurt", "stagger", "recover", "defeated"].all(func(c: String) -> bool: return clips.has(c)))
	chk("his own blows, never the shared knock on the hero", (entry.get("silences", []) as Array).has("hurt") and clips.has("reveal") and clips.has("reveal_shell"))
	var page: Dictionary = ArchiveBook.monster(ID)
	var va: Dictionary = _json("res://data/i18n/vi_archive.json")
	chk("his ARCHIVE page: three parts in both languages, and a portrait", (page.get("parts", []) as Array).size() == 3 and (page["parts"] as Array).all(func(p: Variant) -> bool:
		return va.has(str((p as Dictionary)["title"])) and va.has(str((p as Dictionary)["text"]))) and ResourceLoader.exists("res://assets/sprites/ui/archive/%s.png" % ID))
	for c: Variant in _json("res://data/archive.json")["chronicle"]:
		if str((c as Dictionary).get("stage", "")) == "5-5": chk("the passage of 5-5 tells of the king, in both languages", str((c as Dictionary)["text"]).contains("king") and str(va.get(str((c as Dictionary)["text"]), "")).contains("vị vua"))


func test_place() -> void:
	var where: Array = []
	for v: Variant in _json("res://data/stages.json")["stages"]:
		for n: Variant in (v as Dictionary)["nodes"]:
			var nd: Dictionary = n as Dictionary
			if str((n as Dictionary)["enemyId"] if (n as Dictionary).has("enemyId") else "") == ID: where.append("a node of his own")
			if nd.has("becomes"): where.append([int((v as Dictionary)["chapter"]), int((v as Dictionary)["stage"]), str(nd["enemyId"]), (nd["becomes"] as Dictionary)["enemyId"], float((nd["becomes"] as Dictionary)["hpScale"]), float((nd["becomes"] as Dictionary)["atkScale"])])
	chk("he comes out of Syzareth at 5-5 and nowhere else, x55 / x15 %s" % str(where), where == [[5, 5, "enemy_syzareth", ID, 55.0, 15.0]])
	chk("no mode's pool has him", not FileAccess.get_file_as_string("res://data/modes.json").contains(ID))


func test_turns() -> void:
	for k: String in ["decree", "grasp", "tribute", "throne", "nights", "noon"]:
		var plan: Array = []
		for h: Variant in attack(k)["hits"]: plan.append("PARRY" if bool((h as Dictionary)["canParry"]) else "DODGE")
		var r: Array = turn(k, plan)
		chk("%s answered right costs nothing %s" % [k, str(r)], int(r[1]) == 0 and (r[0] as Array).size() == plan.size())
		chk("%s: parries hold what comes at the hero, and only that" % k, (int(turn(k, ["PARRY"])[1]) > 0) == ("DODGE" in plan))
	chk("The Sun That Never Sets undefended hurts most", int(turn("noon", ["NONE"])[1]) > int(turn("decree", ["NONE"])[1]))


func test_phase() -> void:
	fresh()
	var seen: Array = [{}, {}]
	for i: int in 300:
		for p: int in 2: (seen[p] as Dictionary)[str(CombatFormula.roll_weighted_attack(fsm.enemy_data["attacks"], p + 1)["id"])] = true
	chk("above half his life five moves, never the ultimate; under it all six", (seen[0] as Dictionary).size() == 5 and not (seen[0] as Dictionary).has("atk_auremont_noon") and (seen[1] as Dictionary).size() == 6)


## Syzareth falls: the fight goes on against the king with a full bar, the hero gets 30% back, and a fight tried again begins with Syzareth.
func test_second_life() -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new(); fsm.auto_process = false; root.add_child(fsm)
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 5, 5) as Dictionary
	var node: Dictionary = ((st["nodes"] as Array).filter(func(n: Variant) -> bool: return (n as Dictionary).has("becomes"))[0] as Dictionary)
	var kept: String = JSON.stringify(node)
	fsm.start_expedition_node("hero_aldric_veyr", st, node, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	chk("the fight begins with Syzareth", str(fsm.enemy_data["id"]) == "enemy_syzareth" and SecondLife.first(fsm) == "enemy_syzareth")
	var syz_atk: float = fsm.enemy_atk_scale
	fsm.enemy_hp = 1; fsm.enemy_shield = 0; fsm.player_max_hp = 1000; fsm.player_hp = 100
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	var guard: int = 0
	while str(fsm.enemy_data["id"]) != ID and guard < 2000: fsm.step_combat(10); guard += 1
	chk("the king stands there, his bar full", str(fsm.enemy_data["id"]) == ID and fsm.enemy_hp == fsm.enemy_max_hp and fsm.enemy_max_hp > 30000)
	chk("the hero has 30%% back (%d)" % fsm.player_hp, fsm.player_hp >= 400 and fsm.player_hp <= 420)
	chk("his blows are x15 where Syzareth's were x16.5", is_equal_approx(fsm.enemy_atk_scale, syz_atk * 15.0 / 16.5))
	chk("not won yet, and the hero has the turn", fsm.is_player_turn and fsm.current_state != BattleFSM.State.BATTLE_VICTORY)
	chk("the stage's own node is not touched, another try begins with Syzareth", JSON.stringify(node) == kept and SecondLife.first(fsm) == "enemy_syzareth")
	chk("met: his ARCHIVE page is open", ArchiveBook.is_met(ID))
	guard = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 2000: fsm.step_combat(10); guard += 1
	fsm.enemy_hp = 1; fsm.enemy_shield = 0
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	guard = 0
	while fsm.current_state != BattleFSM.State.BATTLE_VICTORY and guard < 2000: fsm.step_combat(10); guard += 1
	chk("the king falls: the fight is won", fsm.current_state == BattleFSM.State.BATTLE_VICTORY)
