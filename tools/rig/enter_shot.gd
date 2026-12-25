extends "res://tools/rig/battle_read_shot.gd"
## A hero's entrance, from the first frame of the fight to the skills.  HERO=<id> FOE=<id> EVERY=<n> [ONLY_FOE=1] xvfb-run ... --fixed-fps 60 -s tools/rig/enter_shot.gd -- <out dir>

func _groups() -> Array[String]: return ["enter"]


func _env(key: String, other: String) -> String: return OS.get_environment(key) if OS.has_environment(key) else other


func g_enter() -> void:
	rich_save({"both_heroes": true})
	var hero: String = _env("HERO", "hero_aldric_veyr")
	if not (sm.data["roster"]["unlockedHeroes"] as Array).has(hero): (sm.data["roster"]["unlockedHeroes"] as Array).append(hero)
	(sm.data["roster"] as Dictionary)["selectedHeroId"] = hero
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = _env("FOE", "enemy_gargoyle")
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()   # make_battle waits a while: the start would be missed
	root.add_child(sc); current_scene = sc
	var hud: BattleHUD = battle_hud(sc)
	var every: int = maxi(1, int(_env("EVERY", "2")))
	var ready_for: int = 0
	for i: int in range(600):
		if i % every == 0: root.get_texture().get_image().save_png("%s/f_%04d.png" % [OS.get_cmdline_user_args()[0], i])
		await process_frame
		if OS.get_environment("ONLY_FOE") == "1" and UnitEntrance.of(hud.hero_actor) != null: UnitEntrance.of(hud.hero_actor).finish()   # as at the later nodes of a run
		if hud.decision_box.visible: ready_for += 1
		if ready_for > 20: break
	var rv: RigView = hud.hero_actor.rig_view()
	if (rv.rig.meta.get("fx_points", {}) as Dictionary).has("palm"): print("PALM ", rv.point_world("palm") - hud.hero_actor.global_position)
	print("ENTER frames to the skills: ", ready_for > 20)
