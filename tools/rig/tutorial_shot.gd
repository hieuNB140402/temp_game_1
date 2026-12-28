extends "res://tools/rig/end_shot.gd"
## The teaching fight played by a hand that hesitates a little at every lesson (TutorialCoach); frames every second one, and one still a lesson.
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/tutorial_shot.gd -- <out dir> fight        (HAND=<frames it hesitates>)


func _groups() -> Array[String]: return ["fight"]


func g_fight() -> void:
	sm.set("data", sm.call("create_default_save"))
	em.call("start_tutorial", TutorialCoach.node())
	var hud: BattleHUD = battle_hud(await make_battle(2, false))
	var coach: TutorialCoach = hud.get_node("TutorialCoach") as TutorialCoach
	var hand: int = int(OS.get_environment("HAND")) if OS.has_environment("HAND") else 40
	var over: Array = []
	coach.finished.connect(func(_s: bool) -> void: over.append(1))
	var seen: Dictionary = {}
	var held: int = 0
	for i: int in range(4000):
		await process_frame
		if not over.is_empty() or not is_instance_valid(coach): break
		var s: Dictionary = coach.step()
		var im: Image = root.get_viewport().get_texture().get_image() if DisplayServer.get_name() != "headless" and (i % 2 == 0 or held == 20) else null
		if im != null and held == 20 and not seen.has(s.get("id", "")):
			seen[s["id"]] = 1; im.save_png("%s/still_%d_%s.png" % [out, seen.size(), s["id"]])
		if im != null and i % 2 == 0:
			im.resize(360, 360 * im.get_height() / im.get_width(), Image.INTERPOLATE_LANCZOS); im.save_png("%s/f_%04d.png" % [out, i / 2])
		if bool(s.get("alone", false)) and not coach.veil.visible:
			var f: BattleFSM = hud.fsm
			if f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and coach._answered != f.hit_index and f._state_elapsed_ms >= int(((f.active_attack["hits"] as Array)[f.hit_index] as Dictionary)["impactTimeMs"]) - 45: hud.parry_btn.pressed.emit()
			continue
		held = held + 1 if coach.veil.visible else 0
		if held < hand: continue
		held = 0
		if s.has("tell"): coach.tell.tap(); continue
		for b: Button in coach._buttons(str((s["press"] as Array)[0])): b.pressed.emit(); break
