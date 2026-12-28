extends "res://tests/test_fight_flow.gd"
## Asura Realm in a real fight of 3-1 against the Welltaster: the cast, the enemy's turn and the hero's next one, each second frame: -- <out dir>
func _initialize() -> void: _go.call_deferred()
func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	var d: Dictionary = sm.call("create_default_save"); d["tutorial"]["step"] = "DONE"; d["tutorial"]["seen"] = ["RULES"]; d["settings"]["language"] = "vi"
	(d["roster"]["unlockedHeroes"] as Array).append("hero_hellfire_samurai"); d["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	sm.set("save_path", "user://realm_floor.dat"); sm.set("data", d); Loc.set_language("vi")
	em.call("start_stage_expedition", 3, 1); await _battle(0); await _ready_to_act()
	fsm.start_expedition_node("hero_hellfire_samurai", fsm.stage_data, {"type": "BATTLE", "role": "NORMAL", "enemyId": "enemy_welltaster"}, RunEffects.build([], {}, "")); hud.sync_combat_actors()
	await _ready_to_act(); await _frames(60)
	fsm.hero_data["skillIds"] = (fsm.hero_data["skillIds"] as Array) + ["sk_karma_realm"]
	fsm.player_ap = 9; fsm.enemy_max_hp = 90000; fsm.enemy_hp = 90000; fsm.player_max_hp = 9000; fsm.player_hp = 9000; fsm.enemy_max_break = 90000
	seed(5); fsm.submit_player_action("sk_karma_realm")
	DirAccess.make_dir_recursive_absolute(OS.get_cmdline_user_args()[0])
	for i: int in range(270):
		await process_frame
		if i % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/s_%03d.png" % [OS.get_cmdline_user_args()[0], i / 2])
	quit()
