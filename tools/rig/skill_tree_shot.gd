extends SceneTree
## Captures the skill screen of each hero: -- <out dir> [mode, all when left out]. "rich": some skills open, two levelled, money at hand.
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	var stm: Node = root.get_node("SkillTreeManager")
	sm.set("save_path", "user://skill_tree_shot.dat")
	for hid: String in ["hero_hellfire_samurai", "hero_aldric_veyr", "hero_althea_cineris", "hero_valeria_veyr"]:
		for mode: String in ["rich", "locked", "call"]:
			if a.size() > 1 and mode != a[1]: continue
			sm.call("reset_save")
			Loc.apply_env()
			var d: Dictionary = sm.get("data")
			if not (d["roster"]["unlockedHeroes"] as Array).has(hid): (d["roster"]["unlockedHeroes"] as Array).append(hid)
			d["roster"]["selectedHeroId"] = hid
			d["currencies"]["gold"] = 52340; d["currencies"]["gems"] = 1280; d["currencies"]["hellEmber"] = 250
			var nodes: Array = (stm.call("get_tree_def", hid) as Dictionary)["nodes"]
			var row1: Array = nodes.filter(func(n: Dictionary) -> bool: return int(n["tier"]) == 2)
			stm.call("unlock", hid, str(row1[0]["id"])); stm.call("level_up", hid, str(nodes[0]["skillId"])); stm.call("level_up", hid, str(nodes[0]["skillId"]))
			if mode == "call": stm.call("toggle_equip", hid, str(row1[0]["skillId"]))
			var pop := SkillTreePopup.new()
			root.add_child(pop)
			pop.open_for(hid)
			for i: int in range(6): await process_frame
			if mode == "locked":   # a long text, and every scroll moved
				pop.call("_on_pick", "n_guard" if hid == "hero_hellfire_samurai" else str(row1[1]["id"]))
				for i: int in range(4): await process_frame
				for s: ScrollContainer in pop.find_children("*", "ScrollContainer", true, false): s.scroll_vertical = 40 if s.size.y < 300.0 else 9999
			if mode == "call": pop.set("_calling", true); pop.call("_refresh")
			for i: int in range(6): await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [a[0], hid, mode])
			pop.queue_free()
			await process_frame
	print("DONE")
	quit()
