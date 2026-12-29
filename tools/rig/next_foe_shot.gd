extends "res://tools/rig/battle_read_shot.gd"
## The next enemy of the Endless Abyss comes in, every frame from the end of the last one's death.  -- <out dir> foe

func _groups() -> Array[String]: return ["foe"]


func g_foe() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	await _fight("hero_aldric_veyr", "enemy_gargoyle")   # sets the save and the size
	current_scene.queue_free(); await _wait(3)
	var em: Node = root.get_node("ExpeditionManager")
	em.set("active_run", false)
	em.call("start_abyss", 7)
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate(); root.add_child(sc); current_scene = sc
	await _wait(8)
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	while hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION or UnitEntrance.busy(hud): await process_frame
	hud.fsm.enemy_shield = 0; hud.fsm.enemy_hp = 1
	hud.fsm.submit_player_action(str(hud.fsm.hero_data["basicAttackId"]))
	var was: String = hud.enemy_actor.unit_id
	while hud.enemy_actor.unit_id == was: await process_frame
	for i: int in range(48):
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/f_%03d.png" % [out, i])
		await process_frame
