extends SceneTree
## Headless tests for the combat mechanics of data/mechanics.json (CombatMech): Stagger and Execution, the Perfect Chain, Blind Fog's late and
## colourless cues, the Bloodfire status rule, and the save migration that retired every hero but the Hellfire Samurai.
##   godot --headless --path . -s tests/test_mechanics.gd        (prints MECHTEST pass=N fail=M)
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


func fresh(chapter: int = 1, stage: int = 1) -> void:
	if fsm != null:
		fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle("hero_hellfire_samurai", chapter, stage)
	fsm.force_crit_override = 0
	fsm.enemy_max_hp = 100000
	fsm.enemy_hp = 100000
	fsm.enemy_max_break = 100
	fsm.enemy_break = 0
	fsm.player_ap = 9
	events.clear()


func run_action() -> void:
	var guard: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and guard < 100:
		fsm.step_combat(50)
		guard += 1


func to_player_decision() -> void:
	var guard: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and fsm.current_state != BattleFSM.State.BATTLE_DEFEAT and fsm.current_state != BattleFSM.State.BATTLE_VICTORY and guard < 600:
		fsm.step_combat(100)
		guard += 1


func basic() -> String:
	return str(fsm.hero_data.get("basicAttackId", ""))


func _initialize() -> void:
	await process_frame
	await process_frame
	var bus: Node = root.get_node("EventBus")
	bus.connect("enemy_staggered", func(on: bool) -> void: events.append("stagger:%s" % on))
	bus.connect("execution_landed", func(k: bool) -> void: events.append("exec:%s" % k))
	bus.connect("perfect_chain_changed", func(c: int, m: int) -> void: events.append("chain:%d:%d" % [c, m]))
	bus.connect("status_detonated", func(id: String, d: int) -> void: events.append("det:%s:%d" % [id, d]))
	test_migration()
	test_stagger_own_turn()
	test_stagger_mid_combo()
	test_break_rules()
	test_execution_kill()
	test_execution_gold()
	test_chain()
	test_fog()
	test_bloodfire()
	test_reflect_kill()
	if fsm != null:
		fsm.queue_free()
	print("MECHTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_migration() -> void:
	var dm: Node = root.get_node("DataManager")
	var ids: Array = (dm.call("get_all_heroes") as Array).map(func(h: Variant) -> String: return str((h as Dictionary).get("id", "")))
	ids.sort()
	chk("Aldric, Althea and the samurai are the game's heroes", ids == ["hero_aldric_veyr", "hero_althea_cineris", "hero_hellfire_samurai"])
	var data: Dictionary = {"roster": {"unlockedHeroes": ["hero_ronin", "hero_kunoichi", "hero_hellfire_samurai"], "selectedHeroId": "hero_kunoichi",
		"equipped": {"hero_kunoichi": {"weapon": "it_1"}, "hero_hellfire_samurai": {"armor": "it_2"}}}, "currencies": {"gems": 10}, "inventory": [{"uid": "it_1"}, {"uid": "it_2"}]}
	SaveMigration.sync_roster(data, dm)
	var left: Array = data["roster"]["unlockedHeroes"]
	chk("retired heroes leave the roster", not left.has("hero_ronin") and not left.has("hero_kunoichi") and left.has("hero_hellfire_samurai"))
	chk("Aldric, the free B hero, joins the roster (the samurai is bought with Gems)", left.has("hero_aldric_veyr") and str(dm.call("get_hero", "hero_hellfire_samurai")["unlockType"]) == "GEMS")
	chk("the selected hero falls back to Aldric, the default hero", str(data["roster"]["selectedHeroId"]) == "hero_aldric_veyr" and SaveMigration.DEFAULT_HERO == "hero_aldric_veyr")
	chk("a retired hero's gear is unequipped", not (data["roster"]["equipped"] as Dictionary).has("hero_kunoichi"))
	chk("the samurai keeps its gear", (data["roster"]["equipped"] as Dictionary).has("hero_hellfire_samurai"))
	chk("the items stay in the bag", (data["inventory"] as Array).size() == 2)
	chk("Kunoichi's 1200 gems are refunded", int(data["currencies"]["gems"]) == 1210)
	data["roster"]["unlockedHeroes"].append("hero_kunoichi")
	SaveMigration.sync_roster(data, dm)
	chk("the refund is paid once", int(data["currencies"]["gems"]) == 1210)


## Case A: the hero breaks the enemy in their own turn. The enemy loses its turn, the hero's next turn is the Stagger turn (EXECUTE), it gets up when that turn ends.
func test_stagger_own_turn() -> void:
	fresh()
	fsm.enemy_break = 99
	chk("basic attack accepted", fsm.submit_player_action(basic()))
	run_action()
	chk("A: the hero decides again", fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.is_player_turn)
	chk("A: the enemy is staggered", bool(fsm._stunned["enemy"]) and events.has("stagger:true"))
	chk("A: EXECUTE is offered", fsm.mech.can_execute(fsm))
	var hp0: int = fsm.enemy_hp
	chk("A: EXECUTE starts", fsm.mech.try_execute(fsm))
	chk("A: not twice", not fsm.mech.try_execute(fsm))
	run_action()
	chk("A: the blow hurts", fsm.enemy_hp < hp0)
	chk("A: a boss-sized pool is not finished", fsm.enemy_hp > 0 and events.has("exec:false"))
	chk("A: the stagger ended with the turn", not bool(fsm._stunned["enemy"]) and fsm.enemy_break == 0 and events.has("stagger:false"))
	chk("A: the enemy's turn is back", not fsm.is_player_turn)
	to_player_decision()
	chk("A: no EXECUTE next turn", not fsm.mech.can_execute(fsm))


## Case B: a parry breaks the enemy during its combo: the combo stops and the hero's next turn is the Stagger turn.
func test_stagger_mid_combo() -> void:
	fresh()
	fsm.submit_player_action(basic())
	run_action()
	chk("B: the enemy's turn", not fsm.is_player_turn)
	fsm._damage_enemy_break(1000)
	chk("B: staggered mid-turn", bool(fsm._stunned["enemy"]))
	to_player_decision()
	chk("B: the hero's turn", fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.is_player_turn)
	chk("B: still staggered for this turn", bool(fsm._stunned["enemy"]) and fsm.mech.stagger_turn)
	chk("B: EXECUTE is offered", fsm.mech.can_execute(fsm))
	fsm.submit_player_action(basic())   # the hero may use a normal skill instead
	run_action()
	chk("B: the stagger ends with the turn", not bool(fsm._stunned["enemy"]))


## Redesign phase 2 (data/mechanics.json `stagger`): the gauge is larger by rank, loses `decayPct` after an enemy turn with no parry, and takes nothing for
## `immuneTurns` enemy turns after a Stagger. The parry and counter amounts did not change.
func test_break_rules() -> void:
	var st: Dictionary = CombatMech.cfg()["stagger"] as Dictionary
	var by_rank: Dictionary = st["gaugeMultByRank"] as Dictionary
	chk("a gauge multiplier for B, A and S, all above 1", by_rank.has("B") and by_rank.has("A") and by_rank.has("S") and float(by_rank["B"]) > 1.0 and float(by_rank["A"]) > 1.0 and float(by_rank["S"]) > 1.0)
	chk("the decay is 20% and the immunity 2 enemy turns", is_equal_approx(CombatMech.decay_pct(), 0.2) and CombatMech.immune_turns() == 2)
	chk("an unknown rank takes the plain gaugeMult", is_equal_approx(CombatMech.gauge_mult("X"), float(st["gaugeMult"])) and is_equal_approx(CombatMech.gauge_mult("A"), float(by_rank["A"])))
	var dm: Node = root.get_node("DataManager")
	for id: String in ["enemy_gargoyle", "enemy_malvok", "enemy_veyrath"]:
		var e: Dictionary = dm.call("get_enemy", id)
		var w: Dictionary = CombatFormula.build_enemy_wave(e, 1.0)
		chk("%s: the gauge is its data times the rank's multiplier" % id, int(w["maxBreak"]) == roundi(float((e["baseStats"] as Dictionary)["maxBreakGauge"]) * float(by_rank[str(e["rank"])])))
	chk("parry, perfect parry and counter amounts stay (20, 32, 52)", BattleFSM.PARRY_BREAK_DAMAGE == 20 and BattleFSM.PERFECT_PARRY_BREAK_DAMAGE == 32 and int(dm.call("get_skill", "sk_hellfire_counter")["breakDamage"]) == 52)
	# decay
	fresh()
	fsm.enemy_max_break = 1000; fsm.enemy_break = 500
	fsm._flags["anyParry"] = false
	fsm.mech.on_turn_end(fsm, false)
	chk("an enemy turn with no parry: the gauge loses 20% of what it holds (500 > 400)", fsm.enemy_break == 400)
	fsm._flags["anyParry"] = true
	fsm.mech.on_turn_end(fsm, false)
	chk("an enemy turn with a parry: it keeps it", fsm.enemy_break == 400)
	fsm._flags["anyParry"] = false
	fsm.mech.on_turn_end(fsm, true)
	chk("the hero's turn ending does not decay it", fsm.enemy_break == 400)
	fsm._stunned["enemy"] = true
	fsm.mech.on_turn_end(fsm, false)
	chk("a staggered enemy's gauge is left alone", fsm.enemy_break == 400)
	fsm._stunned["enemy"] = false
	fsm.enemy_break = 1
	fsm.mech.on_turn_end(fsm, false)
	chk("a gauge of 1 decays to 0 (floor)", fsm.enemy_break == 0)
	# immunity after a stagger
	fresh()
	fsm.enemy_max_break = 1000; fsm.enemy_break = 1000
	fsm.mech.stagger(fsm)
	fsm.mech.on_player_turn(fsm)
	chk("staggered, no immunity yet", bool(fsm._stunned["enemy"]) and fsm.mech.break_immune == 0)
	events.clear()
	fsm.mech.on_turn_end(fsm, true)
	chk("the stagger turn ends: the enemy gets up with 2 enemy turns of immunity", not bool(fsm._stunned["enemy"]) and fsm.mech.break_immune == 2 and fsm.enemy_break == 0)
	fsm._damage_enemy_break(500)
	chk("immune: Break damage does nothing", fsm.enemy_break == 0)
	fsm.mech.on_turn_end(fsm, false)
	chk("one enemy turn later: still immune (1 left)", fsm.mech.break_immune == 1)
	fsm._damage_enemy_break(500)
	chk("still nothing", fsm.enemy_break == 0)
	fsm.mech.on_turn_end(fsm, false)
	chk("two enemy turns later: the immunity is over", fsm.mech.break_immune == 0)
	fsm._damage_enemy_break(100)
	chk("Break damage counts again", fsm.enemy_break > 0)
	fresh()
	chk("a new fight starts without immunity", fsm.mech.break_immune == 0)


func test_execution_kill() -> void:
	for role: String in ["NORMAL", "ELITE", "BOSS"]:
		fresh()
		fsm.mech.role = role
		var th: float = fsm.mech.kill_threshold()
		chk("%s threshold in (0, 0.5)" % role, th > 0.0 and th < 0.5)
		fsm.enemy_hp = int(fsm.enemy_max_hp * th) + 20
		fsm.enemy_break = 99
		fsm.submit_player_action(basic()); run_action()
		var kills0: int = fsm.mech.execution_kills
		fsm.mech.try_execute(fsm); run_action()
		chk("%s: killed at the threshold" % role, fsm.enemy_hp <= 0 or fsm.current_state == BattleFSM.State.BATTLE_VICTORY or fsm.mech.execution_kills == kills0 + 1)
		chk("%s: counted" % role, fsm.mech.execution_kills == kills0 + 1 and events.has("exec:true"))
	var cfgx: Dictionary = CombatMech.cfg()["execution"]["killThresholdByRole"]
	chk("bosses are harder to finish", float(cfgx["BOSS"]) < float(cfgx["ELITE"]) and float(cfgx["ELITE"]) < float(cfgx["NORMAL"]))


func test_execution_gold() -> void:
	var m := CombatMech.new()
	var stage: Dictionary = {"rewards": {"gold": 400}}
	chk("no kills, no gold", m.kill_bonus(stage).is_empty())
	m.execution_kills = 2
	var pct: float = float(CombatMech.cfg()["execution"]["killBonusGoldPct"])
	chk("gold per kill", int(m.kill_bonus(stage)["gold"]) == roundi(400.0 * pct * 2.0))
	chk("a node's share", int(m.kill_bonus(stage, 0.5)["gold"]) == roundi(400.0 * pct * 2.0 * 0.5))


func test_chain() -> void:
	fresh()
	var m: CombatMech = fsm.mech
	m.on_defense(fsm, "PERFECT_PARRY"); m.on_defense(fsm, "PERFECT_DODGE")
	chk("two perfects", m.chain == 2)
	m.on_defense(fsm, "PARRY"); m.on_defense(fsm, "DODGE")
	chk("normal parry and dodge keep it", m.chain == 2)
	m.on_defense(fsm, "PERFECT_PARRY")
	chk("milestone 3: next hit bonus", m.chain == 3 and m.hit_bonus > 0.0 and events.has("chain:3:3"))
	var s: Dictionary = m.boost({"damageMultiplier": 1.0})
	chk("the bonus applies once", is_equal_approx(float(s["damageMultiplier"]), 1.0 + float(CombatMech.cfg()["perfectChain"]["milestones"][0]["nextHitDamagePct"])) and m.hit_bonus == 0.0)
	chk("then it is gone", float(m.boost({"damageMultiplier": 1.0})["damageMultiplier"]) == 1.0)
	fsm.player_ap = 2
	m.on_defense(fsm, "PERFECT_PARRY"); m.on_defense(fsm, "PERFECT_PARRY"); m.on_defense(fsm, "PERFECT_PARRY")
	chk("milestone 6: +1 AP", m.chain == 6 and fsm.player_ap == 3)
	var b0: int = fsm.enemy_break
	m.on_defense(fsm, "PERFECT_PARRY"); m.on_defense(fsm, "PERFECT_PARRY"); m.on_defense(fsm, "PERFECT_PARRY")
	chk("milestone 9: break damage", fsm.enemy_break > b0 or bool(fsm._stunned["enemy"]))
	chk("milestone 9 wraps to 0", m.chain == 0 and events.has("chain:9:9"))
	m.on_defense(fsm, "PERFECT_DODGE")
	fsm._apply_enemy_hit_to_player({"damageMultiplier": 1.0, "canParry": true})
	chk("a hit resets it", m.chain == 0 and events.has("chain:0:0"))
	m.on_defense(fsm, "PERFECT_DODGE"); m.on_defense(fsm, "MISS_WINDOW")
	chk("a lock-out resets it", m.chain == 0)
	m.on_defense(fsm, "PERFECT_DODGE"); m.on_defense(fsm, "PERFECT_DODGE")
	var carry: Dictionary = RunCarry.capture(fsm)
	fresh()
	RunCarry.restore(fsm, carry)
	chk("the chain goes to the next node", fsm.mech.chain == 2)


func test_fog() -> void:
	fresh(3, 5)
	chk("stage 3-5 is foggy", fsm.stage_mutator == "BLIND_FOG")
	chk("fog is on", fsm.mech.fog_on() and fsm.mech.hides_cue_type())
	var atk: Dictionary = {"id": "t", "hits": [{"telegraphCueMs": 200, "impactTimeMs": 700}]}
	var hit: Dictionary = fsm.mech.cue_hits(atk)[0]
	chk("the cue comes 40% later", int(hit["telegraphCueMs"]) == 700 - 300 and int(hit["impactTimeMs"]) == 700)
	chk("the attack data is untouched", int(atk["hits"][0]["telegraphCueMs"]) == 200)
	fresh()
	chk("no fog on a plain stage", not fsm.mech.fog_on() and fsm.mech.cue_hits(atk)[0]["telegraphCueMs"] == 200)


func test_bloodfire() -> void:
	fresh()
	var per: int = int(CombatMech.cfg()["statusInteractions"][0]["damagePerBurn"])
	chk("bleed alone: nothing", fsm.mech.interactions(fsm, [{"type": "BLEED"}]) == 0)
	chk("burn alone: nothing", fsm.mech.interactions(fsm, [{"type": "BURN"}]) == 0)
	chk("bleed + 2 burns", fsm.mech.interactions(fsm, [{"type": "BLEED"}, {"type": "BURN"}, {"type": "BURN"}]) == 2 * per)
	fsm.karma.stacks = 3
	chk("Karma Fire stacks count as burn", fsm.mech.interactions(fsm, [{"type": "BLEED"}]) == 3 * per and events.has("det:BLOODFIRE:%d" % (3 * per)))


## A parry under Undying Flame Body whose reflected fire kills the enemy ends its attack there: no next blow of the combo, no counter on a corpse.
func test_reflect_kill() -> void:
	for hits: int in [3, 1]:
		fresh()
		fsm.submit_player_action(basic())
		run_action()
		var list: Array = []
		for i: int in range(hits):
			list.append({"telegraphCueMs": 300 + 900 * i, "impactTimeMs": 700 + 900 * i, "damageMultiplier": 0.5, "canParry": true, "canDodge": true})
		fsm.active_attack = {"id": "atk_test", "hits": list}
		fsm.karma.body_turns = 2
		fsm.enemy_hp = 1
		var guard: int = 0
		while fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or not bool(fsm._flags["strikeCue"]):
			fsm.step_combat(10)
			guard += 1
			if guard > 600: break
		var res: Dictionary = fsm.submit_defense_tap("PARRY")
		chk("R%d: the parry lands and its reflect kills" % hits, bool(res.get("accepted", false)) and fsm.enemy_hp == 0)
		var st: String = BattleFSM.State.keys()[fsm.current_state]
		chk("R%d: the attack ends with the enemy (%s, blow %d)" % [hits, st, fsm.hit_index], not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE, BattleFSM.State.PLAYER_COUNTERATTACK])
