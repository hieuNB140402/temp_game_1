extends "res://tools/rig/battle_read_shot.gd"
## One round for the review GIF: Aldric's Bleed skill, then the Kobold Mage's volley (parry, parry, dodge). Frames every 2nd at 30 fps.
var f: int = 0

func _groups() -> Array[String]: return ["round"]


func _frame(n: int) -> void:
	await process_frame
	if n % 2 == 0:
		var img: Image = root.get_viewport().get_texture().get_image()
		img.resize(540, 960, Image.INTERPOLATE_BILINEAR)
		img.save_jpg(out + "/f_%04d.jpg" % f, 0.92); f += 1


func g_round() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_kobold_mage")
	var fsm: BattleFSM = hud.fsm
	for a: Dictionary in fsm.enemy_data.get("attacks", []): pass
	fsm.submit_player_action(str(hud._skill_btn_map.keys()[1]))
	var tapped: int = -1
	var acted: bool = false
	for i: int in range(520):
		await _frame(i)
		var st: int = fsm.current_state
		if st == BattleFSM.State.ENEMY_HIT_RESOLVE:
			acted = true
			var h: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary
			if fsm.hit_index != tapped and fsm._state_elapsed_ms >= int(h["impactTimeMs"]) - 20:
				tapped = fsm.hit_index
				hud._submit_defense("PARRY" if bool(h.get("canParry", true)) else "DODGE")
		if acted and st == BattleFSM.State.PLAYER_DECISION: 
			for j: int in range(50): await _frame(j)
			break
	print("frames ", f)
