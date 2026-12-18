extends SceneTree
## Phase 3 (state and flow): run effects (Blessings, contract, mutators as data), the hero's state carried across expedition
## nodes, and the one-step reward after a won node (loot into the bag, Blessing cards, next node, one summary at the end).
##   godot --headless --path . -s tests/test_run.gd        (prints RUNTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0


func chk(name: String, cond: bool) -> void:
	if cond:
		ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func _wait(sec: float) -> void:
	await create_timer(sec, true).timeout


func _fsm(sc: Node) -> BattleFSM:
	for n: Node in sc.find_children("*", "BattleFSM", true, false):
		return n as BattleFSM
	return null


func _bare_fsm(hero: String, ch: int, st: int) -> BattleFSM:
	var f := BattleFSM.new()
	f.auto_process = false
	root.add_child(f)
	f.start_battle(hero, ch, st)
	f.force_crit_override = 0
	return f


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_run_tmp.dat"
	sm.reset_save()
	var dm: Node = root.get_node("DataManager")
	var em: Node = root.get_node("ExpeditionManager")

	# ---------------------------------------------------------------- run effects: stat bonuses
	var fx: RunEffects = RunEffects.build([dm.get_blessing("bl_iron_resolve"), dm.get_blessing("bl_keen_reflex"), dm.get_blessing("bl_iron_resolve")],
		{"id": "c", "parryPenaltyMs": 30, "enemyAtkMult": 1.4}, "NONE")
	var m: Dictionary = fx.mods()
	chk("bonuses sum: two Ashen Edge = +36% attack", is_equal_approx(float(m["atkPct"]), 0.36))
	chk("parry window: +25 blessing - 30 contract = -5 (an int)", typeof(m["parryWindowMs"]) == TYPE_INT and int(m["parryWindowMs"]) == -5)
	chk("the contract's enemy attack multiplier", is_equal_approx(fx.enemy_atk_mult(), 1.4))
	chk("sources are tagged", fx.effects.size() == 4 and str(fx.effects[3]["source"]) == "CONTRACT")
	chk("Poison Miasma is a data mutator", not (dm.get_mutator("POISON_MIASMA") as Dictionary).is_empty() and (dm.get_mutator("NONE") as Dictionary).is_empty())
	chk("no blessing carries the old parry stat keys", dm.get_all_blessings().all(func(b: Dictionary) -> bool: return not (b["bonuses"] as Dictionary).has("parryHealPct") and not (b["bonuses"] as Dictionary).has("parryBonusAp")))

	# ---------------------------------------------------------------- run effects: triggers (mutator)
	var f: BattleFSM = _bare_fsm("hero_hellfire_samurai", 2, 1)   # a Poison Miasma stage
	chk("a single battle picks up the stage mutator", f.run_fx.mutator == "POISON_MIASMA" and f.run_fx.effects.size() == 1)
	f.player_hp = f.player_max_hp
	var hp0: int = f.player_hp
	f.run_fx.fire("turn_start", f, {"player": true})
	chk("miasma: -5% Max HP at the hero's turn start", f.player_hp == hp0 - maxi(1, roundi(float(f.player_max_hp) * 0.05)))
	var hp1: int = f.player_hp
	f.run_fx.fire("turn_start", f, {"player": false})
	chk("miasma: nothing on the enemy's turn", f.player_hp == hp1)
	f.player_hp = 1
	f.run_fx.fire("turn_start", f, {"player": true})
	chk("miasma never kills (stops at 1 HP)", f.player_hp == 1)
	f.player_hp = 100
	(f._statuses["player"] as Array).append({"type": "BURN", "damagePerTurn": 10, "duration": 2})
	f.current_state = BattleFSM.State.ENEMY_HIT_RESOLVE
	PlayerActionResolver.on_parry(f, "PARRY")
	chk("miasma: a plain parry neither heals nor cleanses", f.player_hp == 100 and (f._statuses["player"] as Array).size() == 1)
	PlayerActionResolver.on_parry(f, "PERFECT_PARRY")
	chk("miasma: a perfect parry cleanses and heals 5%", (f._statuses["player"] as Array).is_empty() and f.player_hp == 100 + maxi(1, roundi(float(f.player_max_hp) * 0.05)))
	f.queue_free()

	# ---------------------------------------------------------------- run effects: triggers (blessings)
	f = _bare_fsm("hero_hellfire_samurai", 1, 1)
	var bl_fx: RunEffects = RunEffects.build([dm.get_blessing("bl_infernal_aegis")], {}, "NONE")
	f.run_fx = bl_fx
	f.player_hp = 50
	f.player_ap = 2
	PlayerActionResolver.on_parry(f, "PARRY")
	chk("Infernal Aegis: parry heals 8% Max HP", f.player_hp == mini(f.player_max_hp, 50 + maxi(1, roundi(float(f.player_max_hp) * 0.08))))
	chk("Infernal Aegis: parry +1 base AP, the stance's bonus, +1 blessing AP", f.player_ap == 2 + 1 + f.karma.parry_ap_bonus() + 1)
	f.queue_free()

	# ---------------------------------------------------------------- carry across nodes
	em.call("start_stage_expedition", 1, 3)   # N, N, E, ELITE, R, BOSS
	chk("a new run carries nothing", (em.call("carry_for_next_node") as Dictionary).is_empty())
	f = BattleFSM.new()
	f.auto_process = false
	root.add_child(f)
	f.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), em.call("get_current_node"), em.call("run_effects"), em.call("carry_for_next_node"), false)
	var k: KarmaCombat = f.karma
	chk("first node starts fresh (full HP, Tàn Tro)", f.player_hp == f.player_max_hp and k.stance == KarmaCombat.Stance.ASH)
	var base_atk: int = int(f.player_stats["attack"])
	SkillEffects.on_cast({"id": "test_buff", "selfBuff": {"turns": 3, "atkPct": 0.2}}, f.player_stats, f._buffs, f._statuses["player"])
	var buffed_atk: int = int(f.player_stats["attack"])
	(f._statuses["player"] as Array).append({"type": "BLEED", "damagePerTurn": 7, "duration": 2})
	f.player_hp = 61
	f.player_ap = 7
	k.stance = KarmaCombat.Stance.PURGATORY
	k.shield = 2; k.shield_turns = 2; k.realm_turns = 2; k.body_turns = 3
	k.stacks = 6; k.mark_turns = 2; k.brittle_turns = 2
	em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f))
	em.call("advance_to_next_node")
	chk("node 2 is a battle", str((em.call("get_current_node") as Dictionary).get("type")) == "BATTLE")
	f.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), em.call("get_current_node"), em.call("run_effects"), em.call("carry_for_next_node"), false)
	k = f.karma
	# the next node opens with the hero's next turn, so everything counts down once, as in any turn: the bleed bites (-7),
	# the buff 3 -> 2 turns, the shield 2 -> 1, the realm 2 -> 1, Bất Diệt 3 -> 2
	chk("HP and AP carry (the bleed ticks once at the turn start)", f.player_hp == 61 - 7 and f.player_ap == 7)
	chk("the buff carries with its turns and its attack", f._buffs.size() == 1 and int((f._buffs[0] as Dictionary)["turns"]) == 2 and int(f.player_stats["attack"]) == buffed_atk and buffed_atk > base_atk)
	chk("statuses on the hero carry with their turns", (f._statuses["player"] as Array).size() == 1 and int((f._statuses["player"][0] as Dictionary)["duration"]) == 1)
	chk("stance, shield, realm and Bất Diệt carry", k.stance == KarmaCombat.Stance.PURGATORY and k.shield == 2 and k.shield_turns == 1 and k.realm_turns == 1 and k.body_turns == 2)
	chk("what was on the old enemy is gone", k.stacks == 0 and k.mark_turns == 0 and k.brittle_turns == 0 and (f._statuses["enemy"] as Array).is_empty())
	# the buff is not counted twice: carrying again keeps the same attack
	em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f))
	em.call("advance_to_next_node")   # EVENT
	em.call("advance_to_next_node")   # ELITE
	f.start_expedition_node("hero_hellfire_samurai", em.get("stage_data"), em.call("get_current_node"), em.call("run_effects"), em.call("carry_for_next_node"), false)
	chk("a carried buff is applied once, not stacked", int(f.player_stats["attack"]) == buffed_atk and f._buffs.size() == 1)
	chk("the bag: 2 of 4 battles' share of the stage loot", (em.call("bag_totals") as Dictionary)["gold"] == roundi(210.0 * 0.5))
	em.call("record_battle_clear", f.player_hp, f.player_ap, RunCarry.capture(f))
	chk("an elite's +4 stones and Hell Ember go into the bag", int((em.get("bonus_loot") as Dictionary)["upgradeStones"]) == 4 and int((em.get("bonus_loot") as Dictionary).get("hellEmber", 0)) > 0)
	em.call("start_stage_expedition", 1, 3)
	chk("a new run drops the carry and the bag", (em.call("carry_for_next_node") as Dictionary).is_empty() and int((em.call("bag_totals") as Dictionary)["gold"]) == 0)
	f.queue_free()

	# ---------------------------------------------------------------- the reward step in the real battle scene
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	em.call("start_stage_expedition", 1, 3)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc)
	current_scene = sc
	for i: int in range(40):
		await process_frame
	var fsm: BattleFSM = _fsm(sc)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	var ov: ExpeditionOverlay = hud.get("_exp_overlay") as ExpeditionOverlay
	var sheet: RewardSheet = ov.find_child("RewardSheet", true, false) as RewardSheet
	chk("scene, overlay and sheet are there", fsm != null and ov != null and sheet != null and not sheet.visible)
	fsm.player_hp = 77
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()
	await process_frame
	chk("a won node shows no victory dialog", fsm.current_state == BattleFSM.State.BATTLE_VICTORY and not (hud.get("modal_overlay") as Control).visible)
	await _wait(0.15)
	var flying: int = 0
	for n: Node in ov.get_children():
		if n is TextureRect: flying += 1
	chk("loot icons fly from the enemy", flying >= 2)
	await _wait(0.5)
	chk("the Blessing cards are up (no full-screen dialog)", sheet.visible and not (ov.get("_backdrop") as Control).visible)
	var cards: Array[Button] = []
	for n: Node in sheet.find_children("Bless_*", "Button", true, false):
		cards.append(n as Button)
	chk("three cards, each a big touch target", cards.size() == 3 and cards.all(func(b: Button) -> bool: return b.size.y >= 300.0))
	await _wait(0.6)
	var bag: Dictionary = ov.get("_bag")
	chk("the bag shows the node's share once the loot lands", (bag["gold"] as Label).text == str(int((em.call("bag_totals") as Dictionary)["gold"])) and int((em.call("bag_totals") as Dictionary)["gold"]) > 0)
	var before_bl: int = (em.get("active_blessings") as Array).size()
	cards[0].pressed.emit()
	await _wait(0.6)
	chk("a tap picks the Blessing", (em.get("active_blessings") as Array).size() == before_bl + 1)
	var hp_pct: float = float(((em.get("active_blessings") as Array).back() as Dictionary).get("bonuses", {}).get("maxHpPct", 0.0))
	var carried: int = 77 + (maxi(1, roundi(77.0 * hp_pct)) if hp_pct > 0.0 else 0)   # a Max HP Blessing (Crypt Ward) adds its share of the HP (ExpeditionOverlay)
	chk("... and the next node starts at once with the HP carried (%d / %d, expected %d)" % [fsm.player_hp, fsm.player_max_hp, carried], int(em.get("node_index")) == 1 and fsm.current_state == BattleFSM.State.PLAYER_DECISION and fsm.player_hp == carried)
	chk("the sheet is gone", not sheet.visible)

	# an ad for the cards: no pick while it plays, and a late reward does not reopen the cards on the next node
	var mon: Node = root.get_node("MonetizationManager")
	ov.call("_open_blessing_picker", "ELITE", false)
	await _wait(0.5)
	cards.clear()
	for n: Node in sheet.find_children("Bless_*", "Button", true, false): cards.append(n as Button)
	var held_bl: int = (em.get("active_blessings") as Array).size()
	ov.call("_request_ad", "blessing_take_two")
	cards[0].pressed.emit()
	await _wait(0.1)
	chk("no pick while the take-two ad plays", (em.get("active_blessings") as Array).size() == held_bl)
	await _wait(float(mon.get("mock_ad_delay_sec")) + 0.3)
	chk("take two: the title asks for two", (sheet.get("_title") as Label).text == "CHOOSE 2 BLESSINGS" and sheet.visible)
	ov.set("_pending_ad", "blessing_reroll")
	ov.call("_step_to_next_node")
	await _wait(0.4)
	root.get_node("EventBus").emit_signal("ad_reward_granted", "blessing_reroll")
	await _wait(0.3)
	chk("a late reroll reward does not reopen the cards", not sheet.visible)

	# the last node: the victory card is the run's one summary
	em.set("node_index", (em.get("nodes") as Array).size() - 1)
	fsm.enemy_hp = 0
	fsm.current_state = BattleFSM.State.PLAYER_ACTION
	fsm._enter_post_action_check()
	await _wait(0.2)
	chk("the final node shows the summary card", (hud.get("victory_card") as Control).visible and not sheet.visible)
	chk("... with the run line", (hud.get("loot_summary_lbl") as Label).text.contains("Run: 6 nodes"))

	print("RUNTEST pass=%d fail=%d" % [ok, bad])
	sm.save_path = "user://test_run_tmp.dat"
	quit(1 if bad > 0 else 0)
