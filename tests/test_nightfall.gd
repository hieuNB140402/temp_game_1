extends SceneTree
## Headless tests for Veyrath's Đêm Tàn Cánh Rách (VeyrathNightfall, data/enemies.json atk_veyrath_nightfall), on chapter 1-10's BOSS node (the chapter-final boss since 2026-12-20):
## the Phase 2 opener, Hút Hồn on every landed hit (none on a parry or a dodge), the finisher eating Tử Khí (+25% a stack in place of +8%),
## Fear (+15% from him for his next 2 turns, -1 AP as the hero's turn comes), the low-HP pierce (defence ignored under 30%).
##   godot --headless --path . -s tests/test_nightfall.gd        (prints PASSTEST pass=N fail=M)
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


func fresh() -> void:
	if fsm != null:
		fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 10)
	var cfg: Dictionary = {}
	for n: Variant in st.get("nodes", []):
		if str((n as Dictionary).get("enemyId", "")) == "enemy_veyrath": cfg = n as Dictionary
	fsm.start_expedition_node("hero_hellfire_samurai", st, cfg, RunEffects.build([], {}, "NONE"), {})
	fsm.force_crit_override = 0
	fsm.player_hp = fsm.player_max_hp
	fsm.karma.shield = 0
	events.clear()


func hits() -> Array:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == "atk_veyrath_nightfall": return ((a as Dictionary)["hits"] as Array).duplicate(true)
	return []


func plain(hit: Dictionary, m: float = 1.0, ignore: float = 0.0) -> int:
	var atk: float = float(fsm.enemy_data["baseStats"]["attack"]) * fsm.enemy_atk_scale
	return CombatFormula.calculate_damage(atk, float(hit["damageMultiplier"]) * m, float(fsm.player_stats["defense"]), ignore)


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://nightfall_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	root.get_node("EventBus").connect("enemy_passive", func(k: String, v: int) -> void: events.append("%s:%d" % [k, v]))
	test_opener()
	test_drain()
	test_finisher()
	test_fear_turns()
	test_pierce()
	if fsm != null:
		fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://nightfall_test_tmp.dat"))
	print("PASSTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_opener() -> void:
	fresh()
	chk("Veyrath is the 1-10 BOSS node's enemy", str(fsm.enemy_data.get("id", "")) == "enemy_veyrath")
	chk("six hits", hits().size() == 6)
	var rolled: int = 0
	for i: int in range(200):
		if str(CombatFormula.roll_weighted_attack(fsm.enemy_data["attacks"], 2).get("id", "")) == "atk_veyrath_nightfall": rolled += 1
	chk("the ultimate is never rolled", rolled == 0)
	fsm.enemy_hp = int(fsm.enemy_max_hp * 0.45)
	fsm.enemy_phase = 2
	fsm.moves.on_phase_change(fsm)
	chk("entering Phase 2 lines it up", str(fsm.active_attack.get("id", "")) == "atk_veyrath_nightfall")
	chk("his next turn takes it", str(fsm.moves.next(fsm).get("id", "")) == "atk_veyrath_nightfall" and fsm.moves.pending.is_empty())
	chk("then he rolls again", str(fsm.moves.next(fsm).get("id", "")) != "atk_veyrath_nightfall")


func test_drain() -> void:
	fresh()
	fsm.is_player_turn = false
	fsm.enemy_hp = 100
	var h: Dictionary = hits()[1]
	var hp: int = fsm.player_hp
	fsm._apply_enemy_hit_to_player(h)
	var dmg: int = hp - fsm.player_hp
	chk("a landed hit drains 15% of its damage", fsm.enemy_hp == 100 + maxi(1, roundi(float(dmg) * 0.15)) and events.has("nightfall_drain:%d" % (fsm.enemy_hp - 100)))
	fsm.enemy_hp = fsm.enemy_max_hp
	events.clear()
	fsm._apply_enemy_hit_to_player(h)
	chk("no heal past his max HP", fsm.enemy_hp == fsm.enemy_max_hp and not str(events).contains("nightfall_drain"))
	fsm.enemy_hp = 100
	fsm.karma.shield = 1
	fsm._apply_enemy_hit_to_player(h)
	chk("a hit the fire shield blocks drains nothing", fsm.enemy_hp == 100)
	fsm.karma.shield = 0


func test_finisher() -> void:
	fresh()
	fsm.is_player_turn = false
	var fin: Dictionary = hits()[5]
	fsm.passives._add_miasma(fsm, 3)
	var hp: int = fsm.player_hp
	fsm._apply_enemy_hit_to_player(fin)
	chk("3 stacks: 1.15x +75% (in place of +24%)", hp - fsm.player_hp == plain(fin, 1.75))
	chk("the stacks are eaten", EnemyPassives.miasma_stacks(fsm._statuses["player"]) == 0 and events.has("nightfall_consume:3"))
	chk("Fear is on for 2 turns", not VeyrathNightfall.fear(fsm).is_empty() and VeyrathNightfall.fear_turns(fsm) == 2 and events.has("nightfall_fear:2"))
	var h: Dictionary = hits()[1]
	hp = fsm.player_hp
	fsm._apply_enemy_hit_to_player(h)
	chk("Feared, his hits deal +15%", hp - fsm.player_hp == plain(h, 1.15))
	fsm.player_ap = 3
	fsm.passives.on_turn_end(fsm, false)
	chk("the hero's next turn starts 1 AP down", fsm.player_ap == 2 and events.has("nightfall_fear_ap:1"))
	fsm.passives.on_turn_end(fsm, false)
	chk("only once", fsm.player_ap == 2)
	fresh()
	fsm.is_player_turn = false
	hp = fsm.player_hp
	fsm._apply_enemy_hit_to_player(fin)
	chk("no stacks: plain 1.15x", hp - fsm.player_hp == plain(fin))


func test_fear_turns() -> void:
	fresh()
	fsm.is_player_turn = false
	fsm._apply_enemy_hit_to_player(hits()[5])
	var seen: Array[int] = []
	for i: int in range(3):
		fsm.passives.on_turn_end(fsm, false)
		fsm.is_player_turn = true
		fsm._tick_active_statuses()
		fsm.is_player_turn = false
		seen.append(VeyrathNightfall.fear_turns(fsm))
	chk("Fear lasts his next 2 turns: %s" % str(seen), seen == [2, 1, 0])


func test_pierce() -> void:
	fresh()
	fsm.is_player_turn = false
	var fin: Dictionary = hits()[5]
	fsm.player_hp = int(fsm.player_max_hp * 0.35)
	var hp: int = fsm.player_hp
	fsm._apply_enemy_hit_to_player(fin)
	chk("at 35% HP defence counts", hp - fsm.player_hp == plain(fin))
	fresh()
	fsm.is_player_turn = false
	fsm.player_hp = int(fsm.player_max_hp * 0.25)
	hp = fsm.player_hp
	fsm._apply_enemy_hit_to_player(fin)
	chk("under 30% HP the finisher ignores defence", hp - fsm.player_hp == mini(hp, plain(fin, 1.0, 1.0)) and events.has("nightfall_pierce:100"))
