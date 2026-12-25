extends SceneTree
## A hero's entrance with its sounds, for a movie: HERO=<id> godot --path <copy> --resolution 540x960 --fixed-fps 60 --write-movie <file>.avi -s res://tools/rig/enter_sound.gd . No music.
func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager"); var em: Node = root.get_node("ExpeditionManager")
	sm.save_path = "user://enter_tmp.dat"
	sm.reset_save(); Loc.apply_env()
	var hero: String = OS.get_environment("HERO")
	if not (sm.data["roster"]["unlockedHeroes"] as Array).has(hero): (sm.data["roster"]["unlockedHeroes"] as Array).append(hero)
	sm.data["roster"]["selectedHeroId"] = hero
	root.get_node("AudioManager").call("set_music_volume", 0.0)
	em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); em.set("battles_cleared", 0)
	((em.get("nodes") as Array)[0] as Dictionary)["enemyId"] = "enemy_gargoyle"
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(210): await process_frame
	quit()
