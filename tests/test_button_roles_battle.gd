extends SceneTree
## Phase 4A ROLE AUDIT, part 2 (docs/ai_specs/10_redesign.md section 7): the battle HUD, the pause dialog, the end dialogs (revive, victory,
## defeat), the Blessing / Curse sheet and the choice lists of every mode (Crossroads, Rest, Blood Contract, Abyss, Trial Tower, Bounty
## Hunt, Boss Rush, Survival Arena, Treasure Hunt). The checks live in tests/button_audit.gd; part 1 is tests/test_button_roles.gd.
##   godot --headless --fixed-fps 30 --path . -s tests/test_button_roles_battle.gd        (prints BUTTONROLES2 pass=N fail=M)

const Audit = preload("res://tests/button_audit.gd")

var a: Audit


func _initialize() -> void:
	a = Audit.new(self)
	await a.wait(2)
	await t_battle()
	await t_end_modals()
	await t_expedition()
	await t_abyss()
	await t_trial()
	await t_bounty()
	await t_bossrush()
	await t_survival()
	await t_treasure()
	a.finish()
	print("BUTTONROLES2 pass=%d fail=%d" % [a.ok, a.bad])
	quit(1 if a.bad > 0 else 0)


func _overlay(sc: Node) -> ExpeditionOverlay:
	for n: Node in sc.find_children("*", "ExpeditionOverlay", true, false): return n as ExpeditionOverlay
	return null


## The choice list of a mode's modal: the overlay's button box.
func _choices(sc: Node) -> Node:
	var ov: ExpeditionOverlay = _overlay(sc)
	var es: EndScreen = (sc.get_node("HUD") as BattleHUD).end_screen
	if es.is_visible_in_tree(): return es
	return ov.get("_board") as Node if ov != null else sc


func _stage_battle(node: int = 0) -> Node:
	a.rich_save()
	a.em.call("start_stage_expedition", 1, 1)
	a.em.set("node_index", node); a.em.set("contract_prompted_for_node", node); a.em.set("battles_cleared", node)
	((a.em.get("nodes") as Array)[node] as Dictionary)["enemyId"] = "enemy_gargoyle"
	return await a.make_battle(48)


func t_battle() -> void:
	var sc: Node = await _stage_battle()
	var fsm: BattleFSM = a.battle_fsm(sc)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	var frames: int = 0
	while not hud.decision_box.visible and frames < 400:   # the fighters come in and YOUR TURN goes by first
		await a.wait(1)
		frames += 1
	a.chk("Battle: the skills are up", hud.decision_box.visible)
	a.screen("Battle HUD", hud, false)
	var dodge: Button = hud.find_child("DodgeBtn", true, false) as Button
	var parry: Button = hud.find_child("ParryBtn", true, false) as Button
	a.chk("Battle: DODGE (cyan) and PARRY (gold) keep their accent, they are not roles", dodge.has_meta(&"btn_accent") and parry.has_meta(&"btn_accent") and not dodge.has_meta(&"btn_role") and not parry.has_meta(&"btn_role"))
	a.chk("Battle: the pause button is a secondary kit button", Audit.role_of(hud.find_child("PauseBtn", true, false) as Button) == "secondary")
	a.chk("Battle: SKIP TURN is secondary", Audit.role_of(hud.find_child("SkipTurnBtn", true, false) as Button) == "secondary")
	var kinds: Array[String] = []
	for entry: Variant in (hud.get("_skill_btn_map") as Dictionary).values():
		kinds.append(Audit.role_of((entry as Dictionary)["btn"] as Button))
	a.chk("Battle: the basic attack is the one primary skill, the others are secondary  %s" % str(kinds), kinds.count("primary") == 1 and kinds.count("secondary") == kinds.size() - 1)
	fsm.enemy_break = fsm.enemy_max_break
	fsm.mech.stagger(fsm)
	fsm.mech.stagger_turn = true
	a.bus.emit_signal("enemy_break_changed", fsm.enemy_break, fsm.enemy_max_break)
	a.bus.emit_signal("battle_state_changed", int(fsm.current_state))
	await a.wait(22)
	var ex: Button = hud.find_child("ExecuteBtn", true, false) as Button
	a.chk("Battle: EXECUTE is primary (an attack), blood red is for abandon and give up", ex != null and Audit.role_of(ex) == "primary" and ex.is_visible_in_tree())
	a.screen("Battle HUD with EXECUTE up", hud, false)
	var pause: PauseMenu = hud.get("_pause") as PauseMenu
	pause.open()
	await a.wait(14)
	a.screen("Pause", pause.get("_card") as Node)
	a.expect("Pause", pause, "RESUME", "primary")
	a.expect("Pause", pause, "LEAVE THE FIGHT", "secondary")
	pause.call("_show_confirm")
	await a.wait(8)
	a.screen("Pause, leave the battle?", pause.get("_card") as Node)
	a.expect("Pause confirm", pause, "LEAVE", "danger")
	a.expect("Pause confirm", pause, "KEEP FIGHTING", "primary")
	pause.close()
	await a.clean()


func t_end_modals() -> void:
	var sc: Node = await _stage_battle()
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	var want: Dictionary = {
		"Second Wind": [RunEnd.revive, {"ReviveAdBtn": "reward", "GiveUpBtn": "secondary"}],
		"Victory": [RunEnd.victory, {"DoubleLootBtn": "reward", "NextStageBtn": "primary", "ContinueBtn": "secondary"}],
		"Defeat": [RunEnd.defeat, {"RetryBtn": "primary", "HomeBtn": "secondary"}]}
	for what: String in want:
		if what == "Defeat": hud.fsm.change_state(BattleFSM.State.BATTLE_DEFEAT); await a.wait(ceili(30.0 * HeroStateFx.death_secs(hud.hero_actor)) + 6)   # it waits for his fall
		else: ((want[what] as Array)[0] as Callable).call(hud)
		await a.wait(4)
		a.screen(what, hud.end_screen)
		var btns: Dictionary = (want[what] as Array)[1] as Dictionary
		for btn: String in btns:
			a.chk("%s: %s is %s" % [what, btn, str(btns[btn])], Audit.role_of(hud.end_screen.find_child(btn, true, false) as Button) == str(btns[btn]))
	a.mon.set("simulate_offline", true)
	RunEnd.revive(hud)
	await a.wait(4)
	var ad: Button = hud.end_screen.find_child("ReviveAdBtn", true, false) as Button
	a.chk("Second Wind: with the ad shut it shows the locked reward face and dims", ad.disabled and ad.get_theme_stylebox("disabled") == ButtonKit.box("reward", "locked") and ButtonKit.is_dimmed(ad) == ad.is_visible_in_tree())
	a.mon.set("simulate_offline", false)
	await a.clean()


func t_expedition() -> void:
	var sc: Node = await _stage_battle()
	var fsm: BattleFSM = a.battle_fsm(sc)
	var ov: ExpeditionOverlay = _overlay(sc)
	seed(11)
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()
	await a.wait(80)
	var sheet: Node = ov.get("_sheet") as Node
	a.screen("Blessing pick", sheet, false)
	a.expect("Blessing pick", sheet, "REROLL", "reward")
	a.chk("Blessing pick: the cards are cards, not role buttons", a.cards.has("a choice between two fights: a card with its picture"))
	sheet.call("dismiss")
	ov.call("_show_event_modal", false)
	await a.wait(26)
	a.screen("Crossroads", _overlay(sc).get("_sheet") as Node, false)
	a.mon.set("simulate_offline", true)
	ov.call("_show_event_modal", false)
	await a.wait(22)
	a.screen("Crossroads, offline (the ad choice locked)", _overlay(sc).get("_sheet") as Node, false)
	a.mon.set("simulate_offline", false)
	a.sm.data["currencies"]["gold"] = 0
	ov.call("_show_event_modal", false)
	await a.wait(22)
	a.screen("Crossroads, no Gold (the merchant locked)", _overlay(sc).get("_sheet") as Node, false)
	ov.call("_show_event_modal", true)
	await a.wait(22)
	a.screen("Rest node", _overlay(sc).get("_sheet") as Node, false)
	sc.queue_free()
	await a.wait(6)
	a.rich_save()
	a.em.call("start_stage_expedition", 1, 1)
	var last: int = (a.em.get("nodes") as Array).size() - 1
	a.em.set("node_index", last); a.em.set("contract_prompted_for_node", -1)
	((a.em.get("nodes") as Array)[last] as Dictionary)["enemyId"] = "enemy_malvok"
	sc = await a.make_battle(40)
	await a.wait(30)
	a.screen("Blood Contract", _overlay(sc).get("_sheet") as Node, false)
	await a.clean()


func _abyss(floor_num: int) -> Node:
	a.rich_save()
	a.em.call("start_abyss", 7)
	var ab: AbyssRun = a.em.get("abyss") as AbyssRun
	for f: int in range(1, floor_num):
		ab.on_clear(ab.role_of(f))
		a.em.call("advance_to_next_node")
	return await a.make_battle(48)


func t_abyss() -> void:
	var sc: Node = await _abyss(5)
	a.kill_enemy(a.battle_fsm(sc))
	await a.wait(130)
	a.screen("Abyss milestone", _choices(sc))
	a.expect("Abyss milestone", sc, "CHOOSE", "primary")
	var board: EventBoard = _overlay(sc)._board
	(board.find_child("EventTile_rest", true, false) as Button).pressed.emit()
	a.expect_exact("Abyss milestone, rest picked", sc, "REST", "primary")
	(board.find_child("EventTile_curse", true, false) as Button).pressed.emit()
	a.expect("Abyss milestone, a Curse picked", sc, "TAKE A CURSE", "special")
	a.expect("Abyss milestone", sc, "RETREAT", "secondary")
	a.press(sc, "TAKE A CURSE")
	await a.wait(44)
	var sheet: Node = _overlay(sc).get("_sheet") as Node
	a.screen("Abyss Curse cards", sheet, false)
	a.chk("Abyss Curse cards: the way back is secondary", a.find(sheet, "BACK") == null or Audit.role_of(a.find(sheet, "BACK")) == "secondary")
	sc.queue_free()
	await a.wait(6)
	sc = await _abyss(8)
	await a.fall(a.battle_fsm(sc))
	await a.wait(60)
	a.screen("Abyss fall", _choices(sc))
	a.expect("Abyss fall", sc, "KEEP IT ALL", "reward")
	a.expect("Abyss fall", sc, "LEAVE", "secondary")
	a.press(sc, "LEAVE")
	await a.wait(40)
	a.screen("Abyss summary", _choices(sc))
	a.expect("Abyss summary", sc, "RETURN HOME", "secondary")
	await a.clean()


func _trial(f: int) -> Node:
	a.rich_save()
	for k: int in range(1, f):
		TrialRun.begin(k)
		TrialRun.on_clear(k)
	a.em.call("start_trial", f)
	return await a.make_battle(48)


func t_trial() -> void:
	var sc: Node = await _trial(2)
	a.kill_enemy(a.battle_fsm(sc))
	await a.wait(130)
	a.screen("Trial won", _choices(sc))
	a.expect("Trial won", sc, "FLOOR", "primary")
	a.expect("Trial won", sc, "RETURN HOME", "secondary")
	sc.queue_free()
	await a.wait(6)
	sc = await _trial(4)
	await a.fall(a.battle_fsm(sc))
	await a.wait(60)
	a.screen("Trial fall", _choices(sc))
	a.expect("Trial fall", sc, "RETRY", "primary")
	a.expect("Trial fall", sc, "RETURN HOME", "secondary")
	sc.queue_free()
	await a.wait(6)
	sc = await _trial(4)
	for i: int in range(TrialRun.tries_left()): TrialRun.begin(4)
	await a.fall(a.battle_fsm(sc))
	await a.wait(60)
	a.screen("Trial fall, no tries left", _choices(sc))
	a.expect("Trial fall, no tries", sc, "+1 TRY", "reward")
	await a.clean()


func _bounty(i: int) -> Node:
	a.rich_save()
	BountyRun.on_clear(2)
	a.em.call("start_bounty", i)
	return await a.make_battle(48)


func t_bounty() -> void:
	var sc: Node = await _bounty(0)
	var w: BountyWatch = BountyOverlay.watch(_overlay(sc))
	if w != null: w.conds.assign(w.conds.filter(func(c: Dictionary) -> bool: return not str(c["id"]) in ["execution", "perfects"]))
	a.kill_enemy(a.battle_fsm(sc))
	await a.wait(130)
	a.screen("Bounty won", _choices(sc))
	a.expect("Bounty won", sc, "NEXT", "primary")
	a.expect("Bounty won", sc, "RETURN HOME", "secondary")
	sc.queue_free()
	await a.wait(6)
	sc = await _bounty(1)
	await a.fall(a.battle_fsm(sc))
	await a.wait(80)
	a.screen("Bounty failed", _choices(sc))
	a.expect("Bounty failed", sc, "RETRY", "primary")
	a.expect("Bounty failed", sc, "RETURN HOME", "secondary")
	await a.clean()


func _rush(at: int) -> Node:
	a.rich_save({"all_cleared": true})
	a.em.call("start_bossrush", "NORMAL", 41)
	a.em.set("node_index", at)
	return await a.make_battle(48)


func t_bossrush() -> void:
	var sc: Node = await _rush(0)
	a.kill_enemy(a.battle_fsm(sc))
	await a.wait(110)
	var sheet: Node = _overlay(sc).get("_sheet") as Node
	a.screen("Boss Rush pick", sheet, false)
	sc.queue_free()
	await a.wait(6)
	sc = await _rush(2)
	var r: BossRushRun = a.em.get("rush") as BossRushRun
	for i: int in 2: r.on_clear(i)
	r.beaten = 2
	a.kill_enemy(a.battle_fsm(sc))
	await a.wait(130)
	a.screen("Boss Rush clear", _choices(sc))
	a.expect("Boss Rush clear", sc, "AGAIN", "primary")
	a.expect("Boss Rush clear", sc, "RETURN HOME", "secondary")
	sc.queue_free()
	await a.wait(6)
	sc = await _rush(1)
	(a.em.get("rush") as BossRushRun).on_clear(0)
	await a.fall(a.battle_fsm(sc))
	await a.wait(80)
	a.screen("Boss Rush fall", _choices(sc))
	a.expect("Boss Rush fall", sc, "TRY AGAIN", "primary")
	a.expect("Boss Rush fall", sc, "RETURN HOME", "secondary")
	await a.clean()


func _survival(w: int) -> Node:
	a.rich_save({"all_cleared": true})
	a.em.call("start_survival", 41)
	(a.em.get("survival") as SurvivalRun).wave = w
	return await a.make_battle(48)


func t_survival() -> void:
	var sc: Node = await _survival(5)
	a.kill_enemy(a.battle_fsm(sc))
	await a.wait(130)
	var ov: ExpeditionOverlay = _overlay(sc)
	var sheet: Node = ov.get("_sheet") as Node
	a.screen("Survival pick (a choice list or a sheet)", _choices(sc) if sheet == null or not sheet.visible else sheet, false)
	sc.queue_free()
	await a.wait(6)
	sc = await _survival(3)
	var r: SurvivalRun = a.em.get("survival") as SurvivalRun
	for w: int in [1, 2]:
		r.wave = w
		r.on_clear()
	r.wave = 3
	await a.fall(a.battle_fsm(sc))
	await a.wait(80)
	a.screen("Survival fall", _choices(sc))
	a.expect("Survival fall", sc, "AGAIN", "primary")
	a.expect("Survival fall", sc, "RETURN HOME", "secondary")
	await a.clean()


func t_treasure() -> void:
	a.rich_save()
	var tr_seed: int = 7
	for sd: int in range(1, 400):
		var probe: TreasureRun = TreasureRun.begin(2, sd)
		var types: Array[String] = []
		var cursed: bool = false
		for row: Variant in probe.rows():
			for nd: Variant in row as Array:
				types.append(str((nd as Dictionary)["type"]))
				if str((nd as Dictionary)["type"]) == "CHEST" and bool(TreasureEvents.chest_info(probe, str((nd as Dictionary)["id"]))["cursed"]): cursed = true
		TreasureRun.store()["run"] = {}
		if cursed and types.has("MERCHANT") and types.has("ELITE"):
			tr_seed = sd
			break
	a.rich_save()
	a.em.call("start_treasure", 2, tr_seed)
	var sc: Node = await a.make_battle(48)
	await a.wait(30)
	a.screen("Treasure map", sc.find_child("TreasureMap", true, false) if sc.find_child("TreasureMap", true, false) != null else sc, false)
	a.chk("Treasure map: RETURN HOME is secondary, the map nodes are bare tap targets", Audit.role_of(a.find(sc, "RETURN HOME")) == "secondary" and a.cards.has("a map node: no frame, its caption shows if it can be picked"))
	var tr: TreasureRun = a.em.get("treasure") as TreasureRun
	var chest: String = _first(tr, "CHEST", true)
	await _walk_to(sc, tr, chest)
	a.screen("Treasure chest event", _choices(sc))
	a.expect("Treasure chest", sc, "BREAK THE CHAINS", "special")
	a.expect("Treasure chest", sc, "LEAVE IT SEALED", "secondary")
	a.press(sc, "LEAVE IT SEALED")
	await a.wait(30)
	tr.bag()["gold"] = 620
	await _walk_to(sc, tr, _first(tr, "MERCHANT"))
	a.screen("Treasure merchant", _choices(sc))
	a.expect("Treasure merchant", sc, "MOVE ON", "secondary")
	a.press(sc, "MOVE ON")
	await a.wait(20)
	var altar: String = _first(tr, "ALTAR")
	if not altar.is_empty():
		await _walk_to(sc, tr, altar)
		a.screen("Treasure altar", _choices(sc))
		a.expect("Treasure altar", sc, "WALK ON", "secondary")
		a.press(sc, "WALK ON")
		await a.wait(20)
	tr.bag().merge({"gold": 1100, "upgradeStones": 46, "gems": 18, "standardKeys": 1}, true)
	var last: Array = tr.rows()[tr.rows().size() - 1] as Array
	await _walk_to(sc, tr, str((last[0] as Dictionary)["id"]))
	var fsm: BattleFSM = a.battle_fsm(sc)
	await a.run_state(fsm, BattleFSM.State.PLAYER_DECISION)
	a.kill_enemy(fsm)
	await a.wait(130)
	a.screen("Treasure cleared", _choices(sc))
	a.expect("Treasure cleared", sc, "RETURN HOME", "secondary")
	await a.clean()


func _first(tr: TreasureRun, type: String, cursed_only: bool = false) -> String:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if str((nd as Dictionary)["type"]) != type: continue
			if cursed_only and not bool(TreasureEvents.chest_info(tr, str((nd as Dictionary)["id"]))["cursed"]): continue
			return str((nd as Dictionary)["id"])
	return ""


func _walk_to(sc: Node, tr: TreasureRun, id: String) -> void:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if ((nd as Dictionary)["links"] as Array).has(id):
				tr.run["pos"] = str((nd as Dictionary)["id"]); tr.run["pending"] = ""
				if not tr.visited(tr.pos()): (tr.run["visited"] as Array).append(tr.pos())
	TreasureOverlay.show_map(_overlay(sc))
	await a.wait(24)
	var b: Button = sc.find_child("MapNode_" + id.replace(":", "_"), true, false) as Button
	if b != null: b.pressed.emit()
	await a.wait(24)
