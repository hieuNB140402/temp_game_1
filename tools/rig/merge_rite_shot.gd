extends "res://tools/rig/buttons_screens_base.gd"
## MERGE burning on the altar, every frame: godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/merge_rite_shot.gd -- <out dir>


func _tag() -> String: return "rite"
func _groups() -> Array[String]: return ["rite"]


func g_rite() -> void:
	rich_save()
	for t: String in ["eq_spear_s", "eq_sword_s", "eq_grimoire_s"]: im.call("add_equipment_instance", t, 3, false)
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	tab.call("_open_merge")
	await _wait(14)
	var m: MergeScreen = last_of(current_scene, "MergeScreen") as MergeScreen
	m.show_group("WEAPON|S")
	await _wait(4)
	for i: int in range(96):
		if i == 10: m.merge_btn.pressed.emit()
		await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/f%03d.png" % [out, i])
