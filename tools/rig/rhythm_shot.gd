extends SceneTree
## Demo capture of the defence rhythm: Aldric against the Gargoyle. Turn 1: a clean parry; turn 2: a press too early, the hit lands; turn 3: PARRY mashed
## through the whole turn and on into the hero's turn (the taps go to whatever is under the finger). godot ... -s tools/rig/rhythm_shot.gd -- <out dir>
var out: String
var f: int = 0
var sc: Node

func _snap() -> void:
	await process_frame
	root.get_viewport().get_texture().get_image().save_jpg(out + "/f_%04d.jpg" % f, 0.92); f += 1

func _touch(at: Vector2, down: bool) -> void:
	var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = down; e.position = at; e.global_position = at
	root.push_input(e, true)

func _initialize() -> void:
	out = OS.get_cmdline_user_args()[0]; DirAccess.make_dir_recursive_absolute(out)
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://rhythm_shot.dat"; sm.reset_save()
	TranslationServer.set_locale("vi")
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1)
	em.set("node_index", 0); em.set("contract_prompted_for_node", 0); (em.get("nodes") as Array)[0]["enemyId"] = "enemy_gargoyle"
	sc = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(60): await process_frame
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	var fsm: BattleFSM = hud.fsm
	for turn: int in range(3):
		print("turn ", turn, " frame ", f); fsm.skip_turn()
		var tapped: int = -1
		var at: Vector2 = hud.parry_btn.get_global_transform_with_canvas() * (hud.parry_btn.size * Vector2(0.5, 0.35))
		var after: int = 0
		var cast: int = 0
		while after < 48 and f < 1200:
			await _snap()
			var st: int = fsm.current_state
			if st == BattleFSM.State.PLAYER_DECISION: after += 1
			if st == BattleFSM.State.PLAYER_ACTION: cast += 1; print("  CAST at ", f)
			if turn == 2:
				if after < 26 and f % 4 == 0: _touch(at, true)
				if after < 26 and f % 4 == 2: _touch(at, false)
			elif st == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm.hit_index != tapped:
				var due: int = int((fsm.active_attack["hits"][fsm.hit_index] as Dictionary)["impactTimeMs"]) - (330 if turn == 1 else 20)
				if fsm._state_elapsed_ms >= due: tapped = fsm.hit_index; hud._submit_defense("PARRY"); print("  tap ", f)
	print("frames ", f); quit()
