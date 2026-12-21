extends SceneTree
## Headless tests for the enemy passives (EnemyPassives, data/enemies.json "passives"), on Malvok's ELITE node: Serrated Rust (a landed rend hit
## leaves a Bleed stack, the last one bursts into Rust, Rust halves every heal for the hero's next turns and carries to the next node) and
## Spined Carapace (braced after a heavy attack until the hero's turn ends; a leap skill loses its share; EXECUTE still kills under its line).
##   godot --headless --path . -s tests/test_passives.gd        (prints PASSTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var events: Array[String] = []


func chk(name: String, cond: bool) -> void:
	if cond:
		ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func node_cfg() -> Dictionary:
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 1)
	for n: Variant in st.get("nodes", []):
		if str((n as Dictionary).get("enemyId", "")) == "enemy_malvok": return n as Dictionary
	return {}


func fresh(carry: Dictionary = {}) -> void:
	if fsm != null:
		fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 1)
	fsm.start_expedition_node("hero_hellfire_samurai", st, node_cfg(), RunEffects.build([], {}, "NONE"), carry)
	fsm.force_crit_override = 0
	fsm.player_hp = fsm.player_max_hp
	events.clear()


func atk_of(id: String) -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == id: return (a as Dictionary).duplicate(true)
	return {}


func attack() -> float:
	return float(fsm.enemy_data["baseStats"]["attack"]) * fsm.enemy_atk_scale


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://passive_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	root.get_node("EventBus").connect("enemy_passive", func(k: String, v: int) -> void: events.append("%s:%d" % [k, v]))
	test_data()
	test_stacks()
	test_burst_and_rust()
	test_rust_turns_and_carry()
	test_carapace()
	test_execute_under_brace()
	if fsm != null:
		fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://passive_test_tmp.dat"))
	print("PASSTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	chk("Malvok is the ELITE node's enemy", str(fsm.enemy_data.get("id", "")) == "enemy_malvok")
	chk("both passives are loaded", not fsm.passives.rust.is_empty() and not fsm.passives.carapace.is_empty())
	var rend: Array[String] = []
	for a: Variant in fsm.enemy_data["attacks"]:
		for h: Variant in (a as Dictionary)["hits"]:
			if bool((h as Dictionary).get("rend", false)): rend.append(str((h as Dictionary)["clip"]))
	chk("the cleaver hits are the rend hits", rend == ["atk_cleave", "atk_ripper_2", "atk_dash", "atk_dash_feint", "atk_dash", "atk_cleave_chain"])
	var dm: Node = root.get_node("DataManager")
	chk("the two leap skills", bool(dm.call("get_skill", "sk_hellfire_execute").get("leap", false)) and bool(dm.call("get_skill", "sk_karma_realm").get("leap", false)))
	chk("Netherworld Step is no leap", not bool(dm.call("get_skill", "sk_karma_step").get("leap", false)))


func test_stacks() -> void:
	fresh()
	var claw: Dictionary = atk_of("atk_malvok_claw")["hits"][0]
	var cleave: Dictionary = atk_of("atk_malvok_cleave")["hits"][0]
	fsm._apply_enemy_hit_to_player(claw)
	chk("a claw hit leaves no stack", EnemyPassives.stacks(fsm._statuses["player"]) == 0)
	fsm._apply_enemy_hit_to_player(cleave)
	chk("a landed cleave leaves one stack", EnemyPassives.stacks(fsm._statuses["player"]) == 1 and events.has("bleed:1"))
	var st: Dictionary = (fsm._statuses["player"] as Array)[0]
	chk("a stack bleeds 0.14 x his attack for 3 ticks", int(st["damagePerTurn"]) == roundi(attack() * 0.14) and int(st["duration"]) == 3)
	fsm.karma.shield = 1
	fsm._apply_enemy_hit_to_player(cleave)
	chk("a hit the fire shield blocks leaves no stack", EnemyPassives.stacks(fsm._statuses["player"]) == 1)
	fsm.karma.shield = 0
	var hp: int = fsm.player_hp
	fsm.is_player_turn = true
	fsm._tick_active_statuses()
	chk("the stack bleeds at the hero's turn start", hp - fsm.player_hp == roundi(attack() * 0.14))
	(fsm._statuses["player"] as Array).append({"type": "BLEED", "damagePerTurn": 10, "duration": 2})
	chk("another enemy's Bleed is no stack", EnemyPassives.stacks(fsm._statuses["player"]) == 1)


func test_burst_and_rust() -> void:
	fresh()
	fsm.is_player_turn = false   # his hits land in his own turn
	var cleave: Dictionary = atk_of("atk_malvok_cleave")["hits"][0]
	(fsm._statuses["player"] as Array).append({"type": "BURN", "damagePerTurn": 5, "duration": 2})
	fsm._apply_enemy_hit_to_player(cleave)
	fsm._apply_enemy_hit_to_player(cleave)
	var before: int = fsm.player_hp
	var dmg: int = CombatFormula.calculate_damage(attack(), float(cleave["damageMultiplier"]), float(fsm.player_stats["defense"]))
	fsm._apply_enemy_hit_to_player(cleave)
	var burst: int = roundi(attack() * 0.6)
	chk("the third stack bursts", EnemyPassives.stacks(fsm._statuses["player"]) == 0 and events.has("rust:%d" % burst))
	chk("the burst is 0.6 x his attack past defence, on top of the hit", before - fsm.player_hp == dmg + burst)
	chk("Rust is on and another status stays", EnemyPassives.rust_turns(fsm) == 2 and (fsm._statuses["player"] as Array).size() == 2)
	fsm.player_hp = 100
	fsm._heal_player(40)
	chk("Rust halves a heal", fsm.player_hp == 120 and events.has("rust_heal:20"))
	fsm._apply_enemy_hit_to_player(cleave)
	fsm._apply_enemy_hit_to_player(cleave)
	fsm._apply_enemy_hit_to_player(cleave)
	var rusts: int = 0
	for s: Variant in fsm._statuses["player"]:
		if str((s as Dictionary).get("type", "")) == "RUST": rusts += 1
	chk("a second burst renews Rust, never two", rusts == 1)
	fsm._statuses["player"] = []
	fsm.player_hp = 100
	fsm._heal_player(40)
	chk("without Rust a heal is whole", fsm.player_hp == 140)


func test_rust_turns_and_carry() -> void:
	fresh()
	var cleave: Dictionary = atk_of("atk_malvok_cleave")["hits"][0]
	fsm.is_player_turn = false
	for i: int in range(3): fsm._apply_enemy_hit_to_player(cleave)
	chk("Rust counts the hero's next 2 turns", EnemyPassives.rust_turns(fsm) == 2)
	fsm.is_player_turn = true
	fsm._tick_active_statuses()
	chk("first turn: 2 left, this one included", EnemyPassives.rust_turns(fsm) == 2)
	var carry: Dictionary = RunCarry.capture(fsm)
	fsm.is_player_turn = false
	chk("in the enemy's turn between: 1 left", EnemyPassives.rust_turns(fsm) == 1)
	fsm.is_player_turn = true
	fsm._tick_active_statuses()
	chk("second turn: the last", EnemyPassives.rust_turns(fsm) == 1)
	fsm._tick_active_statuses()
	chk("third turn: gone", EnemyPassives.rust_turns(fsm) == 0)
	fresh(carry)
	chk("Rust carries to the next node", EnemyPassives.rust_turns(fsm) >= 1)
	fsm.player_hp = 100
	fsm._heal_player(40)
	chk("a carried Rust still halves heals", fsm.player_hp == 120)


func test_carapace() -> void:
	fresh()
	fsm.active_attack = atk_of("atk_malvok_claw")
	fsm.passives.on_turn_end(fsm, false)
	chk("not braced after a claw", not fsm.passives.braced)
	for id: String in ["atk_malvok_cleave", "atk_malvok_dash", "atk_malvok_dash_feint", "atk_malvok_dash_cleave", "atk_malvok_horn"]:
		fsm.passives.braced = false
		fsm.active_attack = atk_of(id)
		fsm.passives.on_turn_end(fsm, false)
		chk("braced after " + id, fsm.passives.braced)
	chk("the brace is announced", events.has("carapace:1"))
	var dm: Node = root.get_node("DataManager")
	var realm: Dictionary = dm.call("get_skill", "sk_karma_realm")
	var g: Dictionary = fsm.passives.guard(fsm, realm)
	chk("a leap loses 30%", is_equal_approx(float(g["damageMultiplier"]), float(realm["damageMultiplier"]) * 0.7) and events.has("carapace_hit:30"))
	var basic: Dictionary = dm.call("get_skill", str(fsm.hero_data["basicAttackId"]))
	chk("a basic attack is untouched", is_equal_approx(float(fsm.passives.guard(fsm, basic)["damageMultiplier"]), float(basic["damageMultiplier"])))
	fsm.passives.on_turn_end(fsm, true)
	chk("the hero's turn ending drops the brace", not fsm.passives.braced and events.has("carapace:0"))
	chk("unbraced, a leap is whole", is_equal_approx(float(fsm.passives.guard(fsm, realm)["damageMultiplier"]), float(realm["damageMultiplier"])))
	# through a real turn: the leap's damage against the braced enemy is 70% of the same leap unbraced (no crit, same state)
	var hits: Array[int] = []
	for braced: bool in [false, true]:
		fresh()
		fsm.enemy_hp = 100000
		fsm.enemy_max_hp = 100000
		fsm.player_ap = 9
		fsm.passives.braced = braced
		var hp: int = fsm.enemy_hp
		fsm._resolve_skill_against_enemy(realm, 0)
		hits.append(hp - fsm.enemy_hp)
	chk("Asura Realm deals ~70% into the braced spines", absf(float(hits[1]) / float(maxi(1, hits[0])) - 0.7) < 0.03)


func test_execute_under_brace() -> void:
	fresh()
	fsm.passives.braced = true
	fsm.enemy_hp = int(float(fsm.enemy_max_hp) * 0.2)
	fsm.mech.stagger(fsm)
	fsm._enter_turn_start()
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 400:
		fsm.step_combat(50)
		guard += 1
	chk("EXECUTE is offered", fsm.mech.can_execute(fsm))
	fsm.mech.try_execute(fsm)
	guard = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 200:
		fsm.step_combat(50)
		guard += 1
	chk("braced, EXECUTE still kills under its line", fsm.enemy_hp <= 0)
