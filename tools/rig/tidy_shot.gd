extends "res://tools/rig/battle_read_shot.gd"
## Every part of the battle screen at a phone's size, to look for cut words and broken pictures.  -- <out dir> [bar hero valeria defend]

func _groups() -> Array[String]: return ["bar", "samurai2", "althea2", "defend"]


func _bar(hud: BattleHUD) -> PerfectChainBar: return hud.find_children("*", "PerfectChainBar", true, false)[0] as PerfectChainBar


func g_bar() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	var bar: PerfectChainBar = _bar(hud)
	var n: int = 0
	for step: Array in [[0, false], [2, false], [3, true], [4, false], [6, true], [7, false], [9, true]]:
		bar.show_count(int(step[0]), bool(step[1]))
		await _wait(1)
		var l: RichTextLabel = bar._next
		print("BAR %s w %.0f h %.0f content %dx%d lines %d min %s" % [bar._told, l.size.x, l.size.y, l.get_content_width(), l.get_content_height(), l.get_line_count(), str(l.get_combined_minimum_size())])
		await _wait(20)
		snap(1 + n, "bar_%d" % int(step[0])); n += 1


func g_samurai2() -> void:
	await _fight("hero_hellfire_samurai", "enemy_lantern_warlock"); snap(21, "samurai")


func g_althea2() -> void:
	await _fight("hero_althea_cineris", "enemy_gargoyle"); snap(22, "althea")
	await _fight("hero_valeria_veyr", "enemy_vaelor"); snap(23, "valeria")


func g_defend() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	hud.fsm.skip_turn()
	await _wait(12); snap(31, "defend")
