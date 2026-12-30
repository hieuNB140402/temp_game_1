extends "res://tools/rig/deck_shot.gd"
## The icons of what a skill brings: every skill button of a hero in one grid, his hand with EXECUTE, and the hold card of every skill.
##   HERO=<id> godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/icons_shot.gd -- <out dir>

func _groups() -> Array[String]: return ["icons"]
func _tag() -> String: return "icons_" + OS.get_environment("HERO")


func g_icons() -> void:
	var hero: String = OS.get_environment("HERO")
	var hud: BattleHUD = await _fight(hero, 6, 9)
	var g: int = 0
	while (hud._turn_plate.visible or hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION) and g < 400: await process_frame; g += 1
	await _wait(20); snap(0, "hand")
	hud.fsm._stunned["enemy"] = true; (hud.get_node("CombatMechHud") as CombatMechHud)._refresh_execute(); await _wait(16); snap(1, "execute")
	hud.fsm._stunned["enemy"] = false; (hud.get_node("CombatMechHud") as CombatMechHud)._refresh_execute(); await _wait(4)
	var all: Array = (root.get_node("SkillTreeManager").call("get_tree_def", hero) as Dictionary)["nodes"]
	var held: Button = (hud._skill_btn_map.values()[1] as Dictionary)["btn"] as Button
	for i: int in all.size():
		var sk: Dictionary = dm.call("get_skill", str((all[i] as Dictionary)["skillId"]))
		SkillDetail.show_for(held, sk, int(sk["apCost"]), hud.fsm, "")
		await _wait(8); snap(10 + i, "hold"); SkillDetail.hide_from(held); await _wait(6)
	var over := CanvasLayer.new(); over.layer = 90; hud.add_child(over)
	var bg := ColorRect.new(); bg.color = Color("201c26"); bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); over.add_child(bg)
	for i: int in all.size():
		var sk: Dictionary = dm.call("get_skill", str((all[i] as Dictionary)["skillId"]))
		var b: Button = SkillPlate.card(sk)
		over.add_child(b); b.position = Vector2(20 + (i % 3) * 350, 20 + (i / 3) * 372); b.size = Vector2(338, 360)
		(b.get_node("Row/Cost/Box/Val") as Label).text = str(sk["apCost"])
	await _wait(8); snap(2, "all")
