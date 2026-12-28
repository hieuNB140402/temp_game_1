extends SceneTree
## Headless tests for Aldric Veyr, the Eclipse Bastion (data/heroes.json "hero_aldric_veyr", approved 2026-12-20): his data (free,
## mechanic "bastion", every skill's clip in his rig, every effect layer's sheet, the 4-branch tree at 3 Hell Ember + 110 Gold per AP,
## his placeholder sounds wired), and the Bastion mechanic through real actions: Armor Break (+20% taken), Bleed (stacks, max 5, ticks
## for 8% ATK), Weak (-25% dealt), the AP refunds, the Shield, the Counter, and the ultimate Bastion Verdict on a Break (+15% per
## kind of debuff, Armor Break and a 15% Shield after it).
##   godot --headless --path . -s tests/test_aldric.gd        (prints ALDRICTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
const HERO: String = "hero_aldric_veyr"


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func dm() -> Node:
	return root.get_node("DataManager")


func fresh(hp: int = 5000) -> BastionCombat:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var st: Dictionary = dm().call("get_stage", 1, 1)
	fsm.start_expedition_node(HERO, st, {"enemyId": "enemy_gargoyle", "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.hero_data["skillIds"] = (dm().call("get_hero", HERO).get("skillIds", []) as Array).duplicate()   # the whole kit, not a loadout
	fsm.enemy_max_hp = hp
	fsm.enemy_hp = hp
	to_decision()
	return fsm.mech.hero as BastionCombat


func to_decision() -> void:
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 800:
		fsm.step_combat(20)
		guard += 1


## Uses skill `sid` with full AP (after the enemy's turn, if one is due) and runs the action to its end, stopping before the enemy acts.
## Returns the damage it dealt (the enemy's HP lost).
func use(sid: String) -> int:
	to_decision()
	fsm._set_player_ap(fsm.player_max_ap)
	var before: int = fsm.enemy_hp
	chk("%s accepted" % sid, fsm.submit_player_action(sid))
	var guard: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 400:
		fsm.step_combat(20)
		guard += 1
	return before - fsm.enemy_hp


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://aldric_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	test_data()
	test_tree_and_sound()
	test_debuffs()
	test_tempo_and_guard()
	test_ultimate()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://aldric_test_tmp.dat"))
	print("ALDRICTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	var h: Dictionary = dm().call("get_hero", HERO)
	chk("hero exists", not h.is_empty())
	chk("free, rank B: the default hero", str(h.get("unlockType", "")) == "FREE" and str(h.get("rank", "")) == "B")
	chk("mechanic bastion", str(h.get("mechanic", "")) == "bastion")
	chk("gimmick has no apostrophe (UI rule)", not str(h.get("gimmick", "")).contains("'"))
	var rig: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/units/hero_aldric_veyr/rig/rig.json"))
	var anims: Dictionary = rig.get("anims", {}) as Dictionary
	for clip: String in ["idle", "telegraph", "strike", "hurt", "parry_dodge", "parry", "counter", "defeated"]:
		chk("rig clip %s" % clip, anims.has(clip))
	chk("battle portrait", ResourceLoader.exists("res://assets/sprites/units/hero_aldric_veyr/rig/portrait.png"))
	var ids: Array = (h.get("skillIds", []) as Array).duplicate()
	chk("12 skills", ids.size() == 12)
	ids.append_array([h["basicAttackId"], h["counterAttackId"], h["executionId"]])
	var layers: Dictionary = (JSON.parse_string(FileAccess.get_file_as_string("res://data/karma_fx.json")) as Dictionary).get("layers", {})
	for sid: Variant in ids:
		var sk: Dictionary = dm().call("get_skill", str(sid))
		chk("%s exists" % sid, not sk.is_empty())
		if sk.has("anim"): chk("%s clip %s in the rig" % [sid, sk["anim"]], anims.has(str(sk["anim"])))
		var vid: String = str(sk.get("vfxId", ""))
		if vid.is_empty(): continue
		chk("%s layers %s" % [sid, vid], layers.has(vid))
		for l: Variant in layers.get(vid, []):
			var fx: String = str((l as Dictionary).get("fx", ""))
			if not fx.is_empty(): chk("%s sheet %s" % [vid, fx.get_file()], FileAccess.file_exists(fx + "/sheet.json"))
	var ex: Dictionary = dm().call("get_skill", str(h["executionId"]))
	chk("ultimate 680% (1.7 x 4)", is_equal_approx(float(ex["damageMultiplier"]) * float(ex["hits"]), 6.8))
	chk("ultimate is an execution at 0 AP", bool(ex.get("execution", false)) and int(ex.get("apCost", 1)) == 0)


## A new save opens and equips the three skills of Tempo Ram's branch; an older save keeps the two that were free before, once.
func _starters(stm: Node) -> void:
	var free: Array[String] = ["sk_aldric_ram", "sk_aldric_combo", "sk_aldric_quake"]
	var sm: Node = root.get_node("SaveManager")
	var was: Dictionary = sm.get("data")
	sm.set("data", sm.call("create_default_save"))
	chk("a new save has the branch of Tempo Ram open", stm.call("get_unlocked_skill_ids", HERO) == free)
	chk("and equipped", stm.call("get_loadout", HERO) == free)
	var fresh: Dictionary = (sm.get("data") as Dictionary).duplicate(true)
	SaveMigration.keep_old_starters(fresh)
	chk("a new save is given nothing more", (fresh["skillTree"] as Dictionary).is_empty())
	var old: Dictionary = {"skillTree": {HERO: {"unlocked": ["n_pierce"], "version": 1, "loadout": ["sk_aldric_rend", "sk_aldric_pierce", "sk_aldric_bulwark"], "levels": {"sk_aldric_bulwark": 3}}}}
	SaveMigration.keep_old_starters(old); SaveMigration.keep_old_starters(old)
	sm.set("data", old)
	chk("an old save keeps Armor-Rending Edge and Raise the Bulwark", old["skillTree"][HERO]["unlocked"] == ["n_pierce", "n_rend", "n_bulwark"])
	chk("its loadout and levels stay", stm.call("get_loadout", HERO) == (["sk_aldric_rend", "sk_aldric_pierce", "sk_aldric_bulwark"] as Array[String]) and int(stm.call("get_level", HERO, "sk_aldric_bulwark")) == 3)
	_branches(stm, sm)
	sm.set("data", was)


## Every other hero starts with his whole first branch; an older save keeps the two that were free, for the heroes it owns.
func _branches(stm: Node, sm: Node) -> void:
	for hero: String in ["hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]:
		sm.set("data", sm.call("create_default_save"))
		var nodes: Array = (stm.call("get_tree_def", hero) as Dictionary)["nodes"]
		var first: String = str(((stm.call("get_tree_def", hero) as Dictionary)["branches"] as Array)[0]["id"])
		var want: Array = nodes.filter(func(n: Dictionary) -> bool: return str(n["branch"]) == first).map(func(n: Dictionary) -> String: return str(n["skillId"]))
		chk("%s has his first branch open and equipped (%d)" % [hero, want.size()], stm.call("get_unlocked_skill_ids", hero) == want and stm.call("get_loadout", hero) == want and want.size() == (4 if hero == "hero_hellfire_samurai" else 3))
		var keep: Array = SaveMigration.OLD_STARTERS["branchStarters"][hero]
		var old: Dictionary = {"migrations": {"aldricStarters": true}, "roster": {"unlockedHeroes": [HERO, hero]}, "skillTree": {}}
		SaveMigration.keep_old_starters(old); SaveMigration.keep_old_starters(old)
		chk("an old save keeps the two of %s, and only his" % hero, (old["skillTree"] as Dictionary).size() == 1 and old["skillTree"][hero]["unlocked"] == keep)


func test_tree_and_sound() -> void:
	var tree: Dictionary = dm().call("get_skill_tree", HERO)
	chk("4 branches", (tree.get("branches", []) as Array).size() == 4)
	var nodes: Array = tree.get("nodes", [])
	chk("12 nodes", nodes.size() == 12)
	var ids: Array = dm().call("get_hero", HERO).get("skillIds", [])
	for n: Variant in nodes:
		var nd: Dictionary = n
		var sk: Dictionary = dm().call("get_skill", str(nd["skillId"]))
		var ap: int = int(sk.get("apCost", 0))
		var cost: Dictionary = nd["cost"]
		chk("%s is one of his skills" % nd["id"], ids.has(nd["skillId"]))
		if str(nd["id"]) in ["n_ram", "n_combo", "n_quake"]:   # the whole branch of Tempo Ram
			chk("%s free" % nd["id"], int(cost["hellEmber"]) == 0 and int(cost["gold"]) == 0)
		else:
			# 3 Ember + 110 Gold per AP as designed; the economy phase (12_economy.md) made Ember x5.5 and Gold x3; with the third hero every tree got 15% cheaper in Ember (rounded to 5, at least 15)
			chk("%s costs 3 Ember x4.675 + 110 Gold x3 per AP" % nd["id"], int(cost["hellEmber"]) == maxi(15, roundi(float(3 * ap) * 4.675 / 5.0) * 5) and int(cost["gold"]) == 330 * ap)
		chk("%s top-down in its branch" % nd["id"], (nd["requires"] as Array).size() == (0 if int(nd["tier"]) == 1 else 1))
	var stm: Node = root.get_node("SkillTreeManager")
	_starters(stm)
	chk("the first skill of the 4th branch is not", not bool(stm.call("is_unlocked", HERO, "n_collapse")))
	chk("a branch end is not", not bool(stm.call("is_unlocked", HERO, "n_heaven")))
	var audio: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/audio.json"))
	var hs: Dictionary = (audio.get("heroes", {}) as Dictionary).get(HERO, {}).get("skills", {})
	for sid: Variant in ids + ["sk_aldric_basic", "sk_aldric_counter", "sk_aldric_execute"]:
		chk("%s has sounds" % sid, (hs.get(sid, {}) as Dictionary).has("impact" if sid == "sk_aldric_counter" else "start"))
		chk("%s has a sound for each blow of its own" % sid, not JSON.stringify(hs.get(sid, {})).contains("\"al_") and JSON.stringify(hs.get(sid, {})).contains("ad_%s_" % str(sid).trim_prefix("sk_aldric_")))
	var own: Dictionary = (audio["heroes"] as Dictionary)[HERO] as Dictionary
	chk("his parry is the owner's shield sound", JSON.stringify(own.get("parry", "")).contains("al_parry"))
	chk("a critical counter keeps its cut", JSON.stringify((hs["sk_aldric_counter"] as Dictionary).get("impactCrit", "")).contains("ad_counter_1"))
	var sounds: Dictionary = audio.get("sounds", {})
	for k: Variant in sounds:
		if str(k).begins_with("al_") or str(k).begins_with("ad_"):
			chk("sound %s file" % k, FileAccess.file_exists(str((sounds[k] as Dictionary)["file"])))


func test_debuffs() -> void:
	var b: BastionCombat = fresh()
	var plain: int = use("sk_aldric_basic")
	b = fresh()
	use("sk_aldric_rend")
	chk("Armor-Rending Edge: Armor Break for 2 enemy turns", int(b.debuffs.get("ARMOR_BREAK", 0)) == 2)
	var broken: int = use("sk_aldric_basic")
	chk("Armor Break: about +20%% taken (%d vs %d)" % [broken, plain], broken > plain and absf(float(broken) / float(plain) - 1.2) < 0.08)
	b = fresh()
	use("sk_aldric_rend")
	use("sk_aldric_pierce")
	chk("Flesh-Splitting Point on Armor Break: 3 Bleed stacks (%d)" % b.bleed_stacks(fsm), b.bleed_stacks(fsm) == 3)
	use("sk_aldric_pierce")
	chk("Bleed caps at 5 (%d)" % b.bleed_stacks(fsm), b.bleed_stacks(fsm) == 5)
	to_decision()
	var hp: int = fsm.enemy_hp
	fsm.skip_turn()
	to_decision()
	var per: int = maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * 0.08))
	var lost: int = hp - fsm.enemy_hp
	chk("Bleed ticks 8%% ATK (%d) per stack (%d lost)" % [per, lost], lost >= per and lost <= per * 5 and lost % per == 0)
	use("sk_aldric_shieldslam")
	chk("Shield Edge Slam: Weak for 2 enemy turns", int(b.debuffs.get("WEAK", 0)) == 2)
	var res: Dictionary = b.incoming({"damage": 100, "blocked": false}, fsm.player_hp)
	chk("Weak: the enemy's hit -25%% (%d)" % int(res.get("damage", 0)), int(res.get("damage", 0)) == 75)


func test_tempo_and_guard() -> void:
	var b: BastionCombat = fresh()
	use("sk_aldric_rend")
	to_decision()
	fsm._set_player_ap(5)
	var before: int = fsm.player_ap
	chk("ram accepted", fsm.submit_player_action("sk_aldric_ram"))
	var guard: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 400:
		fsm.step_combat(20)
		guard += 1
	chk("Tempo Ram on a debuffed foe: 1 AP spent, 2 back (%d -> %d)" % [before, fsm.player_ap], fsm.player_ap == before + 1)
	b = fresh()
	use("sk_aldric_bulwark")
	chk("Raise the Bulwark: Shield 30%% max HP (%d)" % b.shield, b.shield == int(round(float(fsm.player_max_hp) * 0.3)))
	chk("Raise the Bulwark: Atk Up 20%", is_equal_approx(b.atk_up, 0.2))
	var res: Dictionary = b.incoming({"damage": 40, "blocked": false}, fsm.player_hp)
	chk("the Shield takes the blow", int(res.get("damage", 1)) == 0 and b.shield == int(round(float(fsm.player_max_hp) * 0.3)) - 40)
	b = fresh()
	use("sk_aldric_ironwall")
	chk("Ironwall Counter: Counter for 2 turns", b.counter_turns == 2)


func test_ultimate() -> void:
	var b: BastionCombat = fresh(20000)
	chk("no EXECUTE before a Break", not fsm.mech.can_execute(fsm))
	fsm.enemy_break = fsm.enemy_max_break - 1
	use("sk_aldric_quake")
	to_decision()
	chk("the Break staggers the foe: EXECUTE ready", fsm.mech.can_execute(fsm))
	var hp: int = fsm.enemy_hp
	chk("EXECUTE accepted", fsm.mech.try_execute(fsm))
	var guard: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 600:
		fsm.step_combat(20)
		guard += 1
	var bare: int = hp - fsm.enemy_hp
	chk("after the ultimate: Armor Break", b.has("ARMOR_BREAK"))
	chk("after the ultimate: a 15%% Shield (%d)" % b.shield, b.shield == int(round(float(fsm.player_max_hp) * 0.15)))
	b = fresh(20000)   # the demo's order: Bleed, Armor Break, then the Break by the skill that leaves Weak
	use("sk_aldric_pierce")
	use("sk_aldric_rend")
	to_decision()
	fsm.enemy_break = fsm.enemy_max_break - 1
	use("sk_aldric_shieldslam")
	to_decision()
	chk("three kinds of debuff at the EXECUTE", b.has("ARMOR_BREAK") and b.has("WEAK") and b.bleed_stacks(fsm) > 0)
	hp = fsm.enemy_hp
	fsm.mech.try_execute(fsm)
	guard = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 600:
		fsm.step_combat(20)
		guard += 1
	var full: int = hp - fsm.enemy_hp
	chk("three kinds of debuff: the ultimate hits harder, +45%% and Armor Break (%d vs %d)" % [full, bare], full > int(float(bare) * 1.5))
