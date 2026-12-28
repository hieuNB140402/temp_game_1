extends "res://tools/rig/end_shot.gd"
## The Torch board over a won run, with the hero's experience under it, and a level gained: -- <out dir>
func _tag() -> String: return "end_board"
func _groups() -> Array[String]: return ["board"]
func g_board() -> void:
	rich_save()
	last_node(2, 2, "enemy_malvok")
	Torches.store(); var t: Dictionary = sm.data["torches"] as Dictionary
	t["left"] = 0; t["part"] = 420; t["ads"] = 0; t["day"] = str(sm.call("get_day_key", int(sm.call("get_now_unix"))))
	var hud: BattleHUD = await fight()
	kill(hud)
	for i: int in range(150):
		await process_frame
		var up: Label = hud.end_screen.find_child("LevelUpLbl", true, false) as Label
		if up != null and up.modulate.a > 0.95: break
	shoot("level")
	await _wait(120)
	(hud.end_screen.find_child("NextStageBtn", true, false) as Button).pressed.emit()
	await _wait(40)
	shoot("board")
