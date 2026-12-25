extends SceneTree
## Aldric's skill tree on Home (demo capture): a save with Aldric picked, a few nodes bought, three skills equipped, then the tree
## popup opened and two nodes selected (a branch start and Thiên Tru Thiết Trảm), one picture each.
##   godot --path . --resolution 1080x1920 -s res://tools/rig/aldric_tree_shot.gd -- <out dir>


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "user://tree"
	DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.set("save_path", "user://aldric_tree_tmp.dat")
	sm.call("reset_save")
	sm.get("data")["roster"]["selectedHeroId"] = "hero_aldric_veyr"
	SaveMigration.sync_roster(sm.get("data"), root.get_node("DataManager"))
	sm.call("add_currency", "hellEmber", 90, false)
	sm.call("add_currency", "gold", 3000, false)
	var stm: Node = root.get_node("SkillTreeManager")
	for nid: String in ["n_rend", "n_pierce", "n_bulwark"]:
		print("unlock ", nid, " ", stm.call("unlock", "hero_aldric_veyr", nid))
	for sid: String in ["sk_aldric_pierce", "sk_aldric_ram"]:
		stm.call("toggle_equip", "hero_aldric_veyr", sid)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(40): await process_frame
	home.call("_open_skill_tree")
	for i: int in range(30): await process_frame
	root.get_viewport().get_texture().get_image().save_png(out + "/tree_0.png")
	var pop: Node = home.find_children("*", "SkillTreePopup", true, false)[0]
	for nid: String in ["n_collapse", "n_heaven"]:
		pop.set("_sel", nid); pop.call("_refresh")
		for i: int in range(10): await process_frame
		root.get_viewport().get_texture().get_image().save_png(out + "/tree_%s.png" % nid)
	sm.call("reset_save")
	quit(0)
