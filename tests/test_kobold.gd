extends SceneTree
## Headless tests for the Kobold Mage (data/enemies.json "enemy_kobold_mage", approved 2026-12-20): a normal enemy that fires from where
## it stands, from the owner's 64x64 kit at the hero's x1.5. His data (stats, two attacks, multipliers, which hits can be parried, his
## clips with hit times, the fireballs flying as projectiles, the kit's states, the eye overlays and the staff's flame), his place (he
## takes over the Obsidian Arbalest's 8 normal nodes, each drawing him or the Gargoyle; the Arbalest is gone from the data, its 4 elite
## nodes draw Malvok or Vaelor, the modes list him in its place) and real enemy turns (the fireball lands or is parried, the volley's
## three shots land, the last one cannot be parried, all three can be dodged).
##   godot --headless --path . -s tests/test_kobold.gd        (prints KOBOLDTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const ID: String = "enemy_kobold_mage"
const GONE: String = "enemy_obsidian_arbalest"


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


func attack(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id: return a as Dictionary
	return {}


## One enemy turn of attack `id`; plan[i] = "NONE", "PARRY" or "DODGE" for hit i. Returns [results, hp lost].
func turn(id: String, plan: Array) -> Array:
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
	root.get_node("SaveManager").set("save_path", "user://kobold_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_placement()
	test_turns()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://kobold_test_tmp.dat"))
	print("KOBOLDTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var e: Dictionary = fsm.enemy_data
	var bs: Dictionary = e["baseStats"] as Dictionary
	chk("a normal enemy, 220 / 42 / 10 / Break 100", str(e.get("tier", "")) == "NORMAL" and int(bs["maxHp"]) == 220 and int(bs["attack"]) == 42
			and int(bs["defense"]) == 10 and int(bs["maxBreakGauge"]) == 100)
	var ids: Array = (e.get("attacks", []) as Array).map(func(a: Variant) -> String: return str((a as Dictionary)["id"]))
	chk("two attacks: the fireball and the volley", ids == ["atk_kobold_fireball", "atk_kobold_volley"])
	var mults: Array = []
	var parry: Array = []
	var dodge_all: bool = true
	var flying: int = 0
	for a: Variant in e["attacks"]:
		chk("%s: he stays where he is" % (a as Dictionary)["id"], str((a as Dictionary).get("approach", "")) == "none")
		for h: Variant in (a as Dictionary)["hits"]:
			mults.append(float((h as Dictionary)["damageMultiplier"]))
			parry.append(bool((h as Dictionary)["canParry"]))
			if not bool((h as Dictionary)["canDodge"]): dodge_all = false
			if ((h as Dictionary).get("fx", []) as Array).any(func(f: Variant) -> bool: return str((f as Dictionary).get("to", "")) == "hero_chest"): flying += 1
	chk("multipliers 1.0 / 0.6 + 0.6 + 1.0", mults == [1.0, 0.6, 0.6, 1.0])
	chk("the volley's big last shot cannot be parried", parry == [true, true, true, false])
	chk("every hit can be dodged", dodge_all)
	chk("every hit's fireball flies to the hero", flying == 4)
	var rig: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/enemy_kobold_mage/rig/rig.json")) as Dictionary
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	for c: String in ["atk_kfire_1", "atk_kvolley_1"]:
		chk("%s has a hit time" % c, anims.has(c) and (anims[c] as Dictionary).has("hit"))
	chk("the kit's states are there", ["idle", "hurt", "stagger", "stunned", "hurt_stunned", "recover", "defeated"].all(func(n: String) -> bool: return anims.has(n)))
	chk("the hero's pixel size: 6 rig px an art pixel at 0.8271", int(rig.get("grid", 0)) == 6 and is_equal_approx(float(rig.get("display", 0.0)), 0.8271))
	chk("the four eye overlays start hidden", (rig.get("hidden", []) as Array) == ["eye_blink", "eye_hurt", "eye_stun", "eye_dead"])
	var params: Array = (rig.get("loops", []) as Array).map(func(l: Variant) -> String: return str((l as Dictionary)["param"]))
	chk("the staff's flame and its charged look are sheet loops", params.has("flame") and params.has("charge"))
	chk("the sky point for the orb", (rig.get("fx_points", {}) as Dictionary).has("sky"))
	chk("the flame burns in his idle and goes out as he dies",
		float((((anims["idle"] as Dictionary)["fx"] as Dictionary)["flame"] as Array)[0][1]) > 0.5
		and float(((((anims["defeated"] as Dictionary)["fx"] as Dictionary)["flame"] as Array).back() as Array)[1]) < 0.5)


func test_placement() -> void:
	var dm: Node = root.get_node("DataManager")
	chk("the Obsidian Arbalest is gone from the data", (dm.call("get_enemy", GONE) as Dictionary).is_empty())
	var his: int = 0
	var gone_refs: int = 0
	var elite_pairs: int = 0
	for v: Variant in dm.call("get_all_stages") as Array:
		var st: Dictionary = v as Dictionary
		if JSON.stringify(st).contains(GONE): gone_refs += 1
		for n: Variant in st.get("nodes", []):
			var nd: Dictionary = n as Dictionary
			if str(nd.get("role", "")) == "NORMAL" and str(nd.get("enemyId", "")) == ID and nd.get("enemyPool", []) == [ID, "enemy_gargoyle"]: his += 1
			if [[2, 2], [2, 4], [3, 2], [3, 4]].has([int(st.get("chapter", 0)), int(st.get("stage", 0))]) and str(nd.get("role", "")) == "ELITE" \
					and nd.get("enemyPool", []) == ["enemy_malvok", "enemy_vaelor"]:
				elite_pairs += 1
	chk("he holds the Arbalest's 8 normal nodes, each drawing him or the Gargoyle (%d)" % his, his == 8)
	chk("no stage names the Arbalest (%d)" % gone_refs, gone_refs == 0)
	chk("its elite nodes at 2-2, 2-4, 3-2, 3-4 draw Malvok or Vaelor (%d)" % elite_pairs, elite_pairs == 4)
	var modes_text: String = FileAccess.get_file_as_string("res://data/modes.json")
	chk("no mode names the Arbalest", not modes_text.contains(GONE))
	var modes: Dictionary = JSON.parse_string(modes_text) as Dictionary
	var lists: Array = [modes["trial"]["pools"]["NORMAL"], modes["abyss"]["pools"]["NORMAL"]]
	for t: Variant in modes["treasure"]["tiers"]: lists.append((t as Dictionary)["pools"]["NORMAL"])
	var listed: int = lists.filter(func(l: Variant) -> bool: return (l as Array).has(ID)).size()
	chk("the modes' normal pools list him in the Arbalest's place (%d lists)" % listed, listed == 4)
	var em: Node = root.get_node("ExpeditionManager")
	var seen: int = 0
	var tries: int = 0
	for i: int in range(60):
		em.call("start_stage_expedition", 1, 4)
		for n: Variant in em.get("nodes") as Array:
			var nd: Dictionary = n as Dictionary
			if nd.get("enemyPool", []) == [ID, "enemy_gargoyle"]:
				tries += 1
				if str(nd.get("enemyId", "")) == ID: seen += 1
	em.set("active_run", false)
	chk("1-4's Kobold node meets him about half the time (%d / %d)" % [seen, tries], tries >= 60 and seen >= tries / 4 and seen <= tries * 3 / 4)


func test_turns() -> void:
	fresh()
	var r: Array = turn("atk_kobold_fireball", ["NONE"])
	chk("the fireball lands (%d)" % int(r[1]), int(r[1]) > 0 and (r[0] as Array).is_empty())
	fresh()
	r = turn("atk_kobold_fireball", ["PARRY"])
	chk("the fireball can be parried (%s)" % str(r[0]), (r[0] as Array).size() == 1 and str((r[0] as Array)[0]).ends_with("PARRY"))
	fresh()
	r = turn("atk_kobold_volley", ["NONE", "NONE", "NONE"])
	var all3: int = int(r[1])
	chk("the volley's three shots land (%d)" % all3, all3 > 0)
	fresh()
	r = turn("atk_kobold_volley", ["NONE", "NONE", "PARRY"])
	chk("a parry does not stop the big last shot (%s, %d)" % [str(r[0]), int(r[1])], not str((r[0] as Array)[0]).ends_with("PARRY") and int(r[1]) >= all3 - 2)
	fresh()
	r = turn("atk_kobold_volley", ["DODGE", "DODGE", "DODGE"])
	chk("all three dodged: no damage", int(r[1]) == 0 and (r[0] as Array).size() == 3)
