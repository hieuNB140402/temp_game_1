extends "res://tools/rig/buttons_screens_base.gd"
## The practice fight's own controls against what opens over them: the fight, the pause dialog, the status sheet. `-- <out dir>`

func _tag() -> String: return "l"
func _groups() -> Array[String]: return ["layers"]


func g_layers() -> void:
	rich_save()
	root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node("enemy_malvok", "Ripper Combo"))
	var fight: Node = keep((load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate())
	root.add_child(fight)
	await process_frame
	var coach: PracticeCoach = fight.find_child("PracticeCoach", true, false) as PracticeCoach
	var hud: BattleHUD = coach._hud
	for f: int in range(400):
		await process_frame
		if coach.fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: break
	await _wait(10)
	snap(1, "fight")
	hud._pause.open()
	await _wait(12)
	snap(2, "pause")
	hud._pause.close()
	await _wait(4)
	for c: Node in hud.get_children(): print("CHILD ", c.get_index(), " ", c.name, " z=", (c as CanvasItem).z_index if c is CanvasItem else 0)
