extends "res://tests/test_rules_guide.gd"
## Films the guide to the rules button at 2-1: godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/rules_guide_shot.gd -- <out dir>
var _n: int = 0
func _film(n: int) -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	for i: int in range(n):
		await process_frame
		if i % 2 == 0: root.get_viewport().get_texture().get_image().save_png("%s/g_%03d.png" % [out, _n]); _n += 1
func _go() -> void:
	sm = root.get_node("SaveManager"); em = root.get_node("ExpeditionManager")
	sm.set("save_path", "user://rules_guide_test.dat")
	_save("DONE"); sm.get("data")["settings"]["language"] = OS.get_environment("BLADE_LANG")
	Loc.set_language(OS.get_environment("BLADE_LANG"))
	em.call("start_stage_expedition", 2, 1)
	await _battle(0)
	for g: int in range(600):
		if _guide() != null and _guide().veil.visible: break
		await process_frame
	await _film(56)
	await _tap_at((hud._exp_overlay._rules_btn.get_node("Face") as Control).get_global_rect().get_center())
	await _film(44)
	quit()
