extends "res://tools/rig/buttons_screens_base.gd"
## The road of a run in every mode, and the step to the next node (run it like buttons_screens_*.gd; the groups can run side by side).
func _tag() -> String: return "road%d" % OS.get_process_id()
func _groups() -> Array[String]: return ["bossrush", "abyss", "survival", "trial", "treasure", "bounty", "stage"]

func _fight() -> ExpeditionOverlay:
	var scn: Node = keep((load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate())
	root.add_child(scn); current_scene = scn
	await _wait(80)
	return scn.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay

func _run(k: int, id: String, start: Callable, step: bool) -> void:
	rich_save(); start.call()
	var ov: ExpeditionOverlay = await _fight()
	snap(k, id)
	if step:
		ov._rail.finish(); await _wait(20)
		ov._step_to_next_node()
		await _wait(26); snap(k + 1, id + "_step")
		await _wait(60); snap(k + 2, id + "_next")
	print(id, " road ", ov._rail.kinds, " at ", ov._rail.at, " chip ", ov._chip.visible, " ", ov._floor_lbl.text if ov._floor_lbl.visible else "", " ", ov._strip_lbl.text if ov._strip_lbl.visible else "")
	paused = false; em.set("active_run", false)

func g_bossrush() -> void: await _run(10, "bossrush", func() -> void: em.call("start_bossrush", "CURSED"), true)
func g_abyss() -> void: await _run(20, "abyss", func() -> void: em.call("start_abyss", 7); (em.get("abyss") as AbyssRun).floor_num = 47, true)
func g_survival() -> void: await _run(30, "survival", func() -> void: em.call("start_survival", 41); (em.get("survival") as SurvivalRun).wave = 5, true)
func g_trial() -> void: await _run(40, "trial", func() -> void: em.call("start_trial", 8), false)
func g_bounty() -> void: await _run(50, "bounty", func() -> void: em.call("start_bounty", 0), false)
func g_stage() -> void: await _run(60, "stage", func() -> void: em.call("start_stage_expedition", 1, 3), false)
func g_treasure() -> void:
	rich_save(); em.call("start_treasure", 2, 7)
	var ov: ExpeditionOverlay = await _fight()
	snap(70, "map")
	for i: int in 3:
		var tr: TreasureRun = em.get("treasure") as TreasureRun
		tr.goto(tr.choices()[0]); tr.finish_node(); ov.refresh_strip(); await _wait(30)
	snap(71, "map3")
	print("treasure ", ov._rail.kinds, " at ", ov._rail.at)
	em.set("active_run", false)
