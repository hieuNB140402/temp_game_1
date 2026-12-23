extends "res://tools/rig/battle_read_shot.gd"
## Every place that shows energy (AP): the full, half and nearly empty row, EXECUTE beside it, a card and a skill whose text speaks of AP.
##   BLADE_LANG=vi godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/energy_shot.gd -- <out dir>
func _tag() -> String: return "energy"


func _groups() -> Array[String]: return ["energy"]


func g_energy() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	for n: int in [9, 5, 0]:
		hud.fsm._set_player_ap(n)
		await _wait(40)
		snap(n, "row_%d" % n)
	hud.fsm._set_player_ap(5)
	hud.fsm._stunned["enemy"] = true
	(hud.get_node_or_null("CombatMechHud") if hud.has_node("CombatMechHud") else hud.find_children("*", "CombatMechHud", true, false)[0]).call("_refresh_execute")
	await _wait(30)
	snap(20, "execute")
	for sid: String in hud._skill_btn_map:
		if str((hud._skill_btn_map[sid]["skill"] as Dictionary).get("info", "")).contains("AP") or SkillInfo.tree_desc(str(hud.fsm.hero_data["id"]), sid, self).contains("AP"): await _hold(hud, sid, 30, "card_" + sid)
