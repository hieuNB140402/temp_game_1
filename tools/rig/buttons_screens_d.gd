extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part D: a campaign battle (1-1), its dialogs and the expedition choice lists (62..80).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_d.gd -- <out dir> [battle expedition end]
##   62 battle_hud (the skill buttons, SKIP TURN, the pause button), 63 battle_hold (a skill held: its card), 64 battle_low_ap (no AP: the skills dim),
##   65 battle_defense (DODGE and PARRY up), 66 battle_execute (EXECUTE on a staggered enemy), 67 pause, 68 pause_confirm (LEAVE / KEEP FIGHTING),
##   69 blessing_pick (the cards and REROLL), 70 blessing_rerolled (the one reroll spent), 71 crossroads, 72 crossroads_offline (the ad choice shut),
##   73 crossroads_poor (the merchant shut, no Gold), 74 rest_node (pre-boss sanctuary), 75 contract (blood contract before the boss node),
##   76 victory (the victory card), 77 victory_doubled (x2 LOOT taken, greyed), 78 revive, 79 revive_offline (the ad shut), 80 defeat


func _tag() -> String: return "d"


func _groups() -> Array[String]: return ["battle", "expedition", "end"]


## A fresh run of stage 1-1 on the rich save, up to the first decision.
func _stage_battle(node: int = 0) -> Node:
	rich_save()
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", node); em.set("contract_prompted_for_node", node); em.set("battles_cleared", node)
	((em.get("nodes") as Array)[node] as Dictionary)["enemyId"] = "enemy_gargoyle"   # the draw is random: one enemy, so every run shows the same fight
	return await make_battle(48)


func g_battle() -> void:
	var sc: Node = await _stage_battle()
	var fsm: BattleFSM = battle_fsm(sc)
	var hud: BattleHUD = battle_hud(sc)
	snap(62, "battle_hud")
	var held: Button = null
	var n: int = 0
	for entry: Variant in (hud.get("_skill_btn_map") as Dictionary).values():
		n += 1
		if n == 2: held = (entry as Dictionary)["btn"] as Button
	if held == null:
		missing("a second skill button")
	else:
		held.button_down.emit()
		var g: int = 0
		var card: Control = hud.get_node_or_null("SkillDetail") as Control
		while (card == null or not card.visible) and g < 90:
			await process_frame
			g += 1
			card = hud.get_node_or_null("SkillDetail") as Control
		await _wait(14)
		snap(63, "battle_hold")
		held.button_up.emit()
		await _wait(12)
	fsm.player_ap = 0
	bus.emit_signal("player_ap_changed", 0, fsm.player_max_ap)
	await _wait(10)
	snap(64, "battle_low_ap")
	fsm.player_ap = fsm.player_max_ap
	bus.emit_signal("player_ap_changed", fsm.player_max_ap, fsm.player_max_ap)
	fsm.enemy_break = fsm.enemy_max_break
	fsm.mech.stagger(fsm)
	fsm.mech.stagger_turn = true
	bus.emit_signal("enemy_break_changed", fsm.enemy_break, fsm.enemy_max_break)
	bus.emit_signal("battle_state_changed", int(fsm.current_state))
	await _wait(22)
	snap(66, "battle_execute")
	fsm.mech.break_immune = 0
	fsm._stunned["enemy"] = false
	fsm.enemy_break = 0
	bus.emit_signal("enemy_staggered", false)
	bus.emit_signal("enemy_break_changed", 0, fsm.enemy_max_break)
	await _wait(10)
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	var tele: int = 0
	while fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH and tele < 600:
		await process_frame
		tele += 1
	await _wait(8)
	snap(65, "battle_defense")
	await run_state(fsm, BattleFSM.State.PLAYER_DECISION, 900)   # the hit lands, the turn comes round
	await _wait(10)
	var pause: PauseMenu = hud.get("_pause") as PauseMenu
	pause.open()
	await _wait(14)
	snap(67, "pause")
	pause.call("_show_confirm")
	await _wait(8)
	snap(68, "pause_confirm")
	pause.close()
	await _wait(4)


func g_expedition() -> void:
	var sc: Node = await _stage_battle()
	var fsm: BattleFSM = battle_fsm(sc)
	var ov: ExpeditionOverlay = overlay(sc)
	seed(11)   # the Blessing cards are drawn from the global RNG: the same three every run
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()   # the node is won: the loot flies, the Blessing cards come up
	await _wait(80)
	snap(69, "blessing_pick")
	seed(23)
	if not press(sc, "REROLL"): missing("REROLL")
	await _wait(70)   # the mock ad pays after a second; the cards are rolled again
	snap(70, "blessing_rerolled")
	(ov.get("_sheet") as Node).call("dismiss")   # the cards go; the next node's choice list comes up
	ov.call("_show_event_modal", false)
	await _wait(26)
	snap(71, "crossroads")
	mon.set("simulate_offline", true)
	ov.call("_show_event_modal", false)
	await _wait(22)
	snap(72, "crossroads_offline")
	mon.set("simulate_offline", false)
	sm.data["currencies"]["gold"] = 0
	ov.call("_show_event_modal", false)
	await _wait(22)
	snap(73, "crossroads_poor")
	sm.data["currencies"]["gold"] = 12000
	ov.call("_show_event_modal", true)
	await _wait(22)
	snap(74, "rest_node")
	ov.call("_show_contract_modal", "BOSS")
	await _wait(26)
	snap(75, "contract")


func g_end() -> void:
	rich_save()
	em.call("start_stage_expedition", 1, 1)
	var last: int = (em.get("nodes") as Array).size() - 1
	em.set("node_index", last); em.set("contract_prompted_for_node", -1)
	((em.get("nodes") as Array)[last] as Dictionary)["enemyId"] = "enemy_malvok"
	var sc: Node = await make_battle(40)   # the last node: a Blood Contract is offered first
	await _wait(30)
	if not press(sc, "DECLINE"): missing("DECLINE CONTRACT")
	await _wait(20)
	var fsm: BattleFSM = battle_fsm(sc)
	await run_state(fsm, BattleFSM.State.PLAYER_DECISION)
	await _wait(10)
	fsm.player_hp = 0
	fsm._enter_post_action_check()   # the hero falls: Second Wind first
	await _wait(40)
	snap(78, "revive")
	mon.set("simulate_offline", true)
	bus.emit_signal("battle_state_changed", int(fsm.current_state))
	await _wait(14)
	snap(79, "revive_offline")
	mon.set("simulate_offline", false)
	fsm.resolve_revive(false)
	await _wait(40)
	snap(80, "defeat")
	sc.queue_free()
	await _wait(6)
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", last); em.set("contract_prompted_for_node", last)
	((em.get("nodes") as Array)[last] as Dictionary)["enemyId"] = "enemy_malvok"
	sc = await make_battle(40)
	fsm = battle_fsm(sc)
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()
	await _wait(70)
	snap(76, "victory")
	if not press(sc, "DoubleLootBtn"): missing("DoubleLootBtn")
	await _wait(60)   # the mock ad pays after a second
	snap(77, "victory_doubled")
