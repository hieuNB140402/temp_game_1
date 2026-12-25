extends SceneTree
## The skill screen of every hero: `-- <out dir>`; one picture for each hero and state, 1080 x 1920 (TALL=1: 1080 x 2340).
func _initialize() -> void:
	await process_frame
	var tall: bool = OS.get_environment("TALL") == "1"
	var sm: Node = root.get_node("SaveManager"); var stm: Node = root.get_node("SkillTreeManager")
	sm.set("save_path", "user://skill_tour.dat")
	for hid: String in ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]:
		for mode: String in (["rich"] if tall else ["rich", "closed", "call", "passive"]):
			sm.call("reset_save"); Loc.apply_env()
			var d: Dictionary = sm.get("data")
			d["currencies"]["gold"] = 52340 if mode != "closed" else 300; d["currencies"]["gems"] = 1280; d["currencies"]["hellEmber"] = 250 if mode != "closed" else 10
			var nodes: Array = (stm.call("get_tree_def", hid) as Dictionary)["nodes"]
			var second: Array = nodes.filter(func(n: Dictionary) -> bool: return int(n["tier"]) == 2)
			if mode != "closed":
				d["currencies"]["gold"] = 99999; stm.call("unlock", hid, str(second[0]["id"]))
				for i: int in 2: stm.call("level_up", hid, str(nodes[0]["skillId"]))
			if mode == "call": stm.call("toggle_equip", hid, str(second[0]["skillId"]))
			var pop := SkillTreePopup.new()
			root.add_child(pop); pop.open_for(hid)
			for i: int in 6: await process_frame
			if mode == "closed": pop.call("_on_pick", str(nodes[2 if hid != "hero_valeria_veyr" else 1]["id"]))
			if mode == "call": pop.call("_on_pick", str(second[0]["id"])); pop.set("_calling", true); pop.call("_refresh")
			if mode == "passive": (pop.find_child("PassiveBar", true, false) as Button).pressed.emit()
			for i: int in (24 if mode == "passive" else 6): await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/tour_%s_%s%s.png" % [OS.get_cmdline_user_args()[0], hid, mode, "_tall" if tall else ""])
			pop.queue_free(); await process_frame
	quit()
