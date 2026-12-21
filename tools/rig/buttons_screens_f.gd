extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part F: the Boss Rush, Survival Arena and Treasure Hunt screens inside the battle scene (91..99).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_f.gd -- <out dir> [bossrush survival treasure]
##   91 bossrush_pick (after a boss: the three cards), 92 bossrush_clear (AGAIN / RETURN HOME), 93 bossrush_fall (TRY AGAIN / RETURN HOME),
##   94 survival_pick (wave 5 milestone: rest or spoils), 95 survival_fall (AGAIN / RETURN HOME),
##   96 treasure_map (RETURN HOME, the node buttons), 97 treasure_chest (BREAK THE CHAINS / LEAVE IT SEALED), 98 treasure_merchant (items, MOVE ON),
##   99 treasure_cleared (the keeper beaten: RETURN HOME)


func _tag() -> String: return "f"


func _groups() -> Array[String]: return ["bossrush", "survival", "treasure"]


func _kill(fsm: BattleFSM) -> void:
	seed(11)   # rolls that use the global RNG (Blessing cards, loot) come out the same every run
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()


func _fall(fsm: BattleFSM) -> void:
	fsm.player_hp = 0
	fsm._enter_post_action_check()
	await _wait(30)
	if fsm.current_state == BattleFSM.State.REVIVE_PROMPT: fsm.resolve_revive(false)


func _rush(at: int) -> Node:
	rich_save({"all_cleared": true})
	em.call("start_bossrush", "NORMAL", 41)
	em.set("node_index", at)
	return await make_battle(48)


func g_bossrush() -> void:
	var sc: Node = await _rush(0)
	_kill(battle_fsm(sc))
	await _wait(110)
	snap(91, "bossrush_pick")
	sc.queue_free()
	await _wait(6)
	sc = await _rush(2)
	var r: BossRushRun = em.get("rush") as BossRushRun
	for i: int in 2: r.on_clear(i)   # the first two bosses fell before: their shares are in the pot
	r.beaten = 2
	_kill(battle_fsm(sc))
	await _wait(130)
	snap(92, "bossrush_clear")
	sc.queue_free()
	await _wait(6)
	sc = await _rush(1)
	(em.get("rush") as BossRushRun).on_clear(0)
	await _fall(battle_fsm(sc))
	await _wait(80)
	snap(93, "bossrush_fall")


func _survival(w: int, affixes: Array) -> Node:
	rich_save({"all_cleared": true})
	em.call("start_survival", 41)
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	r.wave = w
	var n: Dictionary = r.node()
	var list: Array = []
	for id: Variant in affixes:
		for a: Variant in SurvivalRun.cfg()["affixes"] as Array:
			if str((a as Dictionary)["id"]) == str(id): list.append(a)
	n["affixes"] = list
	(em.get("nodes") as Array)[0] = n
	return await make_battle(48)


func g_survival() -> void:
	var sc: Node = await _survival(5, ["GUARD"])
	_kill(battle_fsm(sc))
	await _wait(130)
	snap(94, "survival_pick")
	sc.queue_free()
	await _wait(6)
	sc = await _survival(3, ["FURY"])
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	for w: int in [1, 2]:
		r.wave = w
		r.on_clear()
	r.wave = 3
	await _fall(battle_fsm(sc))
	await _wait(80)
	snap(95, "survival_fall")


## A map seed with a cursed chest, a merchant and an altar (the review seed of the Treasure Hunt demo).
func _treasure_seed() -> int:
	for sd: int in range(1, 400):
		var tr: TreasureRun = TreasureRun.begin(2, sd)
		var types: Array[String] = []
		var cursed: bool = false
		for row: Variant in tr.rows():
			for nd: Variant in row as Array:
				types.append(str((nd as Dictionary)["type"]))
				if str((nd as Dictionary)["type"]) == "CHEST" and bool(TreasureEvents.chest_info(tr, str((nd as Dictionary)["id"]))["cursed"]): cursed = true
		TreasureRun.store()["run"] = {}
		if cursed and types.has("TRAP") and types.has("MERCHANT") and types.has("ALTAR") and types.has("ELITE"): return sd
	return 7


func _first(tr: TreasureRun, type: String, cursed_only: bool = false) -> String:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if str((nd as Dictionary)["type"]) != type: continue
			if cursed_only and not bool(TreasureEvents.chest_info(tr, str((nd as Dictionary)["id"]))["cursed"]): continue
			return str((nd as Dictionary)["id"])
	return ""


## The hero on a node of the row below `id`, the map shown, then `id` tapped.
func _walk_to(sc: Node, tr: TreasureRun, id: String) -> void:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if ((nd as Dictionary)["links"] as Array).has(id):
				tr.run["pos"] = str((nd as Dictionary)["id"]); tr.run["pending"] = ""
				if not tr.visited(tr.pos()): (tr.run["visited"] as Array).append(tr.pos())
	TreasureOverlay.show_map(overlay(sc))
	await _wait(24)
	var b: Button = sc.find_child("MapNode_" + id.replace(":", "_"), true, false) as Button
	if b == null: missing("MapNode_" + id)
	else: b.pressed.emit()
	await _wait(24)


func g_treasure() -> void:
	rich_save()
	var seed_used: int = _treasure_seed()
	rich_save()
	em.call("start_treasure", 2, seed_used)
	var sc: Node = await make_battle(48, false)
	await _wait(30)
	snap(96, "treasure_map")
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	await _walk_to(sc, tr, _first(tr, "CHEST", true))
	await _wait(10)
	snap(97, "treasure_chest")
	press(sc, "LEAVE IT SEALED")
	await _wait(30)
	tr.bag()["gold"] = 620
	await _walk_to(sc, tr, _first(tr, "MERCHANT"))
	await _wait(10)
	snap(98, "treasure_merchant")
	press(sc, "MOVE ON")
	await _wait(20)
	tr.bag().merge({"gold": 1100, "upgradeStones": 46, "gems": 18, "standardKeys": 1}, true)
	var last: Array = tr.rows()[tr.rows().size() - 1] as Array
	await _walk_to(sc, tr, str((last[0] as Dictionary)["id"]))
	var fsm: BattleFSM = battle_fsm(sc)
	await run_state(fsm, BattleFSM.State.PLAYER_DECISION)
	_kill(fsm)
	await _wait(130)
	snap(99, "treasure_cleared")
