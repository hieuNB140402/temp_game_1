extends SceneTree
## The battle backgrounds in real fights, one picture a scenario.
## godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s res://tools/rig/bg_shot.gd -- <out dir> <hero id> <scenario> ...
## A scenario is STAGE:<ch>:<st>[:<turns>] (the hero passes that many turns first), ABYSS:<floor>, TRIAL:<floor>, BOUNTY:<i>, BOSSRUSH:<variant>, SURVIVAL.

func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	await process_frame
	await process_frame
	Loc.apply_env()
	var sm: Node = root.get_node("SaveManager")
	var em: Node = root.get_node("ExpeditionManager")
	sm.save_path = "user://bg_tmp.dat"; sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = a[1]
	for i: int in range(2, a.size()):
		var p: PackedStringArray = a[i].split(":")
		match p[0]:
			"STAGE": em.call("start_stage_expedition", int(p[1]), int(p[2]))
			"ABYSS":
				em.call("start_abyss", 5)
				(em.get("abyss") as AbyssRun).floor_num = int(p[1])
			"TRIAL": em.call("start_trial", int(p[1]))
			"BOUNTY": em.call("start_bounty", int(p[1]))
			"BOSSRUSH": em.call("start_bossrush", p[1], 5)
			"SURVIVAL": em.call("start_survival", 5)
		em.set("contract_prompted_for_node", 0)
		var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
		root.add_child(sc); current_scene = sc
		var fsm: BattleFSM = sc.find_children("*", "BattleFSM", true, false)[0] as BattleFSM
		for f: int in range(75): await process_frame
		for t: int in range(int(p[3]) if p.size() > 3 else 0):
			fsm.skip_turn(); await process_frame
			for f: int in range(400):
				fsm.player_hp = fsm.player_max_hp
				await process_frame
				if fsm.current_state == BattleFSM.State.PLAYER_DECISION: break
			for f: int in range(55): await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[0], a[i].replace(":", "_")])
		print("shot ", a[i], " ", BattleBackdrop.name_for(em))
		sc.queue_free(); await process_frame
		em.set("active_run", false)
	quit()
