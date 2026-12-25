extends "res://tools/rig/buttons_screens_base.gd"
## The UPGRADE screen at any window size: 1 a worn S piece, 2 short of stones (the relief ad), 3 at the top level, 4 the whole bag, 5 an SSS piece with
## two passives, 6 no gear at all.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/upgrade_shot.gd -- <out dir>


func _groups() -> Array[String]: return ["upgrade"]


func _tag() -> String: return "upgrade"


func snap(num: int, shot_name: String) -> void:   # at the window's own size
	_cut_audit(shot_name)
	_scale_audit(shot_name)
	if DisplayServer.get_name() == "headless": return
	root.get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [out, num, shot_name])
	if Loc.is_vi():
		for miss: String in LocAudit.scan(root): print("LOCMISS ", shot_name, " | ", miss)


func g_upgrade() -> void:
	rich_save()
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	var extra: Dictionary = im.call("add_equipment_instance", "eq_warplate_sss", 9, false) as Dictionary
	tab.call("_open_upgrade", ids["plate"])
	await _wait(20)
	var up: UpgradeScreen = last_of(root, "UpgradeScreen") as UpgradeScreen
	snap(1, "upgrade")
	for shot: Array in [[2, "short", ids["haori_s"]], [3, "maxed", ids["maxed"]], [5, "passives", str(extra["instanceId"])]]:
		up.call("_select", shot[2])
		await _wait(12)
		snap(int(shot[0]), "upgrade_" + str(shot[1]))
	up.call("_open_bag")
	await _wait(20)
	snap(4, "upgrade_bag")
	up.close()
	sm.reset_save()
	(sm.data["inventory"] as Array).clear()
	tab.call("_open_upgrade")
	await _wait(20)
	snap(6, "upgrade_none")
