extends "res://tools/modes/treasure_shot.gd"
## The Treasure Hunt's map alone, one still a scene: -- <out dir> <tier>:<hero id>:<rows walked>[:frames]...  (saves <tier>_<hero>_<rows>.png; with frames, a tap at the end)


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	for i: int in range(2): await process_frame
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://treasure_map_shot_tmp.dat"
	for s: String in args.slice(1):
		var p: PackedStringArray = s.split(":")
		_t_save(10); for i: int in range(1, 6): sm.data["progression"]["clearedStages"]["2:%d" % i] = true
		var roster: Dictionary = sm.data["roster"]; roster["selectedHeroId"] = p[1]
		if not (roster["unlockedHeroes"] as Array).has(p[1]): (roster["unlockedHeroes"] as Array).append(p[1])
		em.call("start_treasure", int(p[0]), 21 + int(p[0]))
		var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
		for i: int in range(20): await process_frame
		var tr: TreasureRun = em.get("treasure") as TreasureRun
		for i: int in range(int(p[2])):
			var next: String = tr.choices()[(i * 7) % tr.choices().size()]
			tr.run["pos"] = next; tr.run["pending"] = ""; (tr.run["visited"] as Array).append(next)
		TreasureOverlay.show_map(_overlay())
		for i: int in range(20): await process_frame
		var tag: String = "%s_%s_%s" % [p[0], p[1], p[2]]
		_snap("%s/%s.png" % [out, tag])
		if p.size() > 3:
			DirAccess.make_dir_recursive_absolute(out + "/" + tag)
			var f: int = await _frames(out + "/" + tag, int(p[3]), 0)
			(current_scene.find_child("MapNode_" + tr.choices()[0].replace(":", "_"), true, false) as Button).pressed.emit()
			await _frames(out + "/" + tag, 22, f)
		sc.queue_free(); current_scene = null
		for i: int in range(4): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE"); quit()
