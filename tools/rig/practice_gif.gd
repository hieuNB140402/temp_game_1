extends "res://tools/rig/buttons_screens_base.gd"
## The ARCHIVE's practice for a review GIF: Malvok's Ripper Combo, first missed, then defended, then with SLOW on. Every 2nd frame at 30 fps.
var f: int = 0

func _tag() -> String: return "p"
func _groups() -> Array[String]: return ["practice"]


func g_practice() -> void:
	rich_save()
	root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node("enemy_malvok", "Ripper Combo"))
	var fight: Node = keep((load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate())
	root.add_child(fight)
	await process_frame
	var coach: PracticeCoach = fight.find_child("PracticeCoach", true, false) as PracticeCoach
	var fsm: BattleFSM = coach.fsm
	var rounds: int = 0
	var was: int = -1
	var tapped: int = -1
	for i: int in range(700):
		await process_frame
		var st: int = fsm.current_state
		if st != was and st == BattleFSM.State.ENEMY_TELEGRAPH and was == BattleFSM.State.PLAYER_DECISION: rounds += 1
		if st != was and st == BattleFSM.State.PLAYER_DECISION and rounds == 2: coach.toggle_slow()
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: tapped = -1
		elif rounds >= 2 and fsm.hit_index != tapped:
			var h: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary
			if fsm._state_elapsed_ms >= int(h["impactTimeMs"]) - (20 if fsm.hit_index != 1 else 90):
				tapped = fsm.hit_index
				coach._hud._submit_defense("PARRY" if bool(h.get("canParry", true)) else "DODGE")
		was = st
		if i % 2 == 0:
			var img: Image = root.get_viewport().get_texture().get_image()
			img.resize(540, 960, Image.INTERPOLATE_BILINEAR)
			img.save_jpg(out + "/f_%04d.jpg" % f, 0.92); f += 1
		if rounds > 3: break
	print("frames ", f, " rounds ", rounds, " counts ", coach.counts)
