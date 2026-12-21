extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4B (language), worker S3: the mode screens the button captures do not reach: the hold cards of the Bounty / Boss Rush / Trial sheets and the
## calls (toasts) at the start of a fight of every mode. Same helpers as buttons_screens_*.gd; run it like them (BLADE_LANG=vi for Vietnamese):
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/loc_modes_shots.gd -- <out dir> [cards calls]
##   71 bounty_card, 72 bossrush_card, 73 trial_card, 74 bounty_call, 75 bossrush_call, 76 survival_call, 77 trial_call, 78 cursed_call, 79 treasure_altar


func _tag() -> String: return "s3"


func _groups() -> Array[String]: return ["cards", "calls"]


func g_cards() -> void:
	rich_save({"all_cleared": true})
	var home: MainHome = await make_home("MODES")
	var modes: ModesTab = home.modes_view
	modes.open_bounty()
	await _wait(26)
	var bs: BountySheet = last_of(home.popup_host, "BountySheet") as BountySheet
	bs._card.open(bs._list.get_child(2), BountyRun.today()[2])
	await _wait(14)
	snap(71, "bounty_card")
	bs._on_close()
	await _wait(6)
	modes.open_bossrush()
	await _wait(26)
	var rs: BossRushSheet = last_of(home.popup_host, "BossRushSheet") as BossRushSheet
	rs._card.open(rs._list.get_child(3), "CURSED")
	await _wait(14)
	snap(72, "bossrush_card")
	rs._on_close()
	await _wait(6)
	for f: int in range(1, 4):
		TrialRun.begin(f)
		TrialRun.on_clear(f)
	modes.open_trial()
	await _wait(26)
	var ts: TrialSheet = last_of(home.popup_host, "TrialSheet") as TrialSheet
	ts._card.open(ts._list.get_child(ts._list.get_child_count() - 1), 1)
	await _wait(14)
	snap(73, "trial_card")
	ts._on_close()
	await _wait(6)


func _call_shot(num: int, shot_name: String, frames: int = 40) -> Node:
	var sc: Node = await make_battle(frames, false)
	await _wait(8)
	snap(num, shot_name)
	return sc


func g_calls() -> void:
	rich_save({"all_cleared": true})
	em.call("start_bounty", 2)
	var sc: Node = await _call_shot(74, "bounty_call")
	sc.queue_free()
	await _wait(6)
	rich_save({"all_cleared": true})
	em.call("start_bossrush", "CURSED", 41)
	sc = await _call_shot(75, "bossrush_call")
	sc.queue_free()
	await _wait(6)
	rich_save({"all_cleared": true})
	em.call("start_survival", 41)
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	r.wave = 1
	var n: Dictionary = r.node()
	var list: Array = []
	for a: Variant in SurvivalRun.cfg()["affixes"] as Array:
		if ["REGEN", "HEX"].has(str((a as Dictionary)["id"])): list.append(a)
	n["affixes"] = list
	(em.get("nodes") as Array)[0] = n
	sc = await _call_shot(76, "survival_call")
	sc.queue_free()
	await _wait(6)
	rich_save({"all_cleared": true})
	em.call("start_trial", 6)
	sc = await _call_shot(77, "trial_call")
	sc.queue_free()
	await _wait(6)
	rich_save({"all_cleared": true})
	em.call("start_stage_expedition", 1, 3, ["cu_wrath", "cu_iron_hide", "cu_hastened"])
	sc = await _call_shot(78, "cursed_call")
	sc.queue_free()
	await _wait(6)
	rich_save()
	em.call("start_treasure", 2, 7)
	sc = await make_battle(48, false)
	await _wait(30)
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	var altar: String = ""
	for row: Variant in tr.rows():
		for nd: Variant in row as Array:
			if str((nd as Dictionary)["type"]) == "ALTAR" and altar.is_empty(): altar = str((nd as Dictionary)["id"])
	if altar.is_empty(): missing("an ALTAR on the map of seed 7")
	else:
		for row: Variant in tr.rows():
			for nd: Variant in row as Array:
				if ((nd as Dictionary)["links"] as Array).has(altar):
					tr.run["pos"] = str((nd as Dictionary)["id"]); tr.run["pending"] = ""
		TreasureOverlay.show_map(overlay(sc))
		await _wait(24)
		var b: Button = sc.find_child("MapNode_" + altar.replace(":", "_"), true, false) as Button
		if b != null: b.pressed.emit()
		await _wait(30)
		snap(79, "treasure_altar")
