extends SceneTree
## The Hero tab, Home and the Shop with Althea unlocked and active: <out>/ui_*.png
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://althea_ui_tmp.dat"
	sm.reset_save(); Loc.apply_env()
	(sm.data["roster"]["unlockedHeroes"] as Array).append("hero_althea_cineris")
	sm.data["roster"]["selectedHeroId"] = "hero_althea_cineris"
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home); current_scene = home
	for t: String in ["HOME", "HERO", "SHOP"]:
		home.switch_tab(t)
		for i: int in range(25): await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/ui_%s.png" % [out, t.to_lower()])
	var tree := SkillTreePopup.new()
	root.add_child(tree)
	tree.open_for("hero_althea_cineris")
	for i: int in range(25): await process_frame
	root.get_viewport().get_texture().get_image().save_png(out + "/ui_tree.png")
	quit()
