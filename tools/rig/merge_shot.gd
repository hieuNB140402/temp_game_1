extends "res://tools/rig/buttons_screens_base.gd"
## The MERGE screen at any window size: 1 weapons R, 2 a result with a passive of its own, 3 two picked, 4 a worn piece used, 5 many groups, 6 the quick merge board, 7 what it gave, 8 nothing to merge.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/merge_shot.gd -- <out dir>


func _tag() -> String: return "merge"
func _groups() -> Array[String]: return ["merge"]


func _bag(list: Array) -> void:
	for p: Array in list: im.call("add_equipment_instance", str(p[0]), int(p[1]), false)


func _open(tab: HeroGearTab) -> MergeScreen:
	tab.call("_open_merge")
	await _wait(14)
	return last_of(current_scene, "MergeScreen") as MergeScreen


func g_merge() -> void:
	rich_save()
	_bag([["eq_pendant_s", 1], ["eq_bracelet_s", 4], ["eq_scroll_sr", 1], ["eq_seal_sr", 3], ["eq_taiji_sr", 6], ["eq_scroll_sr", 9], ["eq_spear_r", 1], ["eq_grimoire_r", 2], ["eq_sword_r", 1], ["eq_spear_r", 4]])
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	var m: MergeScreen = await _open(tab)
	m.show_group("WEAPON|R")
	await _wait(6)
	snap(1, "weapons")
	m.show_group("RING|S")
	await _wait(6)
	snap(2, "accessories")
	m.show_group("WEAPON|R")
	m._on_pick(m.picked[1], "WEAPON|R")
	await _wait(6)
	snap(3, "two_picked")
	m.close()
	im.call("equip_item", str(((GearInfo.merge_groups()[0]["items"] as Array)[0] as Dictionary)["instanceId"]))
	_bag([["eq_plate_s", 1], ["eq_vestment_s", 1], ["eq_seal_r", 1], ["eq_scroll_r", 1], ["eq_sword_ss", 2], ["eq_katana_ss", 1]])
	for i: int in range(26): _bag([[["eq_katana_r", "eq_sword_r", "eq_spear_r", "eq_grimoire_r"][i % 4], 1 + i % 9]])
	m = await _open(tab)
	m.show_group("RING|S")
	await _wait(6)
	snap(4, "worn_used")
	m.show_group("WEAPON|R")
	await _wait(12)
	snap(5, "many")
	m._on_merge_all()
	await _wait(12)
	snap(6, "quick")
	m._board.go_btn.pressed.emit()
	await _wait(40)
	snap(7, "quick_done")
	m.close()
	(sm.data as Dictionary)["inventory"] = []
	m = await _open(tab)
	snap(8, "nothing")
