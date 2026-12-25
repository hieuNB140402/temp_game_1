extends "res://tools/rig/battle_read_shot.gd"
## The two defence buttons as a gold hit and a red hit are announced (HudCues.telegraph).  -- <out dir> [cue]

func _groups() -> Array[String]: return ["cue"]


func g_cue() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	hud.fsm.skip_turn()
	while hud.fsm.current_state != BattleFSM.State.ENEMY_TELEGRAPH: await process_frame
	hud.fsm.set_process(false)
	for atk: Dictionary in hud.fsm.enemy_data["attacks"]:
		if str(atk["id"]) == "atk_malvok_ripper": hud.fsm.active_attack = atk
	for red: bool in [false, true]:
		hud.fsm.hit_index = 2 if red else 0
		HudCues.telegraph(hud, not red, 600)
		await _wait(12)
		snap(2 if red else 1, "red" if red else "gold")
