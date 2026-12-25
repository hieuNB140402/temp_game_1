extends "res://tools/rig/buttons_screens_base.gd"
## The events between two nodes on their boards (EventBoard), at any window size: 1 cursed chest, 2 merchant, 3 merchant after a purchase, 4 altar, 5 to 7 the
## Abyss milestone (Blessing, rest, Curse picked), 8 the chains broken, 9 the merchant of tier 3.
##   <Xvfb and Vulkan, see CLAUDE.md> Godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/event_shot.gd -- <out dir>
func _tag() -> String: return "ev"
func _groups() -> Array[String]: return ["treasure", "tier3", "abyss"]

func _walk(sc: Node, tr: TreasureRun, id: String) -> void:
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if ((nd as Dictionary)["links"] as Array).has(id): tr.run["pos"] = str((nd as Dictionary)["id"]); tr.run["pending"] = ""
	TreasureOverlay.show_map(overlay(sc)); await _wait(16)
	(sc.find_child("MapNode_" + id.replace(":", "_"), true, false) as Button).pressed.emit(); await _wait(60)

func _maps(tier: int, want: Array[String]) -> Dictionary:
	for sd: int in range(1, 600):
		var found: Dictionary = {}
		var tr: TreasureRun = TreasureRun.begin(tier, sd)
		for row: Variant in tr.rows():
			for nd: Variant in row as Array:
				var ty: String = str((nd as Dictionary)["type"]); var id: String = str((nd as Dictionary)["id"])
				if ty in ["MERCHANT", "ALTAR"] or ty == "CHEST" and bool(TreasureEvents.chest_info(tr, id)["cursed"]): found[ty] = id
		TreasureRun.store()["run"] = {}
		if want.all(func(k: String) -> bool: return found.has(k)): em.call("start_treasure", tier, sd); return found
	return {}

func _tap(sc: Node, id: String) -> void: (overlay(sc)._board.find_child(id, true, false) as Button).pressed.emit()

func g_treasure() -> void:
	rich_save()
	var at: Dictionary = _maps(2, ["CHEST", "MERCHANT", "ALTAR"])
	var sc: Node = await make_battle(48, false); await _wait(20)
	var tr: TreasureRun = em.get("treasure") as TreasureRun; tr.bag()["gold"] = 420; em.set("persistent_hp", 512)
	await _walk(sc, tr, at["MERCHANT"]); snap(2, "merchant")
	_tap(sc, "EventMain"); await _wait(20); snap(3, "merchant_bought")
	await _walk(sc, tr, at["ALTAR"]); snap(4, "altar")
	await _walk(sc, tr, at["CHEST"]); snap(1, "chest")
	_tap(sc, "EventMain"); await _wait(16); snap(8, "chest_opened"); await _wait(90)

func g_tier3() -> void:
	rich_save()
	var at: Dictionary = _maps(3, ["MERCHANT"])
	var sc: Node = await make_battle(48, false); await _wait(20)
	var tr: TreasureRun = em.get("treasure") as TreasureRun; tr.bag()["gold"] = 5200
	await _walk(sc, tr, at["MERCHANT"]); _tap(sc, "EventTile_relic"); await _wait(4); snap(9, "merchant_tier3")

func g_abyss() -> void:
	rich_save(); em.call("start_abyss", 7)
	var ab: AbyssRun = em.get("abyss") as AbyssRun
	for f: int in range(1, 5): ab.on_clear(ab.role_of(f)); em.call("advance_to_next_node")
	var sc: Node = await make_battle(48); seed(11)
	battle_fsm(sc).enemy_hp = 0; battle_fsm(sc)._enter_post_action_check(); await _wait(170)
	snap(5, "abyss"); _tap(sc, "EventTile_rest"); await _wait(4); snap(6, "abyss_rest"); _tap(sc, "EventTile_curse"); await _wait(4); snap(7, "abyss_curse")
