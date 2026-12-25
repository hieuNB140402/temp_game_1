extends "res://tools/rig/buttons_screens_base.gd"
## The HERO screen's red dots on free slots, at the window's true size: 1 nothing worn, 2 some worn, 3 nothing that fits.
##   SHOT=<prefix> godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/hero_dots_shot.gd -- <out dir>


func _tag() -> String: return "dots"
func _groups() -> Array[String]: return ["dots"]


func _state(n: int, tab: HeroGearTab) -> void:
	tab.refresh()
	await _wait(8)
	root.get_viewport().get_texture().get_image().save_png("%s/%s_%d.png" % [out, OS.get_environment("SHOT"), n])


func g_dots() -> void:
	rich_save()
	var d: Dictionary = sm.data as Dictionary
	(d["progression"] as Dictionary)["clearedStages"]["1:10"] = true
	d["abyss"] = {"bestFloor": 10}
	var all: Array = RelicVault._dm().call("get_all_relics")
	var one: String = str((all[0] as Dictionary)["id"])
	var two: String = str((all[1] as Dictionary)["id"])
	d["relics"] = {"owned": {one: 2, two: 1}, "worn": []}
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	for s: String in GearInfo.SLOTS: im.call("unequip_slot", s)
	await _state(1, tab)
	for s: String in ["WEAPON", "RING"]:
		for it: Dictionary in im.call("get_inventory"):
			if GearInfo.slot_of(it) == s: im.call("equip_item", str(it["instanceId"])); break
	RelicVault.equip(one, 0)
	await _state(2, tab)
	d["inventory"] = (d["inventory"] as Array).filter(func(it: Dictionary) -> bool: return GearInfo.slot_of(it) in ["WEAPON", "RING"])
	d["relics"]["owned"] = {one: 2}
	await _state(3, tab)
