extends SceneTree
## Every skill's detail panel of one hero on one sheet: -- <out png> <hero id>  (BLADE_LANG=vi)
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	Loc.apply_env()
	var dm: Node = root.get_node("DataManager")
	var stm: Node = root.get_node("SkillTreeManager")
	var back := ColorRect.new()
	back.color = Color("0c090f"); back.size = Vector2(2160, 2460)
	root.add_child(back)
	var i: int = 0
	for n: Dictionary in (stm.call("get_tree_def", a[1]) as Dictionary)["nodes"]:
		var sk: Dictionary = dm.call("get_skill", str(n["skillId"]))
		var p := SkillTreeDetail.new()
		p.position = Vector2(20 + (i % 2) * 1070, 10 + (i / 2) * 408); p.size = Vector2(1044, 396)
		back.add_child(p)
		p.show_skill({"skill": str(n["skillId"]), "sk": sk, "name": str(sk["name"]), "desc": str(n["desc"]), "level": 1, "equipped": true, "next": SkillLevels.at(sk, 2), "mechanic": (dm.call("get_hero", a[1]) as Dictionary).get("mechanicConfig", {})})
		i += 1
	for f: int in range(8): await process_frame
	root.get_viewport().get_texture().get_image().save_png(a[0])
	print("DONE")
	quit()
