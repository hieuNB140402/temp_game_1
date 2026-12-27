extends SceneTree
## Headless tests for Veyrath's Nhãn Hồn Phệ Mệnh (VeyrathSoulEye, data/enemies.json "atk_veyrath_souleye"): the two beams' curses (Cấm Hồi
## Phục: heals x0.15 for 2 hero turns; Suy Yếu: hero damage -20% for 2 turns, renewed never stacked), the soul chain (landing binds: the
## burst cannot be dodged; a plain dodge leaves it dodgeable; a PERFECT dodge ends the attack, the burst never comes) and Hút Hồn (the
## burst heals Veyrath 35% of its damage, a parry nothing). Real enemy turns through step_combat.
##   godot --headless --path . -s tests/test_souleye.gd        (prints PASSTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var events: Array[String] = []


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
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 6)
	fsm.start_expedition_node("hero_hellfire_samurai", st, {"enemyId": "enemy_veyrath", "role": "ELITE"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	events.clear()


func souleye() -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == "atk_veyrath_souleye": return a as Dictionary
	return {}


func has(kind: String) -> int:
	var n: int = 0
	for st: Variant in fsm._statuses["player"]:
		if str((st as Dictionary).get("type", "")) == kind: n += 1
	return n


## One enemy turn of the attack; plan[i] = "NONE", "PARRY", "PERFECT_PARRY", "DODGE" or "PERFECT_DODGE" for hit i. Returns per hit
## {"result", "hp_lost", "enemy_gain"} plus "resolved" (hits that resolved).
func turn(plan: Array) -> Dictionary:
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, souleye())
	fsm.skip_turn()
	var out: Dictionary = {"resolved": 0, "results": []}
	var tapped: Dictionary = {}
	var hp: int = fsm.player_hp
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and guard < 3000:
		guard += 1
		var before_idx: int = fsm.hit_index
		if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and not tapped.has(fsm.hit_index):
			var hit: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index]
			var want: String = str(plan[fsm.hit_index])
			var lead: int = {"PERFECT_PARRY": 20, "PARRY": 90, "PERFECT_DODGE": 20, "DODGE": 150}.get(want, 0) as int
			if want != "NONE" and fsm._state_elapsed_ms >= int(hit["impactTimeMs"]) - lead:
				tapped[fsm.hit_index] = true
				var r: Dictionary = fsm.submit_defense_tap("PARRY" if want.contains("PARRY") else "DODGE")
				(out["results"] as Array).append(str(r.get("result", "")))
				continue
		fsm.step_combat(10)
		if fsm.hit_index != before_idx or fsm.player_hp != hp:
			hp = fsm.player_hp
	return out


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://souleye_test_tmp.dat")
	root.get_node("SaveManager").call("reset_save")
	root.get_node("EventBus").connect("enemy_passive", func(k: String, v: int) -> void: events.append("%s:%d" % [k, v]))
	test_data()
	test_curses()
	test_all_land()
	test_plain_dodge()
	test_perfect_dodge()
	test_parry_burst()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://souleye_test_tmp.dat"))
	print("PASSTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	fresh()
	var a: Dictionary = souleye()
	var hits: Array = a.get("hits", [])
	chk("four hits", hits.size() == 4)
	chk("multipliers 0.3 0.32 0.38 0.65", hits.map(func(h: Variant) -> float: return float((h as Dictionary)["damageMultiplier"])) == [0.3, 0.32, 0.38, 0.65])
	chk("the squeeze after it is dodge only too", not bool(hits[3]["canParry"]) and bool(hits[3]["canDodge"]))
	chk("the chain is dodge only", not bool(hits[2]["canParry"]) and bool(hits[2]["canDodge"]) and bool(hits[2]["bind"]) and bool(hits[2]["breakOnPerfectDodge"]))
	chk("the burst drains 35%", is_equal_approx(float(hits[3]["drain"]), 0.35))
	chk("hit timings chain the clips", hits.map(func(h: Variant) -> int: return int((h as Dictionary)["impactTimeMs"])) == [900, 1590, 2560, 3560])


func test_curses() -> void:
	fresh()
	var hits: Array = souleye()["hits"]
	fsm.is_player_turn = false
	fsm._apply_enemy_hit_to_player(hits[0])
	chk("beam 1 blocks healing", has("HEAL_BLOCK") == 1 and events.has("souleye_heal_block:2"))
	chk("2 hero turns of it", VeyrathSoulEye.turns(fsm, "HEAL_BLOCK") == 2)
	fsm.player_hp = 100
	fsm._heal_player(40)
	chk("a heal x0.15", fsm.player_hp == 106 and events.has("souleye_heal_cut:34"))
	fsm._apply_enemy_hit_to_player(hits[0])
	chk("renewed, never stacked", has("HEAL_BLOCK") == 1)
	fsm._apply_enemy_hit_to_player(hits[1])
	chk("beam 2 weakens", has("WEAKEN") == 1 and events.has("souleye_weaken:2"))
	var dm: Node = root.get_node("DataManager")
	var basic: Dictionary = dm.call("get_skill", str(fsm.hero_data["basicAttackId"]))
	chk("a hero skill x0.8", is_equal_approx(float(fsm.passives.guard(fsm, basic)["damageMultiplier"]), float(basic["damageMultiplier"]) * 0.8))
	fsm.is_player_turn = true
	fsm._tick_active_statuses()
	chk("hero turn 1: 2 left", VeyrathSoulEye.turns(fsm, "WEAKEN") == 2)
	fsm._tick_active_statuses()
	chk("hero turn 2: the last", VeyrathSoulEye.turns(fsm, "WEAKEN") == 1)
	fsm._tick_active_statuses()
	chk("hero turn 3: gone", VeyrathSoulEye.turns(fsm, "WEAKEN") == 0 and has("HEAL_BLOCK") == 0)
	var dmg: Array[int] = []
	for weak: bool in [false, true]:
		fresh()
		fsm.enemy_hp = 100000
		fsm.enemy_max_hp = 100000
		if weak: fsm._statuses["player"].append({"type": "WEAKEN", "dmgMult": 0.8, "duration": 3})
		var hp: int = fsm.enemy_hp
		fsm._resolve_skill_against_enemy(basic, 0)
		dmg.append(hp - fsm.enemy_hp)
	chk("weakened, a real hit deals ~80%", absf(float(dmg[1]) / float(maxi(1, dmg[0])) - 0.8) < 0.04)


func test_all_land() -> void:
	fresh()
	fsm.enemy_hp = 200
	var data_hits: int = (souleye()["hits"] as Array).size()
	var o: Dictionary = turn(["NONE", "NONE", "NONE", "DODGE"])
	chk("bound, the burst can still be dodged", (o["results"] as Array) == ["DODGE"])
	fresh(); events.clear(); fsm.enemy_hp = 200
	o = turn(["NONE", "NONE", "NONE", "NONE"])
	chk("bound was announced", events.has("souleye_bind:1"))
	chk("both curses are on", has("HEAL_BLOCK") == 1 and has("WEAKEN") == 1)
	var drained: int = 0
	for e: String in events: if e.begins_with("souleye_drain:"): drained = int(e.split(":")[1])
	var atk: float = float(fsm.enemy_data["baseStats"]["attack"]) * fsm.enemy_atk_scale
	var burst: int = CombatFormula.calculate_damage(atk, 0.65, float(fsm.player_stats["defense"]))
	chk("Hút Hồn healed 35% of the burst", drained == maxi(1, roundi(float(burst) * 0.35)) and fsm.enemy_hp == 200 + drained)
	chk("the data's attack is untouched", (souleye()["hits"] as Array).size() == data_hits and not (souleye()["hits"][3] as Dictionary).has("bound"))


func test_plain_dodge() -> void:
	fresh()
	var o: Dictionary = turn(["NONE", "NONE", "DODGE", "DODGE"])
	chk("a plain dodge of the chain: no bind, the burst still comes and is dodged", (o["results"] as Array) == ["DODGE", "DODGE"] and not events.has("souleye_bind:1"))


func test_perfect_dodge() -> void:
	fresh()
	fsm.enemy_hp = 200
	var hp_lost: Array[int] = []
	var hp0: int = fsm.player_hp
	var o: Dictionary = turn(["PERFECT_PARRY", "DODGE", "PERFECT_DODGE", "NONE"])
	chk("parry, dodge, perfect dodge", (o["results"] as Array) == ["PERFECT_PARRY", "DODGE", "PERFECT_DODGE"])
	chk("the combo broke", events.has("souleye_break:1"))
	chk("no hit landed, no heal", fsm.player_hp == hp0 and fsm.enemy_hp <= 200 and not events.any(func(e: String) -> bool: return e.begins_with("souleye_drain")))
	chk("the hero's turn came with the burst never fired", fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.is_player_turn)
	chk("no curse from a parried or dodged beam", has("HEAL_BLOCK") == 0 and has("WEAKEN") == 0)
	chk("the next attack has all its hits again", (souleye()["hits"] as Array).size() == 4)


func test_parry_burst() -> void:
	fresh()
	fsm.enemy_hp = 200
	var o: Dictionary = turn(["NONE", "NONE", "NONE", "PARRY"])
	chk("bound, a parry does not hold the burst: it squeezes him", not (o["results"] as Array).any(func(x: Variant) -> bool: return str(x).ends_with("PARRY")))
	chk("so it drains him", events.any(func(e: String) -> bool: return e.begins_with("souleye_drain")))
