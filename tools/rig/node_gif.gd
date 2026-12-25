extends "res://tools/rig/battle_read_shot.gd"
## The road of a run and the two turn plates, every second frame.  -- <out dir> [road step foe poses]

func _groups() -> Array[String]: return ["road", "step", "foe", "poses", "arms"]


func _film(dir: String, n: int) -> void:
	DirAccess.make_dir_recursive_absolute(OS.get_cmdline_user_args()[0] + "/" + dir)
	for i: int in range(n):
		await process_frame
		if i % 2 == 0: root.get_texture().get_image().save_png("%s/%s/f_%03d.png" % [OS.get_cmdline_user_args()[0], dir, i / 2])


func g_road() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	snap(1, "first")
	var r: RunRail = hud._exp_overlay._rail
	for i: int in [2, 4]:
		r.put(i); await _wait(4); snap(i, "at_%d" % i)


func g_step() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	await _wait(30)
	hud.fsm.enemy_hp = 1
	hud.fsm.submit_player_action(str(hud.fsm.hero_data["basicAttackId"]))
	await _film("win", 100)
	hud._exp_overlay._on_pick_blessing(str(hud._exp_overlay._blessing_choices[0]["id"]))
	await _film("step", 80)


func g_foe() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_gargoyle")
	await _wait(30)
	hud.fsm.skip_turn()
	await _film("foe", 90)


func g_poses() -> void:
	for h: String in ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_valeria_veyr", "hero_althea_cineris"]:
		var bg := ColorRect.new(); bg.color = Color(0, 1, 0); bg.size = Vector2(1080, 1920); root.add_child(bg)
		var u: UnitActor = load("res://scenes/battle/UnitActor.tscn").instantiate(); root.add_child(u)
		u.setup_unit(h, true, false); u.position = Vector2(540, 1300); u.set_pose("parry_dodge")
		for k: int in [2, 6, 12]:
			await _wait(4)
			root.get_texture().get_image().save_png("%s/pose_%s_%d.png" % [OS.get_cmdline_user_args()[0], h, k])
		u.queue_free(); bg.queue_free()
		await _wait(2)


func g_arms() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	await _wait(30)
	hud.fsm.skip_turn()
	while hud.fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH: await process_frame
	hud.fsm.set_process(false)
	await _wait(8)
	snap(10, "b")
	HudCues.point(hud, "DODGE"); await _wait(2); snap(11, "b_red")
