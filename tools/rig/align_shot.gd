extends "res://tests/test_rules_guide.gd"
## The Perfect bar and the rows beside it at rest, with a count: godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/align_shot.gd -- <out png> [count]   (BLADE_LANG=<code>)
func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.set("save_path", "user://align_shot.dat")
	_save("DONE"); sm.get("data")["tutorial"]["seen"] = ["SHOP", "QUESTS", "ARCHIVE", "UPGRADE", "RULES"]
	var l: String = OS.get_environment("BLADE_LANG")
	if l != "": sm.get("data")["settings"]["language"] = l; Loc.set_language(l)
	em.call("start_stage_expedition", 2, 1)
	await _battle(0)
	await _ready_to_act()
	var a: PackedStringArray = OS.get_cmdline_user_args()
	var bar: PerfectChainBar = hud.find_children("*", "PerfectChainBar", true, false)[0] as PerfectChainBar
	fsm.mech.chain = int(a[1]) if a.size() > 1 else 3
	bar.show_count(fsm.mech.chain, false)
	await _frames(40)
	root.get_viewport().get_texture().get_image().save_png(a[0])
	quit()
