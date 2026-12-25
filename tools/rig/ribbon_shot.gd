extends "res://tools/rig/end_shot.gd"
## The title ribbon and the signs of the fight, true size: `plate` (YOUR TURN, ENEMY TURN, the pause), `sky` (the marks under the moon, phase by phase), `map` (the crypt), `rules`.
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/ribbon_shot.gd -- <out dir> <group>

func _tag() -> String: return "rb" + str(OS.get_process_id())
func _groups() -> Array[String]: return ["plate", "sky", "map", "rules"]
func rec(name_: String) -> void: root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, name_])


func hero(id: String) -> void:
	rich_save({"all_cleared": true})
	(sm.data["currencies"] as Dictionary)["hellEmber"] = 99999
	(sm.data["roster"] as Dictionary)["unlockedHeroes"] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
	(sm.data["roster"] as Dictionary)["selectedHeroId"] = id
	var stm: Node = root.get_node("SkillTreeManager")
	for i: int in 5:
		for nd: Dictionary in (stm.call("get_tree_def", id) as Dictionary).get("nodes", []): stm.call("unlock", id, str(nd["id"]))


func g_plate() -> void:
	hero("hero_aldric_veyr"); em.call("start_stage_expedition", 1, 7)
	var hud: BattleHUD = await fight()
	var t: TurnPlate = hud._turn_plate
	for foe: bool in [false, true]:
		if t._tw != null: t._tw.kill()
		t._on = true; t._foe = foe; t._run(foe)
		for i: int in range(120):
			await process_frame
			if t._plate.visible and absf(t._plate.position.x - (t.size.x - t._plate.size.x) * 0.5) < 9.0: break
		rec("foe" if foe else "your")
		if t._tw != null: t._tw.kill()
		t.visible = false; t._on = false
	hud._pause.open(); await _wait(20); rec("pause"); hud._pause.close(); paused = false


func g_sky() -> void:
	hero("hero_aldric_veyr"); em.call("start_stage_expedition", 4, 1)
	var hud: BattleHUD = await fight()
	for k: int in range(4):
		hud.fsm.run_fx.sky.round_no = k; await _wait(40); rec("sky_%d" % k)


func g_map() -> void:
	for tier: int in [1, 2, 3]:
		hero("hero_aldric_veyr")
		var pick: int = 1
		for sd: int in range(1, 400):
			var tr0: TreasureRun = TreasureRun.begin(tier, sd); var kinds: Dictionary = {}
			for row: Variant in tr0.rows():
				for nd: Variant in row as Array: kinds[str((nd as Dictionary)["type"])] = true
			TreasureRun.store()["run"] = {}
			if kinds.has("TRAP") and kinds.has("BATTLE") and kinds.has("ALTAR"): pick = sd; break
		em.call("start_treasure", tier, pick)
		await make_battle(48, false); await _wait(30); rec("map_%d" % tier); await _clean()


func g_rules() -> void:
	hero("hero_aldric_veyr"); em.call("start_bossrush", "CURSED")
	var hud: BattleHUD = await fight(); await _wait(20); rec("mode")
	hud._exp_overlay._rules_btn.pressed.emit(); await _wait(20); rec("rules"); paused = false
