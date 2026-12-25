extends "res://tools/rig/buttons_screens_base.gd"
## The Relic screen at any window size: 1 a worn Relic, 2 one to equip, 3 one not found, 4 at the top level, 5 the longest text, 6 too poor.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/relic_shot.gd -- <out dir>


func _tag() -> String: return "relic"
func _groups() -> Array[String]: return ["relic"]


func g_relic() -> void:
	rich_save()
	((sm.data as Dictionary)["relics"]["owned"] as Dictionary).merge({"rl_infernal_mask": 1, "rl_phantom_feather": 2, "rl_branding_iron": 1})
	var tab: HeroGearTab = hero_tab(await make_home("HERO"))
	tab.open_relic_slot(0)
	await _wait(20)
	var pop: RelicPopup = last_of(current_scene, "RelicPopup") as RelicPopup
	snap(1, "worn")
	var n: int = 2
	for p: Array in [["rl_phantom_feather", "equip"], ["rl_ashen_heart", "not_found"], ["rl_soul_mirror", "top_level"], ["rl_branding_iron", "long"]]:
		pop._on_pick(str(p[0]))
		await _wait(6)
		snap(n, str(p[1]))
		n += 1
	sm.data["currencies"]["gold"] = 40
	pop._on_pick("rl_phantom_feather")
	await _wait(6)
	snap(n, "poor")
