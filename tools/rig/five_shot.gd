extends "res://tools/rig/end_shot.gd"
## The fixes of Task 20.116 as frames: `turn` (the enemy walks home, then YOUR TURN), `fall` (Second Wind turned down), `won` (NEXT STAGE), `last` (after 5-5), `hold`.
##   godot --path <copy> --resolution 1080x2160 --fixed-fps 30 -s tools/rig/five_shot.gd -- <out dir> <group>


func _groups() -> Array[String]: return ["turn", "fall", "won", "last"]


func film(tag: String, frames: int) -> void:
	for i: int in range(frames):
		await process_frame
		if i % 2 == 0 and DisplayServer.get_name() != "headless":
			var im: Image = root.get_viewport().get_texture().get_image()
			im.resize(360, 360 * im.get_height() / im.get_width(), Image.INTERPOLATE_LANCZOS)
			im.save_png("%s/%s_%03d.png" % [out, tag, i / 2])


func still(tag: String) -> void:
	if DisplayServer.get_name() != "headless": root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, tag])


func g_turn() -> void:
	rich_save()
	last_node(2, 2, "enemy_malvok")
	var hud: BattleHUD = await fight()
	hud.fsm.player_max_hp = 5000; hud.fsm.player_hp = 5000
	for a: Dictionary in hud.fsm.enemy_data["attacks"]:
		if str(a["id"]) == "atk_malvok_cleave": hud.fsm.active_attack = a.duplicate(true)
	hud.fsm.skip_turn()
	while hud.fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or hud.fsm._state_elapsed_ms < 1000: await process_frame
	await film("turn", 90)


func g_fall() -> void:
	rich_save()
	last_node(2, 2, "enemy_malvok")
	var hud: BattleHUD = await fight()
	hud.fsm.enemy_hp = hud.fsm.enemy_max_hp * 23 / 100
	hud.fsm.player_hp = 0
	hud.fsm._enter_post_action_check()
	await _wait(40)
	(hud.end_screen.find_child("GiveUpBtn", true, false) as Button).pressed.emit()
	await film("fall", 110)


func g_won() -> void:
	rich_save()
	last_node(2, 2, "enemy_malvok")
	var hud: BattleHUD = await fight()
	kill(hud)
	await _wait(110)
	still("won")
	(hud.end_screen.find_child("NextStageBtn", true, false) as Button).pressed.emit()
	await film("next", 130)


func g_last() -> void:
	rich_save({"all_cleared": true})
	last_node(5, 5, "enemy_syzareth")
	var hud: BattleHUD = await fight()
	kill(hud)
	await _wait(110)
	still("last")
