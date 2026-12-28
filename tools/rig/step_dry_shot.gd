extends "res://tests/test_fight_flow.gd"
## Netherworld Step on an enemy with STACKS=<n> Karma Fire, each second frame: -- <out dir>
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	var d: Dictionary = sm.call("create_default_save"); d["tutorial"]["step"] = "DONE"; d["tutorial"]["seen"] = ["RULES"]; d["settings"]["language"] = "vi"
	(d["roster"]["unlockedHeroes"] as Array).append("hero_hellfire_samurai"); d["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	sm.set("save_path", "user://step_dry.dat"); sm.set("data", d); Loc.set_language("vi")
	em.call("start_stage_expedition", 1, 1); await _battle(0); await _ready_to_act()
	fsm.hero_data["skillIds"] = (fsm.hero_data["skillIds"] as Array) + ["sk_karma_step"]
	fsm.player_ap = 9; fsm.karma.stacks = int(OS.get_environment("STACKS")); fsm.karma.notify()
	await _frames(20)
	fsm.submit_player_action("sk_karma_step")
	DirAccess.make_dir_recursive_absolute(OS.get_cmdline_user_args()[0])
	for i: int in range(64):
		await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/s_%03d.png" % [OS.get_cmdline_user_args()[0], i])
	quit()
