extends "res://tools/rig/battle_read_shot.gd"
## The words of the defence: PARRY and DODGE on their buttons, PERFECT over the hero and the energy he gets, a frame each of the game: <group>_###.png.
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/words_shot.gd -- <out dir> <PARRY|DODGE|pPARRY|pDODGE>      (HERO=<id>, FOE=<id>)
func _tag() -> String: return "words"
func _groups() -> Array[String]: return ["PARRY", "DODGE", "pPARRY", "pDODGE"]   # "p": a plain one, not a Perfect
func g_PARRY() -> void: await _film("PARRY")
func g_DODGE() -> void: await _film("DODGE")
func g_pPARRY() -> void: await _film("PARRY", 115)
func g_pDODGE() -> void: await _film("DODGE", 160)


func _film(act: String, lead: int = 50) -> void:
	var hero: String = OS.get_environment("HERO") if OS.has_environment("HERO") else "hero_aldric_veyr"
	var hud: BattleHUD = await _fight(hero, OS.get_environment("FOE") if OS.has_environment("FOE") else "enemy_gargoyle")
	hud.fsm._set_player_ap(4); hud.fsm.player_hp = hud.fsm.player_max_hp
	for a: Dictionary in hud.fsm.enemy_data["attacks"]:   # the same attack each time: one with two blows
		if (a["hits"] as Array).size() == 2: hud.fsm.active_attack = a.duplicate(true)
	hud.fsm.skip_turn()
	var k: int = 0
	var done: int = -1
	for i: int in range(900):
		await process_frame
		var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
		if hud.fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and hud.fsm.hit_index < hits.size():
			var left: int = int((hits[hud.fsm.hit_index] as Dictionary)["impactTimeMs"]) - int(hud.fsm._state_elapsed_ms)
			if left <= lead and done < 0: hud._submit_defense(act); done = 0
			if left < 420 and done < 0: k = _keep(act, k)
		if done >= 0:
			done += 1; k = _keep(act, k)
		if done > 34: return


func _keep(act: String, k: int) -> int:
	root.get_viewport().get_texture().get_image().save_png("%s/%s_%03d.png" % [out, act, k])
	return k + 1
