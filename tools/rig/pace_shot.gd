extends "res://tools/rig/battle_read_shot.gd"
## One whole round on film: the hero's skill, the red plate, the enemy's attack, the gold plate.  FOE=<id> ATK=<attack id> [HALF=1]  -- <out dir> round

func _groups() -> Array[String]: return ["round"]

func g_round() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", OS.get_environment("FOE"))
	var f: BattleFSM = hud.fsm
	f.player_max_hp = 9999; f.player_hp = 9999; f.enemy_max_hp = 9999; f.enemy_hp = 9999
	if OS.has_environment("HALF"): f.enemy_phase = 2
	while f.current_state != BattleFSM.State.PLAYER_DECISION: await process_frame
	await _wait(75)
	f.moves.pending = {}
	for a: Dictionary in f.enemy_data["attacks"]:
		if str(a["id"]) == OS.get_environment("ATK"): f.active_attack = f.moves.shaped(f, a)
	f.submit_player_action(str(f.hero_data["basicAttackId"]))
	for i: int in 270:
		await process_frame
		if i % 2 == 0: root.get_viewport().get_texture().get_image().save_jpg("%s/%03d.jpg" % [out, i / 2], 0.9)
