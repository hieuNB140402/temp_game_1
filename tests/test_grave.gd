extends SceneTree
## Headless tests for Veyrath's Mưa Khí Mộ Địa (VeyrathGrave, data/enemies.json "atk_veyrath_grave"): the four hits' Tử Khí (mist, first
## spikes and the phantom scythe: +1 each, so a turn that all lands leaves 3), the second spikes taking a turn off every hero buff (Undying
## Flame Body, the Asura Realm, the fire shield, a skill's self buff; one that reaches 0 ends, the realm back to Ash, a self
## buff's stats come off), nothing when he has none or the hit is dodged, and the hits' defences (3 dodge only, the phantom parry or dodge).
## Real enemy turns through step_combat.
##   godot --headless --path . -s tests/test_grave.gd        (prints GRAVETEST pass=N fail=M)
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
	fsm.player_max_hp = 100000
	fsm.player_hp = 100000
	events.clear()


func grave() -> Dictionary:
	for a: Variant in fsm.enemy_data.get("attacks", []):
		if str((a as Dictionary).get("id", "")) == "atk_veyrath_grave": return a as Dictionary
	return {}


## One enemy turn of the attack; plan[i] = "NONE", "PARRY" or "DODGE" for hit i (tapped on the impact). Returns the tap results.
func turn(plan: Array) -> Array:
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION: fsm.step_combat(10)
	fsm.active_attack = fsm.moves.shaped(fsm, grave())
	fsm.skip_turn()
	var out: Array = []
	var tapped: Dictionary = {}
	var guard: int = 0
	while guard < 3000 and not (fsm.current_state == BattleFSM.State.PLAYER_DECISION and tapped.size() > 0):
		guard += 1
		fsm.step_combat(10)
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)):
			tapped[i] = true
			var want: String = str(plan[i])
			out.append("HIT" if want == "NONE" else str(fsm.submit_defense_tap(want).get("result", "")))
	return out


func _initialize() -> void:
	await process_frame
	root.get_node("EventBus").connect("enemy_passive", func(kind: String, v: int) -> void: events.append("%s:%d" % [kind, v]))
	fresh()
	var atk: Dictionary = grave()
	chk("the attack exists, four hits, stays put", atk.size() > 0 and (atk["hits"] as Array).size() == 4 and str(atk.get("approach", "")) == "none")
	var hits: Array = atk.get("hits", [])
	chk("mist and both spikes dodge only, the phantom parry and dodge", not bool(hits[0]["canParry"]) and not bool(hits[1]["canParry"])
			and not bool(hits[2]["canParry"]) and bool(hits[3]["canParry"]) and bool(hits[3]["canDodge"]))
	chk("multipliers 0.35 / 0.4 / 0.42 / 0.68", is_equal_approx(float(hits[0]["damageMultiplier"]), 0.35) and is_equal_approx(float(hits[1]["damageMultiplier"]), 0.4)
			and is_equal_approx(float(hits[2]["damageMultiplier"]), 0.42) and is_equal_approx(float(hits[3]["damageMultiplier"]), 0.68))
	# a turn that all lands, with Undying Flame Body up (2 turns)
	fsm.karma.body_turns = 2
	var res: Array = turn(["NONE", "NONE", "NONE", "NONE"])
	chk("all four landed", res == ["HIT", "HIT", "HIT", "HIT"])
	chk("Tử Khí 3 after the turn", EnemyPassives.miasma_stacks(fsm._statuses["player"]) == 3)
	chk("the second spikes took a turn off Undying Flame Body, the hero's turn start the other", fsm.karma.body_turns == 0)
	chk("one grave_buffs event with one buff", events.count("grave_buffs:1") == 1)
	chk("its entry: FLAME BODY 2 > 1", VeyrathGrave.last.size() == 1 and int(VeyrathGrave.last[0]["before"]) == 2 and int(VeyrathGrave.last[0]["after"]) == 1)
	# every kind of buff at once
	fresh()
	fsm.karma.body_turns = 3
	fsm.karma.realm_turns = 1
	fsm.karma.stance = KarmaCombat.Stance.REALM
	fsm.karma.shield = 2
	fsm.karma.shield_turns = 1
	var atk0: int = int(fsm.player_stats["attack"])
	var par0: int = int(fsm.player_stats["parryWindowMs"])
	SkillEffects.on_cast({"id": "test_guard", "selfBuff": {"turns": 1, "parryWindowMs": 45, "atkPct": 0.2}}, fsm.player_stats, fsm._buffs, fsm._statuses["player"])
	SkillEffects.on_cast({"id": "test_long", "selfBuff": {"turns": 3, "atkPct": 0.1}}, fsm.player_stats, fsm._buffs, fsm._statuses["player"])
	var n: int = VeyrathGrave.shorten(fsm, 1)
	chk("five buffs shortened", n == 5 and VeyrathGrave.last.size() == 5)
	chk("Flame Body 3 -> 2", fsm.karma.body_turns == 2)
	chk("the realm ran out: back to Ash", fsm.karma.realm_turns == 0 and fsm.karma.stance == KarmaCombat.Stance.ASH)
	chk("the shield ran out: its layers are gone", fsm.karma.shield_turns == 0 and fsm.karma.shield == 0)
	chk("the 1-turn self buff ended, its stats off; the 3-turn one is at 2", fsm._buffs.size() == 1 and int((fsm._buffs[0] as Dictionary)["turns"]) == 2
			and int(fsm.player_stats["parryWindowMs"]) == par0 and int(fsm.player_stats["attack"]) == atk0 + int((fsm._buffs[0] as Dictionary)["atkDelta"]))
	# nothing to shorten, and a dodged second spikes
	fresh()
	events.clear()
	chk("no buffs: nothing happens", VeyrathGrave.shorten(fsm, 1) == 0 and events.is_empty())
	fresh()
	fsm.karma.body_turns = 2
	res = turn(["DODGE", "DODGE", "DODGE", "PARRY"])
	chk("the mist and the spikes dodged, the phantom parried", res[0] in ["DODGE", "PERFECT_DODGE"] and res[2] in ["DODGE", "PERFECT_DODGE"] and res[3] in ["PARRY", "PERFECT_PARRY"])
	chk("a dodged second spikes leaves the buff (the hero's turn start still ticks it)", fsm.karma.body_turns == 1 and not events.has("grave_buffs:1"))
	chk("no Tử Khí when nothing lands", EnemyPassives.miasma_stacks(fsm._statuses["player"]) == 0)
	res = turn(["PARRY", "NONE", "NONE", "NONE"])
	chk("the mist cannot be parried", res[0] == "MISS_WINDOW")   # a slip: the blow still lands, in its own time
	print("GRAVETEST pass=%d fail=%d" % [ok, bad])
	quit()
